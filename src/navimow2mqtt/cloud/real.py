"""Read-only adapter matching the construction used by NavimowHA."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlparse

from navimow2mqtt.model.snapshot import DeviceInfo
from navimow2mqtt.recording.raw import RawMQTTRecorder

from .events import CloudEvent
from .rest import CloudAuthenticationError, RestAdapter
from .token import TokenProvider, TokenUnavailableError
from .topics import CloudPayloadError, parse_cloud_message

_LOGGER = logging.getLogger(__name__)


class _SDKPayloadLogFilter(logging.Filter):
    """Suppress the pinned SDK's full raw-payload DEBUG message."""

    def filter(self, record: logging.LogRecord) -> bool:
        return not str(record.msg).startswith("NavimowMQTT payload:")


_SDK_LOGGER = logging.getLogger("mower_sdk.mqtt")
if not any(isinstance(item, _SDKPayloadLogFilter) for item in _SDK_LOGGER.filters):
    _SDK_LOGGER.addFilter(_SDKPayloadLogFilter())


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
    ) -> None:
        self._rest = rest
        self._token_provider = token_provider
        self._loop = loop
        self._max_payload_bytes = max_payload_bytes
        self._connect_timeout_seconds = connect_timeout_seconds
        self._sdk_factory = sdk_factory
        self._run_sync = run_sync
        self._recorder = recorder
        self._sdk: Any | None = None
        self._records: list[Any] = []
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()
        self._refresh_lock = asyncio.Lock()
        self._stopping = False
        self._ready = asyncio.Event()
        self._raw_state: dict[str, dict[str, Any]] = {}
        self._devices: dict[str, DeviceInfo] = {}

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
        mqtt_info = await self._rest.mqtt_user_info()
        if self._recorder is not None:
            self._recorder.add_secret_values(
                (
                    self._token_provider.token.reveal(),
                    mqtt_info.get("userName"),
                    mqtt_info.get("pwdInfo"),
                )
            )
        self._sdk = self._build_sdk(mqtt_info)
        self._sdk.on_state(self._on_state)
        self._sdk.on_attributes(self._on_attributes)
        self._sdk.on_event(self._on_event)
        self._install_raw_guard()
        self._install_location_subscription()
        self._sdk._mqtt.on_ready = self._on_ready
        self._sdk._mqtt.on_disconnected = self._on_disconnected
        await self._run_sync(self._sdk.connect)
        await asyncio.wait_for(self._ready.wait(), timeout=self._connect_timeout_seconds)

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
            if message.channel == "location":
                _LOGGER.debug(
                    "Location-Payload empfangen: samples=%d device=%s",
                    len(message.samples),
                    self._mask_device(device_id),
                )
                for index, sample in enumerate(message.samples):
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
                token = await self._token_provider.access_token()
                self._rest.update_token(token)
                info = await self._rest.mqtt_user_info()
                token = self._token_provider.token.reveal()
                if self._recorder is not None:
                    self._recorder.add_secret_values(
                        (token, info.get("userName"), info.get("pwdInfo"))
                    )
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

    async def disconnect(self) -> None:
        self._stopping = True
        if self._sdk is not None:
            await self._run_sync(self._sdk.disconnect)
            self._sdk = None
