"""Read-only bridge orchestration and fallback policy."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any, Protocol

from navimow2mqtt.cloud.events import CloudEvent
from navimow2mqtt.cloud.rest import CloudAuthenticationError
from navimow2mqtt.commands import (
    MowerCommand,
    command_allowed_in_state,
    parse_command_payload,
    parse_command_topic,
)
from navimow2mqtt.config import Settings
from navimow2mqtt.model.cache import ExperimentalLocationCache, LocationCache, SnapshotCache
from navimow2mqtt.model.normalize import normalize_payload
from navimow2mqtt.model.snapshot import DeviceInfo, Snapshot, Source
from navimow2mqtt.mqtt.publisher import LocalMQTTPublisher
from navimow2mqtt.mqtt.topics import device_topic_key
from navimow2mqtt.util.redact import mask_identifier

_LOGGER = logging.getLogger(__name__)


class CloudAdapter(Protocol):
    events: asyncio.Queue[CloudEvent]

    async def discover_devices(self) -> list[DeviceInfo]: ...
    async def connect(self) -> None: ...
    async def status_payload(self, device_id: str) -> dict[str, Any] | None: ...
    async def execute_command(self, device_id: str, command: str) -> None: ...
    async def disconnect(self) -> None: ...


class BridgeService:
    """Coordinate source events, cache, fallback, and local publications."""

    def __init__(
        self,
        settings: Settings,
        cloud: CloudAdapter,
        publisher: LocalMQTTPublisher,
        *,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        monotonic: Callable[[], float] = time.monotonic,
    ) -> None:
        self.settings = settings
        self.cloud = cloud
        self.publisher = publisher
        self.cache = SnapshotCache()
        self.location_cache = LocationCache()
        self.experimental_location_cache = ExperimentalLocationCache()
        self._sleep = sleep
        self._monotonic = monotonic
        self._devices: dict[str, DeviceInfo] = {}
        self._keys: dict[str, str] = {}
        self._fallback_locks: dict[str, asyncio.Lock] = {}
        self._fallback_tasks: dict[str, asyncio.Task[Snapshot | None]] = {}
        self._last_fallback: dict[str, float] = {}
        self._fallback_failures: dict[str, int] = {}
        self._consumer: asyncio.Task[None] | None = None
        self._stopping = False
        self._auth_required = False

    async def start(self) -> None:
        _LOGGER.info(
            "Experimentelle Location-Felder %s",
            "aktiviert" if self.settings.experimental_location_fields else "deaktiviert",
        )
        _LOGGER.info(
            "Local mower commands: %s",
            "enabled" if self.settings.commands_enabled else "disabled",
        )
        if self.settings.commands_enabled:
            self.publisher.set_command_handler(self.handle_local_command)
        await self.publisher.connect()
        await self.publisher.publish_bridge_status("starting")
        try:
            devices = await self.cloud.discover_devices()
        except CloudAuthenticationError:
            _LOGGER.error("Cloud-Authentifizierung ist erforderlich")
            self._auth_required = True
            await self.publisher.publish_bridge_status("auth_required")
            return
        except Exception as exc:
            _LOGGER.warning("Cloud-Geräteerkennung fehlgeschlagen: error=%s", type(exc).__name__)
            await self.publisher.publish_bridge_status("degraded")
            return
        multiple = len(devices) > 1
        self._devices = {device.device_id: device for device in devices}
        if len(self._devices) != len(devices):
            _LOGGER.error("Doppelte Geräte-ID in der Geräteerkennung")
            await self.publisher.publish_bridge_status("degraded")
            return
        self._keys = {
            device.device_id: device_topic_key(
                device.device_id, self.settings.device_alias, multiple=multiple
            )
            for device in devices
        }
        for device in devices:
            _LOGGER.info("Gerät registriert: id=%s", mask_identifier(device.device_id))
        if not devices:
            _LOGGER.warning("Keine Navimow-Geräte gefunden; Bridge ist degradiert")
            await self.publisher.publish_bridge_status("degraded")
            return
        self._consumer = asyncio.create_task(self._consume_events())
        try:
            await self.cloud.connect()
        except CloudAuthenticationError:
            self._auth_required = True
            await self.publisher.publish_bridge_status("auth_required")
            return
        except Exception as exc:
            _LOGGER.warning("Cloud-MQTT-Start fehlgeschlagen: error=%s", type(exc).__name__)
            await self.publisher.publish_bridge_status("degraded")
            return
        await self._sleep(self.settings.initial_wait_seconds)
        fallback_failed = False
        for device in devices:
            if await self.cache.get(device.device_id) is None and not self.settings.fake_mode:
                try:
                    await self.ensure_http_fallback(device.device_id, force=True)
                except CloudAuthenticationError:
                    self._auth_required = True
                    await self.publisher.publish_bridge_status("auth_required")
                    return
                except Exception as exc:
                    fallback_failed = True
                    _LOGGER.warning(
                        "Initialer HTTP-Fallback fehlgeschlagen: device=%s error=%s",
                        mask_identifier(device.device_id),
                        type(exc).__name__,
                    )
        snapshots = [await self.cache.get(device.device_id) for device in devices]
        status = (
            "online"
            if not fallback_failed and all(snapshot is not None for snapshot in snapshots)
            else "degraded"
        )
        await self.publisher.publish_bridge_status(status)

    @staticmethod
    def _command_timestamp() -> str:
        return datetime.now().astimezone().isoformat(timespec="seconds")

    async def _publish_command_result(
        self,
        device_id: str,
        command: str,
        status: str,
        *,
        reason: str | None = None,
        state: str | None = None,
        error_type: str | None = None,
    ) -> None:
        payload: dict[str, str] = {
            "command": command,
            "status": status,
            "device": device_id,
            "timestamp": self._command_timestamp(),
        }
        if reason is not None:
            payload["reason"] = reason
        if state is not None:
            payload["state"] = state
        if error_type is not None:
            payload["error_type"] = error_type
        await self.publisher.publish_command_result(
            device_id, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        )

    async def handle_local_command(self, target: str, payload: bytes) -> None:
        """Validate one local MQTT command and make at most one cloud write attempt."""
        device_topic_id = parse_command_topic(target, self.settings.mqtt_base_topic)
        if device_topic_id is None:
            _LOGGER.warning("Command rejected: reason=invalid_topic")
            return
        parsed = parse_command_payload(payload)
        command = parsed.value
        logged_command = command.value if command is not None else "<unsupported>"
        masked = mask_identifier(device_topic_id)
        _LOGGER.info("Command received: device=%s command=%s", masked, logged_command)
        device_id = next(
            (candidate_id for candidate_id, key in self._keys.items() if key == device_topic_id),
            None,
        )
        if device_id is None or device_id not in self._devices:
            _LOGGER.info(
                "Command rejected: device=%s command=%s reason=unknown_device",
                masked,
                logged_command,
            )
            await self._publish_command_result(
                device_topic_id, parsed.text, "rejected", reason="unknown_device"
            )
            return
        if command is None:
            _LOGGER.info(
                "Command rejected: device=%s command=%s reason=unsupported_command",
                masked,
                logged_command,
            )
            await self._publish_command_result(
                device_topic_id, parsed.text, "rejected", reason="unsupported_command"
            )
            return
        assert device_id is not None
        snapshot = await self.cache.get(device_id)
        stale = (
            snapshot is None
            or snapshot.stale
            or (datetime.now(UTC) - snapshot.updated_at).total_seconds()
            > self.settings.state_stale_seconds
        )
        if stale:
            _LOGGER.info(
                "Command rejected: device=%s command=%s reason=stale_state",
                masked,
                command.value,
            )
            await self._publish_command_result(
                device_topic_id, command.value, "rejected", reason="stale_state"
            )
            return
        assert snapshot is not None
        if not command_allowed_in_state(command, snapshot.state):
            _LOGGER.info(
                "Command rejected: device=%s command=%s reason=invalid_state state=%s",
                masked,
                command.value,
                snapshot.state.value,
            )
            await self._publish_command_result(
                device_topic_id,
                command.value,
                "rejected",
                reason="invalid_state",
                state=snapshot.state.value,
            )
            return
        try:
            await self.cloud.execute_command(device_id, command.value)
        except Exception as exc:
            # Preserve the complete failing stack for production diagnosis, but never render an
            # upstream exception message: SDK/API exceptions can include response text.
            safe_exception = RuntimeError(type(exc).__name__)
            _LOGGER.exception(
                "Command failed: device=%s command=%s error_type=%s",
                masked,
                command.value,
                type(exc).__name__,
                exc_info=(RuntimeError, safe_exception, exc.__traceback__),
            )
            await self._publish_command_result(
                device_topic_id,
                command.value,
                "failed",
                reason="cloud_error",
                error_type=type(exc).__name__,
            )
            return
        suffix = " stop_semantics=experimental" if command is MowerCommand.STOP else ""
        _LOGGER.info(
            "Command accepted: device=%s command=%s state=%s%s",
            masked,
            command.value,
            snapshot.state.value,
            suffix,
        )
        await self._publish_command_result(device_topic_id, command.value, "accepted")

    async def _consume_events(self) -> None:
        while not self._stopping:
            event = await self.cloud.events.get()
            try:
                await self.handle_event(event)
            finally:
                self.cloud.events.task_done()

    async def handle_event(self, event: CloudEvent) -> None:
        if event.channel == "auth_required":
            self._auth_required = True
            await self.publisher.publish_bridge_status("auth_required")
            return
        device = self._devices.get(event.device_id)
        if device is None:
            _LOGGER.warning("Cloud-Event für unbekanntes Gerät verworfen")
            return
        if event.channel == "event":
            return
        if event.channel == "attributes":
            return
        if event.channel == "location":
            location_update = await self.location_cache.update_with_transition(
                event.device_id, event.payload, event.received_at
            )
            if location_update is not None:
                await self.publisher.publish_location(
                    self._keys[event.device_id],
                    location_update.snapshot,
                    location_update.updated_fields,
                )
                if location_update.boundary_transition is not None:
                    await self.publisher.publish_boundary_transition(
                        self._keys[event.device_id], location_update.boundary_transition
                    )
            if self.settings.experimental_location_fields:
                experimental = await self.experimental_location_cache.update(
                    event.device_id, event.payload, event.received_at
                )
                if experimental is not None:
                    _LOGGER.debug(
                        "Experimentelle Location-Felder aktualisiert: device=%s",
                        mask_identifier(event.device_id),
                    )
                    await self.publisher.publish_experimental_location(
                        self._keys[event.device_id], experimental
                    )
            return
        source = Source.FAKE if self.settings.fake_mode else Source.CLOUD_MQTT
        snapshot = normalize_payload(device, event.payload, source, received_at=event.received_at)
        if await self.cache.put(snapshot):
            await self.publisher.publish_snapshot(self._keys[event.device_id], snapshot)

    async def ensure_http_fallback(self, device_id: str, *, force: bool = False) -> Snapshot | None:
        existing = self._fallback_tasks.get(device_id)
        if existing is not None and not existing.done():
            return await existing
        task = asyncio.create_task(self._http_fallback(device_id, force=force))
        self._fallback_tasks[device_id] = task
        try:
            return await task
        finally:
            if self._fallback_tasks.get(device_id) is task:
                self._fallback_tasks.pop(device_id, None)

    async def _http_fallback(self, device_id: str, *, force: bool) -> Snapshot | None:
        lock = self._fallback_locks.setdefault(device_id, asyncio.Lock())
        async with lock:
            now = self._monotonic()
            previous = self._last_fallback.get(device_id)
            failure_factor = 2 ** min(self._fallback_failures.get(device_id, 0), 4)
            effective_interval = self.settings.http_fallback_min_interval_seconds * failure_factor
            if not force and previous is not None and now - previous < effective_interval:
                return await self.cache.get(device_id)
            self._last_fallback[device_id] = now
            try:
                payload = await self.cloud.status_payload(device_id)
            except Exception:
                self._fallback_failures[device_id] = self._fallback_failures.get(device_id, 0) + 1
                raise
            self._fallback_failures.pop(device_id, None)
            if payload is None:
                return await self.cache.get(device_id)
            device = self._devices[device_id]
            snapshot = normalize_payload(device, payload, Source.CLOUD_HTTP)
            if await self.cache.put(snapshot):
                await self.publisher.publish_snapshot(self._keys[device_id], snapshot)
            return snapshot

    async def check_stale(self) -> None:
        if self._auth_required:
            return
        for device_id in self._devices:
            if not await self.cache.is_stale(device_id, self.settings.state_stale_seconds):
                continue
            stale = await self.cache.mark_stale(device_id)
            if stale is not None:
                await self.publisher.publish_snapshot(self._keys[device_id], stale)
            if not self.settings.fake_mode:
                try:
                    await self.ensure_http_fallback(device_id)
                except CloudAuthenticationError:
                    self._auth_required = True
                    await self.publisher.publish_bridge_status("auth_required")
                    return
                except Exception as exc:
                    _LOGGER.warning(
                        "HTTP-Fallback fehlgeschlagen: device=%s error=%s",
                        mask_identifier(device_id),
                        type(exc).__name__,
                    )
                    await self.publisher.publish_bridge_status("degraded")

    async def run(self, stop_event: asyncio.Event) -> None:
        await self.start()
        check_interval = max(0.1, min(30.0, self.settings.state_stale_seconds / 2))
        while not stop_event.is_set():
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=check_interval)
            except TimeoutError:
                await self.check_stale()

    async def stop(self) -> None:
        self._stopping = True
        try:
            await self.cloud.disconnect()
        except Exception as exc:
            _LOGGER.warning("Cloud-Shutdown fehlgeschlagen: error=%s", type(exc).__name__)
        if self._consumer is not None:
            self._consumer.cancel()
            await asyncio.gather(self._consumer, return_exceptions=True)
            self._consumer = None
        for task in self._fallback_tasks.values():
            task.cancel()
        await asyncio.gather(*self._fallback_tasks.values(), return_exceptions=True)
        self._fallback_tasks.clear()
        try:
            await self.publisher.disconnect()
        except Exception as exc:
            _LOGGER.warning("Lokaler MQTT-Shutdown fehlgeschlagen: error=%s", type(exc).__name__)
