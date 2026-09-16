"""Read-only adapter matching the construction used by NavimowHA."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from navimow2mqtt.model.normalize import (
    is_active_location_vehicle_state,
    is_active_state,
    normalize_state,
)
from navimow2mqtt.model.snapshot import DeviceInfo, State
from navimow2mqtt.predictive import StartHistory, build_model
from navimow2mqtt.recording.raw import RawMQTTRecorder

from .events import CloudEvent
from .rest import CloudAuthenticationError, RestAdapter
from .token import TokenProvider, TokenUnavailableError
from .topics import CloudPayloadError, parse_cloud_message

_LOGGER = logging.getLogger(__name__)


@dataclass
class CloudMQTTConnectionState:
    """Safe runtime diagnostics for the current cloud MQTT client."""

    connected_at: datetime | None = None
    disconnected_at: datetime | None = None
    last_message_at: datetime | None = None
    reconnect_count: int = 0
    disconnect_count: int = 0
    connected: bool = False
    last_watchdog_trigger_at: datetime | None = None
    watchdog_trigger_count: int = 0
    watchdog_recovery_pending: bool = False


class _SDKPayloadLogFilter(logging.Filter):
    """Suppress the pinned SDK's full raw-payload DEBUG message."""

    def filter(self, record: logging.LogRecord) -> bool:
        return not str(record.msg).startswith("NavimowMQTT payload:")


_SDK_LOGGER = logging.getLogger("mower_sdk.mqtt")
if not any(isinstance(item, _SDKPayloadLogFilter) for item in _SDK_LOGGER.filters):
    _SDK_LOGGER.addFilter(_SDKPayloadLogFilter())


_LOCATION_ACTIVITY_TTL_SECONDS = 300.0


class RealCloudAdapter:
    """Compose MowerAPI and NavimowSDK without exposing control methods."""

    def __init__(
        self,
        rest: RestAdapter,
        token_provider: TokenProvider,
        loop: asyncio.AbstractEventLoop,
        *,
        max_payload_bytes: int,
        connect_timeout_seconds: float = 30.0,
        sdk_factory: Any | None = None,
        run_sync: Callable[..., Awaitable[Any]] = asyncio.to_thread,
        recorder: RawMQTTRecorder | None = None,
        monotonic: Callable[[], float] = time.monotonic,
        watchdog_enabled: bool = True,
        watchdog_active_seconds: int = 120,
        watchdog_idle_seconds: int = 2700,
        watchdog_check_interval_seconds: int = 15,
        watchdog_cooldown_seconds: int = 300,
        predictive_guard_enabled: bool = True,
        predictive_guard_stale_seconds: int = 300,
        predictive_guard_precheck_minutes: int = 5,
        predictive_guard_history_days: int = 56,
        predictive_guard_recent_starts: int = 7,
        predictive_guard_max_start_gap_seconds: int = 120,
        start_history_path: Path = Path("/app/data/start-history.json"),
    ) -> None:
        self._rest = rest
        self._token_provider = token_provider
        self._loop = loop
        self._max_payload_bytes = max_payload_bytes
        self._connect_timeout_seconds = connect_timeout_seconds
        self._sdk_factory = sdk_factory
        self._run_sync = run_sync
        self._recorder = recorder
        self._monotonic = monotonic
        self._sdk: Any | None = None
        self._records: list[Any] = []
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()
        self._refresh_lock = asyncio.Lock()
        # Account-wide writes are explicitly serialized.  A command is never retried here.
        self._command_lock = asyncio.Lock()
        self._stopping = False
        self._ready = asyncio.Event()
        self._raw_state: dict[str, dict[str, Any]] = {}
        self._devices: dict[str, DeviceInfo] = {}
        self.connection_state = CloudMQTTConnectionState()
        self._connected_monotonic: float | None = None
        self._disconnected_monotonic: float | None = None
        self._ever_connected = False
        self._connect_attempt = 0
        self._broker = "<unknown>"
        self._device_states: dict[str, State] = {}
        self._last_location_active_monotonic: dict[str, float] = {}
        self._last_cloud_message_monotonic: float | None = None
        self._last_watchdog_trigger_monotonic: float | None = None
        self._watchdog_reconnect_monotonic: float | None = None
        self._watchdog_reconnect_duration_seconds: float | None = None
        self._watchdog_reconnect_in_progress = False
        self._watchdog_task: asyncio.Task[None] | None = None
        self._watchdog_enabled = watchdog_enabled
        self._watchdog_active_seconds = watchdog_active_seconds
        self._watchdog_idle_seconds = watchdog_idle_seconds
        self._watchdog_check_interval_seconds = watchdog_check_interval_seconds
        self._watchdog_cooldown_seconds = watchdog_cooldown_seconds
        self._last_device_message_monotonic: dict[str, float] = {}
        self._last_device_message_at: dict[str, datetime] = {}
        self._predictive_guard_enabled = predictive_guard_enabled
        self._predictive_guard_stale_seconds = predictive_guard_stale_seconds
        self._predictive_guard_precheck_minutes = predictive_guard_precheck_minutes
        self._predictive_guard_history_days = predictive_guard_history_days
        self._predictive_guard_recent_starts = predictive_guard_recent_starts
        self._predictive_guard_max_start_gap_seconds = predictive_guard_max_start_gap_seconds
        self._start_history = StartHistory(start_history_path)
        self._predictive_task: asyncio.Task[None] | None = None
        self._predictive_checks_done: set[tuple[str, str, int]] = set()
        self._predictive_rebuild_days: set[str] = set()
        self._pending_start: dict[str, tuple[float, datetime]] = {}

    async def discover_devices(self) -> list[DeviceInfo]:
        records = await self._rest.discover_devices()
        self._records = [
            record
            for record in records
            if self._valid_cloud_device_id(str(getattr(record, "id", "")))
        ]
        if len(self._records) != len(records):
            _LOGGER.warning("Gerät mit unsicherer Cloud-MQTT-ID verworfen")
        devices = [
            DeviceInfo(device_id=str(device.id), name=str(device.name or "Navimow"))
            for device in self._records
            if getattr(device, "id", "")
        ]
        self._devices = {device.device_id: device for device in devices}
        return devices

    @staticmethod
    def _valid_cloud_device_id(device_id: str) -> bool:
        return bool(device_id) and not any(character in device_id for character in "/+#\0")

    async def connect(self) -> None:
        if not self._records:
            return
        if self._predictive_guard_enabled:
            try:
                if self._start_history.path.exists():
                    self._start_history.load()
                    usable = sum(
                        len(self._start_history.usable(device_id, datetime.now(UTC), 3650))
                        for device_id in self._start_history.devices
                    )
                    _LOGGER.info(
                        "Predictive history loaded: path=%s schema_version=1 devices=%d "
                        "usable_starts=%d",
                        self._start_history.path,
                        len(self._start_history.devices),
                        usable,
                    )
                else:
                    _LOGGER.info("Predictive history unavailable: reason=file_not_found")
            except ValueError:
                _LOGGER.warning("Predictive start history konnte nicht geladen werden")
        mqtt_info = await self._rest.mqtt_user_info()
        self._record_mqtt_secrets(mqtt_info)
        self._configure_sdk(mqtt_info)
        await self._connect_configured_sdk()
        self._start_watchdog()
        self._start_predictive_guard()
        self._log_predictive_startup()

    def _configure_sdk(self, mqtt_info: dict[str, Any]) -> None:
        """Build one fresh SDK client and install all adapter-owned callbacks."""
        self._sdk = self._build_sdk(mqtt_info)
        self._sdk.on_state(self._on_state)
        self._sdk.on_attributes(self._on_attributes)
        self._sdk.on_event(self._on_event)
        self._install_raw_guard()
        self._install_location_subscription()
        self._install_connection_diagnostics()
        self._sdk._mqtt.on_ready = self._on_ready
        self._sdk._mqtt.on_disconnected = self._on_disconnected

    async def _connect_configured_sdk(self) -> None:
        """Start the current SDK transport and await its normal ready callback."""
        assert self._sdk is not None
        self._ready.clear()
        await self._run_sync(self._sdk.connect)
        await asyncio.wait_for(self._ready.wait(), timeout=self._connect_timeout_seconds)

    def _record_mqtt_secrets(self, mqtt_info: dict[str, Any]) -> None:
        if self._recorder is not None:
            self._recorder.add_secret_values(
                (
                    self._token_provider.token.reveal(),
                    mqtt_info.get("userName"),
                    mqtt_info.get("pwdInfo"),
                )
            )

    def _build_sdk(self, info: dict[str, Any]) -> Any:
        factory = self._sdk_factory
        if factory is None:
            from mower_sdk.sdk import NavimowSDK

            factory = NavimowSDK
        mqtt_host = str(info.get("mqttHost") or "")
        mqtt_url = str(info.get("mqttUrl") or "")
        host = mqtt_host
        port = 443 if mqtt_url else 1883
        ws_path: str | None = mqtt_url or None
        if mqtt_url:
            parsed = urlparse(mqtt_url)
            if parsed.scheme in {"ws", "wss"} and parsed.hostname:
                host = mqtt_host or parsed.hostname
                port = parsed.port or 443
                ws_path = parsed.path or "/"
                if parsed.query:
                    ws_path = f"{ws_path}?{parsed.query}"
        self._broker = self._safe_broker(host)
        token = self._token_provider.token.reveal()
        return factory(
            broker=host,
            port=port,
            username=info.get("userName"),
            password=info.get("pwdInfo"),
            ws_path=ws_path,
            auth_headers={"Authorization": f"Bearer {token}"} if ws_path else None,
            loop=self._loop,
            records=self._records,
            keepalive_seconds=2400,
            reconnect_min_delay=1,
            reconnect_max_delay=60,
        )

    @staticmethod
    def _safe_broker(host: str) -> str:
        """Return only a bounded hostname, never URL userinfo, path, or query data."""
        parsed = urlparse(host if "://" in host else f"//{host}")
        hostname = parsed.hostname or "<unknown>"
        return hostname[:253]

    @staticmethod
    def _reason_value(reason: Any) -> int | None:
        value = getattr(reason, "value", reason)
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    @classmethod
    def _disconnect_reason(cls, reason: Any, args: tuple[Any, ...]) -> str:
        code = cls._reason_value(reason)
        if code == 0:
            classification = "regular_disconnect"
        elif code == 16:
            classification = "keepalive_timeout"
        elif code == 7:
            classification = "connection_lost"
        elif code in {8, 14}:
            classification = "network_or_socket_error"
        else:
            classification = "unknown_reason"
        # Callback API v2 exposes whether a DISCONNECT packet came from the broker. The pinned
        # SDK currently builds a v1 client, but preserving this signal makes the wrapper safe if
        # Paho's callback mode changes later.
        for item in args:
            if getattr(item, "is_disconnect_packet_from_server", False):
                classification = "server_or_broker_disconnect"
                break
        try:
            from paho.mqtt.client import error_string

            detail = error_string(code) if code is not None else "unavailable"
        except Exception:
            detail = "unavailable"
        return f"{classification} (rc={code if code is not None else 'unknown'}: {detail})"

    @staticmethod
    def _connect_reason(reason: Any) -> str:
        code = RealCloudAdapter._reason_value(reason)
        if code is None:
            return "unknown_connection_error"
        try:
            from paho.mqtt.client import connack_string

            detail = connack_string(code)
        except Exception:
            detail = "unavailable"
        return f"connack_rejected (rc={code}: {detail})"

    def _age(self, timestamp: datetime | None, now: datetime) -> str:
        if timestamp is None:
            return "unknown"
        return f"{max(0.0, (now - timestamp).total_seconds()):.1f}"

    def _install_connection_diagnostics(self) -> None:
        """Wrap SDK-owned Paho callbacks without changing reconnect behavior."""
        assert self._sdk is not None
        mqtt = self._sdk._mqtt

        def wrap(client: Any) -> Any:
            if getattr(client, "_navimow2mqtt_diagnostics", False):
                return client
            original_connect = getattr(client, "on_connect", None)
            original_disconnect = getattr(client, "on_disconnect", None)
            original_connect_fail = getattr(client, "on_connect_fail", None)

            def on_connect(
                callback_client: Any,
                userdata: Any,
                flags: Any,
                reason: Any,
                *args: Any,
            ) -> None:
                code = self._reason_value(reason)
                if code == 0:
                    now = datetime.now(UTC)
                    monotonic_now = self._monotonic()
                    reconnect = self._ever_connected
                    if reconnect:
                        self.connection_state.reconnect_count += 1
                    disconnect_duration = (
                        max(0.0, monotonic_now - self._disconnected_monotonic)
                        if self._disconnected_monotonic is not None
                        else 0.0
                    )
                    self.connection_state.connected_at = now
                    self.connection_state.connected = True
                    self._connected_monotonic = monotonic_now
                    self._ever_connected = True
                    if self.connection_state.watchdog_recovery_pending:
                        if self._watchdog_reconnect_monotonic is not None:
                            self._watchdog_reconnect_duration_seconds = max(
                                0.0, monotonic_now - self._watchdog_reconnect_monotonic
                            )
                    self._watchdog_reconnect_in_progress = False
                    _LOGGER.info(
                        "Cloud-MQTT verbunden: reconnect=%s disconnect_duration_seconds=%.1f",
                        str(reconnect).lower(),
                        disconnect_duration,
                    )
                else:
                    self._connect_attempt += 1
                    _LOGGER.warning(
                        "Cloud-MQTT-Verbindungsversuch fehlgeschlagen: error=%s attempt=%d",
                        self._connect_reason(reason),
                        self._connect_attempt,
                    )
                if original_connect is not None:
                    original_connect(callback_client, userdata, flags, reason, *args)

            def on_disconnect(
                callback_client: Any,
                userdata: Any,
                reason_or_flags: Any,
                *args: Any,
            ) -> None:
                reason = (
                    args[0]
                    if getattr(reason_or_flags, "is_disconnect_packet_from_server", None)
                    is not None
                    and args
                    else reason_or_flags
                )
                now = datetime.now(UTC)
                monotonic_now = self._monotonic()
                duration = (
                    max(0.0, monotonic_now - self._connected_monotonic)
                    if self._connected_monotonic is not None
                    else 0.0
                )
                self.connection_state.disconnected_at = now
                self.connection_state.connected = False
                self.connection_state.disconnect_count += 1
                self._disconnected_monotonic = monotonic_now
                _LOGGER.info(
                    "Cloud-MQTT getrennt: reason=%s broker=%s "
                    "connected_duration_seconds=%.1f last_cloud_message_age_seconds=%s",
                    self._disconnect_reason(reason, (reason_or_flags, *args)),
                    self._broker,
                    duration,
                    self._age(self.connection_state.last_message_at, now),
                )
                if original_disconnect is not None:
                    original_disconnect(callback_client, userdata, reason_or_flags, *args)

            def on_connect_fail(callback_client: Any, userdata: Any) -> None:
                self._connect_attempt += 1
                _LOGGER.warning(
                    "Cloud-MQTT-Verbindungsversuch fehlgeschlagen: "
                    "error=network_or_broker_unreachable attempt=%d",
                    self._connect_attempt,
                )
                if original_connect_fail is not None:
                    original_connect_fail(callback_client, userdata)

            client.on_connect = on_connect
            client.on_disconnect = on_disconnect
            client.on_connect_fail = on_connect_fail
            client._navimow2mqtt_diagnostics = True
            return client

        mqtt.client = wrap(mqtt.client)
        original_builder = getattr(mqtt, "_build_new_client", None)
        if original_builder is not None:

            def build_new_client() -> Any:
                return wrap(original_builder())

            mqtt._build_new_client = build_new_client

    def _install_raw_guard(self) -> None:
        assert self._sdk is not None
        original = self._sdk._mqtt.on_message

        async def guarded(topic: str, payload: bytes, device_id: str) -> None:
            if self._stopping:
                return
            try:
                message = parse_cloud_message(topic, payload, self._max_payload_bytes)
            except CloudPayloadError as exc:
                _LOGGER.warning("Cloud-Nachricht verworfen: %s", exc)
                return
            if message.device_id != device_id:
                return
            received_at = datetime.now(UTC)
            self.connection_state.last_message_at = received_at
            received_monotonic = self._monotonic()
            self._last_cloud_message_monotonic = received_monotonic
            self._last_device_message_monotonic[device_id] = received_monotonic
            self._last_device_message_at[device_id] = received_at
            self._log_watchdog_recovery(received_monotonic)
            if self._recorder is not None:
                try:
                    await self._recorder.record(
                        self._devices.get(device_id, DeviceInfo(device_id, "Navimow")),
                        topic,
                        message.payload,
                        timestamp=received_at,
                    )
                except Exception as exc:
                    _LOGGER.warning(
                        "RAW-MQTT-Aufzeichnung fehlgeschlagen: error=%s",
                        type(exc).__name__,
                    )
            if message.channel == "state":
                assert isinstance(message.payload, dict)
                self._raw_state[device_id] = message.payload
                self._update_device_state(device_id, message.payload)
            if message.channel == "location":
                _LOGGER.debug(
                    "Location-Payload empfangen: samples=%d device=%s",
                    len(message.samples),
                    self._mask_device(device_id),
                )
                for index, sample in enumerate(message.samples):
                    self._update_location_activity(device_id, sample, received_monotonic)
                    self._enqueue(
                        CloudEvent(
                            device_id,
                            "location",
                            sample,
                            received_at + timedelta(microseconds=index),
                        )
                    )
                return
            if original is not None:
                await original(topic, payload, device_id)

        self._sdk._mqtt.on_message = guarded

    def _install_location_subscription(self) -> None:
        """Extend the SDK's explicit subscriptions without using a wildcard."""
        assert self._sdk is not None
        mqtt = self._sdk._mqtt
        original = mqtt.subscribe_all

        def subscribe_all(product_key: str, device_name: str) -> None:
            original(product_key, device_name)
            for device_id in self._devices:
                mqtt.client.subscribe(f"/downlink/vehicle/{device_id}/realtimeDate/location")
            _LOGGER.info("Cloud-MQTT-Location-Kanal registriert: devices=%d", len(self._devices))

        mqtt.subscribe_all = subscribe_all

    @staticmethod
    def _mask_device(device_id: str) -> str:
        from navimow2mqtt.util.redact import mask_identifier

        return mask_identifier(device_id)

    def _enqueue(self, event: CloudEvent) -> None:
        if self._stopping:
            return
        self._loop.call_soon_threadsafe(self.events.put_nowait, event)

    async def _on_ready(self) -> None:
        self._ready.set()

    def _on_state(self, state: Any) -> None:
        device_id = str(state.device_id)
        payload = self._raw_state.pop(device_id, None)
        if payload is None:
            payload = {
                "state": getattr(state, "state", None),
            }
        self._enqueue(CloudEvent(device_id, "state", payload))

    def _on_attributes(self, attributes: Any) -> None:
        self._enqueue(
            CloudEvent(str(attributes.device_id), "attributes", dict(attributes.attributes))
        )

    def _on_event(self, event: Any) -> None:
        """Accept events internally; Milestone 1 publishes no event topics."""
        payload = event.to_dict() if hasattr(event, "to_dict") else {}
        self._enqueue(CloudEvent(str(event.device_id), "event", payload))

    async def _on_disconnected(self) -> None:
        if self._stopping or self._sdk is None or self._refresh_lock.locked():
            return
        async with self._refresh_lock:
            try:
                info = await self._refresh_mqtt_credentials()
                token = self._token_provider.token.reveal()
                await self._run_sync(
                    self._sdk.update_mqtt_credentials,
                    info.get("userName"),
                    info.get("pwdInfo"),
                    {"Authorization": f"Bearer {token}"},
                )
            except (CloudAuthenticationError, TokenUnavailableError):
                self._enqueue(CloudEvent("", "auth_required", {}))
                self._stopping = True
                if self._sdk is not None:
                    await self._run_sync(self._sdk.disconnect)
            except Exception as exc:
                _LOGGER.warning(
                    "Cloud-MQTT-Credentials konnten nicht aktualisiert werden: error=%s",
                    type(exc).__name__,
                )

    async def _refresh_mqtt_credentials(self) -> dict[str, Any]:
        """Refresh the access token if needed and retrieve current MQTT credentials."""
        token = await self._token_provider.access_token()
        self._rest.update_token(token)
        info = await self._rest.mqtt_user_info()
        self._record_mqtt_secrets(info)
        return info

    def _start_watchdog(self) -> None:
        if not self._watchdog_enabled or self._watchdog_task is not None:
            return
        self._watchdog_task = self._loop.create_task(self._watchdog_loop())

    async def _watchdog_loop(self) -> None:
        try:
            while not self._stopping:
                await asyncio.sleep(self._watchdog_check_interval_seconds)
                await self._check_watchdog()
        except asyncio.CancelledError:
            raise

    async def _check_watchdog(self) -> bool:
        """Reconnect a silent, established cloud transport at most once per cooldown."""
        if (
            not self._watchdog_enabled
            or self._stopping
            or not self._ever_connected
            or self._last_cloud_message_monotonic is None
            or not self.connection_state.connected
            or self._watchdog_reconnect_in_progress
            or self._refresh_lock.locked()
        ):
            return False
        now = self._monotonic()
        if (
            self._last_watchdog_trigger_monotonic is not None
            and now - self._last_watchdog_trigger_monotonic < self._watchdog_cooldown_seconds
        ):
            return False
        active_devices = sum(
            self._device_is_active(
                device_id, self._device_states.get(device_id, State.UNKNOWN), now
            )
            for device_id in self._devices
        )
        mode = "active" if active_devices else "idle"
        threshold = self._watchdog_active_seconds if active_devices else self._watchdog_idle_seconds
        age = max(0.0, now - self._last_cloud_message_monotonic)
        if age <= threshold:
            return False
        connected_duration = (
            max(0.0, now - self._connected_monotonic)
            if self._connected_monotonic is not None
            else 0.0
        )
        self._last_watchdog_trigger_monotonic = now
        self._watchdog_reconnect_monotonic = now
        self._watchdog_reconnect_in_progress = True
        self.connection_state.last_watchdog_trigger_at = datetime.now(UTC)
        self.connection_state.watchdog_trigger_count += 1
        self.connection_state.watchdog_recovery_pending = True
        _LOGGER.info(
            "Cloud-MQTT Watchdog ausgelöst: mode=%s "
            "last_cloud_message_age_seconds=%.1f threshold_seconds=%d "
            "connected_duration_seconds=%.1f active_devices=%d",
            mode,
            age,
            threshold,
            connected_duration,
            active_devices,
        )
        result = await self._controlled_reconnect("Cloud-MQTT Watchdog")
        if not self.connection_state.connected:
            self._watchdog_reconnect_in_progress = False
        return result

    async def _controlled_reconnect(self, label: str) -> bool:
        """The sole adapter-owned deterministic transport rebuild path."""
        try:
            async with self._refresh_lock:
                if self._stopping or self._sdk is None or not self.connection_state.connected:
                    return False
                self.connection_state.connected = False
                await self._run_sync(self._sdk.disconnect)
                _LOGGER.info("%s reconnect started", label)
                mqtt_info = await self._refresh_mqtt_credentials()
                if self._stopping:
                    return False
                self._configure_sdk(mqtt_info)
                await self._connect_configured_sdk()
            return True
        except Exception as exc:
            self.connection_state.watchdog_recovery_pending = False
            _LOGGER.warning("%s reconnect failed: error=%s", label, type(exc).__name__)
            return False

    def _update_device_state(self, device_id: str, payload: dict[str, Any]) -> None:
        previous = self._device_states.get(device_id, State.UNKNOWN)
        raw = payload.get("state") or payload.get("status") or payload.get("vehicleState")
        state, _ = normalize_state(raw)
        self._device_states[device_id] = state
        if previous is State.DOCKED and is_active_state(state):
            now = self._monotonic()
            last = self._last_device_message_monotonic.get(device_id)
            if last is not None and now - last <= self._predictive_guard_max_start_gap_seconds:
                self._pending_start[device_id] = (now, datetime.now(UTC))

    def _update_location_activity(
        self, device_id: str, sample: dict[str, Any], received_monotonic: float
    ) -> None:
        if is_active_location_vehicle_state(sample.get("vehicleState")):
            self._last_location_active_monotonic[device_id] = received_monotonic
            pending = self._pending_start.get(device_id)
            if pending is not None and received_monotonic - pending[0] <= 60:
                if self._start_history.add(
                    device_id, pending[1], "confirmed", True, "docked_to_active"
                ):
                    try:
                        self._start_history.save()
                    except OSError:
                        _LOGGER.warning("Predictive start history konnte nicht gespeichert werden")
                self._pending_start.pop(device_id, None)

    def _device_is_active(self, device_id: str, state: State, now: float) -> bool:
        if is_active_state(state):
            return True
        last_location_active = self._last_location_active_monotonic.get(device_id)
        return (
            last_location_active is not None
            and now - last_location_active <= _LOCATION_ACTIVITY_TTL_SECONDS
        )

    def _log_watchdog_recovery(self, now: float) -> None:
        if (
            not self.connection_state.watchdog_recovery_pending
            or not self.connection_state.connected
        ):
            return
        first_payload_delay = (
            max(0.0, now - self._connected_monotonic)
            if self._connected_monotonic is not None
            else 0.0
        )
        reconnect_duration = self._watchdog_reconnect_duration_seconds
        if reconnect_duration is None and self._watchdog_reconnect_monotonic is not None:
            reconnect_duration = max(0.0, now - self._watchdog_reconnect_monotonic)
        _LOGGER.info(
            "Cloud-MQTT Watchdog recovery: reconnect_duration_seconds=%.1f "
            "first_payload_after_reconnect_seconds=%.1f",
            reconnect_duration or 0.0,
            first_payload_delay,
        )
        self.connection_state.watchdog_recovery_pending = False
        self._watchdog_reconnect_duration_seconds = None

    async def _stop_watchdog(self) -> None:
        if self._watchdog_task is None:
            return
        self._watchdog_task.cancel()
        try:
            await self._watchdog_task
        except asyncio.CancelledError:
            pass
        self._watchdog_task = None

    def _start_predictive_guard(self) -> None:
        if self._predictive_guard_enabled and self._predictive_task is None:
            self._predictive_task = self._loop.create_task(self._predictive_loop())

    def _log_predictive_startup(self) -> None:
        """Emit one concise startup diagnosis; this does not alter scheduling."""
        now = datetime.now(UTC).astimezone(ZoneInfo("Europe/Berlin"))
        for device_id in self._devices:
            samples = self._start_history.usable(
                device_id, now, self._predictive_guard_history_days
            )
            model = build_model(
                self._start_history,
                device_id,
                now,
                self._predictive_guard_history_days,
                self._predictive_guard_recent_starts,
            )
            masked = self._mask_device(device_id)
            if model is None:
                reason = "insufficient_history" if len(samples) < 2 else "unstable_history"
                _LOGGER.info(
                    "Predictive start model unavailable: device=%s reason=%s samples=%d "
                    "guard_enabled=false",
                    masked,
                    reason,
                    len(samples),
                )
                continue
            _LOGGER.info(
                "Predictive start model loaded: device=%s source=%s expected_start=%s "
                "samples=%d recent_samples=%d confidence=%s drift_minutes_per_day=%s "
                "guard_enabled=true",
                masked,
                model.source,
                model.expected_start,
                model.samples,
                model.recent_samples,
                model.confidence,
                "unknown"
                if model.drift_minutes_per_day is None
                else f"{model.drift_minutes_per_day:.3f}",
            )
            midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
            expected = midnight + timedelta(seconds=model.expected_seconds)
            if expected <= now:
                expected += timedelta(days=1)
            precheck = expected - timedelta(minutes=self._predictive_guard_precheck_minutes)
            _LOGGER.info(
                "Predictive guard scheduled: device=%s date=%s expected_start=%s "
                "precheck=%s final_check=%s",
                masked,
                expected.date().isoformat(),
                expected.strftime("%H:%M:%S"),
                precheck.strftime("%H:%M:%S"),
                expected.strftime("%H:%M:%S"),
            )

    async def _predictive_loop(self) -> None:
        try:
            while not self._stopping:
                await asyncio.sleep(15)
                await self._check_predictive_guard()
        except asyncio.CancelledError:
            raise

    async def _check_predictive_guard(self, wall_now: datetime | None = None) -> bool:
        """Run each learned device check once; timestamps use local wall-clock time."""
        if (
            self._stopping
            or not self._predictive_guard_enabled
            or not self.connection_state.connected
        ):
            return False
        local_now = (wall_now or datetime.now(UTC)).astimezone(ZoneInfo("Europe/Berlin"))
        day_key = local_now.date().isoformat()
        for device_id in self._devices:
            model = build_model(
                self._start_history,
                device_id,
                local_now,
                self._predictive_guard_history_days,
                self._predictive_guard_recent_starts,
            )
            if model is None:
                continue
            midnight = local_now.replace(hour=0, minute=0, second=0, microsecond=0)
            expected = midnight + timedelta(seconds=model.expected_seconds)
            for offset in (-self._predictive_guard_precheck_minutes, 0):
                target = expected + timedelta(minutes=offset)
                key = (day_key, device_id, offset)
                if key in self._predictive_checks_done or not (
                    target <= local_now <= target + timedelta(minutes=1)
                ):
                    continue
                self._predictive_checks_done.add(key)
                last = self._last_device_message_monotonic.get(device_id)
                age = float("inf") if last is None else max(0.0, self._monotonic() - last)
                state = self._device_states.get(device_id, State.UNKNOWN)
                if state is not State.DOCKED or age <= self._predictive_guard_stale_seconds:
                    _LOGGER.debug(
                        "Predictive start fresh check: device=%s offset=%d age=%.1f",
                        self._mask_device(device_id),
                        offset,
                        age,
                    )
                    continue
                if (
                    day_key in self._predictive_rebuild_days
                    or self._refresh_lock.locked()
                    or self._watchdog_reconnect_in_progress
                    or (
                        self._last_watchdog_trigger_monotonic is not None
                        and self._monotonic() - self._last_watchdog_trigger_monotonic
                        < self._watchdog_cooldown_seconds
                    )
                ):
                    continue
                self._predictive_rebuild_days.add(day_key)
                self._watchdog_reconnect_in_progress = True
                self._watchdog_reconnect_monotonic = self._monotonic()
                self._last_watchdog_trigger_monotonic = self._watchdog_reconnect_monotonic
                self.connection_state.watchdog_recovery_pending = True
                _LOGGER.info(
                    "Cloud-MQTT Predictive Guard reconnect started: device=%s "
                    "expected_start=%s check_offset_minutes=%d "
                    "last_message_age_seconds=%.1f last_state=docked",
                    self._mask_device(device_id),
                    model.expected_start,
                    offset,
                    age,
                )
                result = await self._controlled_reconnect("Cloud-MQTT Predictive Guard")
                if not self.connection_state.connected:
                    self._watchdog_reconnect_in_progress = False
                return result
        return False

    async def _stop_predictive_guard(self) -> None:
        if self._predictive_task is None:
            return
        self._predictive_task.cancel()
        try:
            await self._predictive_task
        except asyncio.CancelledError:
            pass
        self._predictive_task = None

    async def status_payload(self, device_id: str) -> dict[str, Any] | None:
        status = await self._rest.device_status(device_id)
        extra = getattr(status, "extra", None) or {}
        payload: dict[str, Any] = dict(extra)
        if "vehicleState" not in payload:
            payload["state"] = getattr(getattr(status, "status", None), "value", None)
        # DeviceStatus loses missing-vs-zero. Only expose battery when upstream raw fields prove it.
        if "capacityRemaining" not in payload and "descriptiveCapacityRemaining" not in payload:
            battery = getattr(status, "battery", None)
            if battery not in (None, 0):
                payload["battery"] = battery
        return payload

    async def execute_command(self, device_id: str, command: str) -> None:
        """Send one validated control write through the pinned SDK API.

        This deliberately has no retry loop.  STOP is experimental: upstream maps
        ``MowerCommand.STOP`` to ``StartStop {\"on\": false}``, whose mower-task
        semantics remain unresolved (https://github.com/segwaynavimow/navimow-sdk/issues/22).
        """
        if self._stopping or self._sdk is None or not self.connection_state.connected:
            raise RuntimeError("cloud_unavailable")
        if device_id not in self._devices:
            raise ValueError("unknown_device")
        from mower_sdk.models import MowerCommand

        try:
            sdk_command = MowerCommand(command)
        except ValueError as exc:
            raise ValueError("unsupported_command") from exc
        async with self._command_lock:
            if self._stopping or self._sdk is None or not self.connection_state.connected:
                raise RuntimeError("cloud_unavailable")
            await self._rest.send_command(device_id, sdk_command)

    async def disconnect(self) -> None:
        self._stopping = True
        await self._stop_predictive_guard()
        await self._stop_watchdog()
        if self._sdk is not None:
            await self._run_sync(self._sdk.disconnect)
            self._sdk = None
