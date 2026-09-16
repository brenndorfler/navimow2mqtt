from __future__ import annotations

import asyncio
import json
import logging
from types import SimpleNamespace
from typing import Any

import pytest
from mower_sdk.models import MowerCommand

from navimow2mqtt.cloud.real import RealCloudAdapter
from navimow2mqtt.cloud.rest import RestAdapter
from navimow2mqtt.cloud.token import ExternalTokenProvider
from navimow2mqtt.config import Secret
from navimow2mqtt.model.snapshot import DeviceInfo, State


class Recorder:
    def __init__(self) -> None:
        self.secrets: tuple[object, ...] = ()
        self.messages: list[tuple[str, str, dict[str, Any] | list[Any]]] = []

    def add_secret_values(self, values: tuple[object, ...]) -> None:
        self.secrets = values

    async def record(
        self,
        device: Any,
        topic: str,
        payload: dict[str, Any] | list[Any],
        **kwargs: Any,
    ) -> None:
        self.messages.append((device.name, topic, payload))


class API:
    def __init__(self) -> None:
        self.devices = [SimpleNamespace(id="abc", name="Mower")]
        self.reject_mqtt_info = False

    async def async_get_devices(self) -> list[Any]:
        return self.devices

    async def async_get_mqtt_user_info(self) -> dict[str, Any]:
        if self.reject_mqtt_info:
            error = RuntimeError("credential details must not leak")
            error.status_code = 401  # type: ignore[attr-defined]
            raise error
        return {
            "mqttHost": "cloud.example",
            "mqttUrl": "wss://cloud.example:443/mqtt?x=1",
            "userName": "user",
            "pwdInfo": "password",
        }

    async def async_get_device_status(self, device_id: str) -> Any:
        return None

    def set_token(self, token: str) -> None:
        pass

    async def async_send_command(self, device_id: str, command: MowerCommand) -> dict[str, Any]:
        return {"device": device_id, "command": command.value}


class MQTTInternals:
    def __init__(self) -> None:
        self.on_message: Any = None
        self.on_disconnected: Any = None
        self.subscriptions: list[str] = []
        self.client = SimpleNamespace(subscribe=self.subscriptions.append)

    def subscribe_all(self, product_key: str, device_name: str) -> None:
        for channel in ("state", "event", "attributes"):
            self.client.subscribe(f"/downlink/vehicle/abc/realtimeDate/{channel}")


class SDK:
    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs
        self._mqtt = MQTTInternals()
        self.state_callback: Any = None
        self.attributes_callback: Any = None
        self.event_callback: Any = None
        self.connected = False
        self.disconnected = False
        self.credential_updates = 0

        async def original(topic: str, payload: bytes, device_id: str) -> None:
            decoded = json.loads(payload)
            self.state_callback(
                SimpleNamespace(
                    device_id=device_id,
                    state=decoded.get("state"),
                    battery=decoded.get("battery", 0),
                )
            )

        self._mqtt.on_message = original

    def on_state(self, callback: Any) -> None:
        self.state_callback = callback

    def on_attributes(self, callback: Any) -> None:
        self.attributes_callback = callback

    def on_event(self, callback: Any) -> None:
        self.event_callback = callback

    def connect(self) -> None:
        self.connected = True
        self._mqtt.subscribe_all("", "")
        asyncio.get_running_loop().create_task(self._mqtt.on_ready())

    def disconnect(self) -> None:
        self.disconnected = True

    def update_mqtt_credentials(self, *args: Any) -> None:
        self.credential_updates += 1


class WatchdogSDK(SDK):
    """SDK double whose connect callback mirrors a real successful Paho connection."""

    created = 0

    def __init__(self, **kwargs: Any) -> None:
        type(self).created += 1
        super().__init__(**kwargs)

    def connect(self) -> None:
        self.connected = True
        self._mqtt.subscribe_all("", "")
        self._mqtt.client.on_connect(self._mqtt.client, None, {}, 0)
        asyncio.get_running_loop().create_task(self._mqtt.on_ready())


@pytest.mark.asyncio
async def test_actual_sdk_construction_and_guarded_state_callback() -> None:
    instances: list[SDK] = []
    recorder = Recorder()

    def factory(**kwargs: Any) -> SDK:
        instance = SDK(**kwargs)
        instances.append(instance)
        return instance

    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    adapter = RealCloudAdapter(
        RestAdapter(API()),
        ExternalTokenProvider(Secret("access-token")),
        asyncio.get_running_loop(),
        max_payload_bytes=100,
        sdk_factory=factory,
        run_sync=run_sync,
        recorder=recorder,  # type: ignore[arg-type]
    )
    assert (await adapter.discover_devices())[0].device_id == "abc"
    await adapter.connect()
    sdk = instances[0]
    assert sdk.kwargs["broker"] == "cloud.example"
    assert sdk.kwargs["port"] == 443
    assert sdk.kwargs["ws_path"] == "/mqtt?x=1"
    assert sdk.kwargs["records"] == API().devices
    assert all(record.id != "+" for record in sdk.kwargs["records"])
    assert sdk._mqtt.subscriptions == [
        "/downlink/vehicle/abc/realtimeDate/state",
        "/downlink/vehicle/abc/realtimeDate/event",
        "/downlink/vehicle/abc/realtimeDate/attributes",
        "/downlink/vehicle/abc/realtimeDate/location",
    ]
    assert all("#" not in topic and "+" not in topic for topic in sdk._mqtt.subscriptions)
    assert recorder.secrets == ("access-token", "user", "password")
    topic = "/downlink/vehicle/abc/realtimeDate/state"
    await sdk._mqtt.on_message(topic, b'{"state":"isDocked"}', "abc")
    event = await asyncio.wait_for(adapter.events.get(), timeout=0.1)
    assert event.payload == {"state": "isDocked"}
    for channel in ("attributes", "event", "location"):
        channel_topic = f"/downlink/vehicle/abc/realtimeDate/{channel}"
        await sdk._mqtt.on_message(channel_topic, b'{"observed":true}', "abc")
    location_topic = "/downlink/vehicle/abc/realtimeDate/location"
    await sdk._mqtt.on_message(
        location_topic,
        b'[{"postureX":1},false,{"postureX":2}]',
        "abc",
    )
    assert [item[1].rsplit("/", 1)[-1] for item in recorder.messages] == [
        "state",
        "attributes",
        "event",
        "location",
        "location",
    ]
    assert all(item[0] == "Mower" for item in recorder.messages)
    await asyncio.sleep(0)
    queued_events: list[Any] = []
    while not adapter.events.empty():
        queued_events.append(adapter.events.get_nowait())
    location_events = [event for event in queued_events if event.channel == "location"]
    assert [event.payload for event in location_events] == [
        {"observed": True},
        {"postureX": 1},
        {"postureX": 2},
    ]
    assert location_events[1].received_at < location_events[2].received_at
    assert recorder.messages[-1][2] == [
        {"postureX": 1},
        False,
        {"postureX": 2},
    ]
    await sdk._mqtt.on_message(topic, b"x" * 101, "abc")
    await asyncio.sleep(0)
    assert adapter.events.empty()
    adapter._on_state(SimpleNamespace(device_id="abc", state="unknown", battery=0))
    event = await asyncio.wait_for(adapter.events.get(), timeout=0.1)
    assert "battery" not in event.payload
    await adapter.disconnect()
    assert sdk.disconnected
    adapter._on_state(SimpleNamespace(device_id="abc", state="docked", battery=80))
    await sdk._mqtt.on_message(topic, b'{"state":"mowing","battery":70}', "abc")
    await asyncio.sleep(0)
    assert adapter.events.empty()
    assert adapter._raw_state == {}


@pytest.mark.asyncio
async def test_disconnect_auth_failure_emits_auth_required_and_stops_sdk() -> None:
    instances: list[SDK] = []
    api = API()

    def factory(**kwargs: Any) -> SDK:
        instance = SDK(**kwargs)
        instances.append(instance)
        return instance

    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    adapter = RealCloudAdapter(
        RestAdapter(api),
        ExternalTokenProvider(Secret("access-token")),
        asyncio.get_running_loop(),
        max_payload_bytes=100,
        sdk_factory=factory,
        run_sync=run_sync,
    )
    await adapter.discover_devices()
    await adapter.connect()
    api.reject_mqtt_info = True
    await instances[0]._mqtt.on_disconnected()
    event = await asyncio.wait_for(adapter.events.get(), timeout=0.1)
    assert event.channel == "auth_required"
    assert instances[0].disconnected


async def test_unsafe_device_id_never_becomes_wildcard_subscription() -> None:
    api = API()
    api.devices.append(SimpleNamespace(id="bad+id", name="Unsafe"))
    adapter = RealCloudAdapter(
        RestAdapter(api),
        ExternalTokenProvider(Secret("access-token")),
        asyncio.get_running_loop(),
        max_payload_bytes=100,
        sdk_factory=SDK,
    )
    devices = await adapter.discover_devices()
    assert [device.device_id for device in devices] == ["abc"]
    assert all(record.id != "bad+id" for record in adapter._records)


def test_sdk_full_payload_debug_log_is_suppressed(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    logging.getLogger("mower_sdk.mqtt").debug(
        "NavimowMQTT payload: topic=%s payload=%s", "location", "secret-payload"
    )
    assert "secret-payload" not in caplog.text


async def _connected_adapter(
    *,
    monotonic: Any = None,
    watchdog_enabled: bool = False,
    sdk_type: type[SDK] = SDK,
    **watchdog: Any,
) -> tuple[RealCloudAdapter, SDK]:
    instances: list[SDK] = []

    def factory(**kwargs: Any) -> SDK:
        instance = sdk_type(**kwargs)
        instances.append(instance)
        return instance

    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    kwargs = {"monotonic": monotonic} if monotonic is not None else {}
    adapter = RealCloudAdapter(
        RestAdapter(API()),
        ExternalTokenProvider(Secret("access-secret")),
        asyncio.get_running_loop(),
        max_payload_bytes=100,
        sdk_factory=factory,
        run_sync=run_sync,
        watchdog_enabled=watchdog_enabled,
        **watchdog,
        **kwargs,
    )
    await adapter.discover_devices()
    await adapter.connect()
    return adapter, instances[0]


@pytest.mark.asyncio
async def test_control_writes_are_serialized_and_stop_uses_sdk_enum() -> None:
    class CommandAPI(API):
        def __init__(self) -> None:
            super().__init__()
            self.commands: list[MowerCommand] = []
            self.in_flight = 0
            self.maximum_in_flight = 0

        async def async_send_command(
            self, device_id: str, command: MowerCommand
        ) -> dict[str, Any]:
            assert device_id == "abc"
            self.in_flight += 1
            self.maximum_in_flight = max(self.maximum_in_flight, self.in_flight)
            self.commands.append(command)
            await asyncio.sleep(0)
            self.in_flight -= 1
            return {"ok": True}

    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    api = CommandAPI()
    adapter = RealCloudAdapter(
        RestAdapter(api),
        ExternalTokenProvider(Secret("access-token")),
        asyncio.get_running_loop(),
        max_payload_bytes=100,
        sdk_factory=WatchdogSDK,
        run_sync=run_sync,
    )
    await adapter.discover_devices()
    await adapter.connect()
    await asyncio.gather(
        adapter.execute_command("abc", "pause"),
        adapter.execute_command("abc", "stop"),
    )
    assert api.maximum_in_flight == 1
    assert api.commands == [MowerCommand.PAUSE, MowerCommand.STOP]
    await adapter.disconnect()


@pytest.mark.parametrize(
    ("reason", "classification"),
    ((7, "connection_lost"), (16, "keepalive_timeout")),
)
@pytest.mark.asyncio
async def test_cloud_disconnect_reason_logging(
    reason: int,
    classification: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    moments = iter((10.0, 25.0))
    adapter, sdk = await _connected_adapter(monotonic=lambda: next(moments))
    caplog.set_level(logging.INFO, logger="navimow2mqtt.cloud.real")

    sdk._mqtt.client.on_connect(sdk._mqtt.client, None, {}, 0)
    sdk._mqtt.client.on_disconnect(sdk._mqtt.client, None, reason)

    assert classification in caplog.text
    assert "broker=cloud.example" in caplog.text
    assert "connected_duration_seconds=15.0" in caplog.text
    assert adapter.connection_state.disconnect_count == 1


@pytest.mark.asyncio
async def test_cloud_reconnect_counter_and_last_message_timestamp() -> None:
    moments = iter((1.0, 2.0, 3.0, 5.0))
    adapter, sdk = await _connected_adapter(monotonic=lambda: next(moments))
    client = sdk._mqtt.client
    client.on_connect(client, None, {}, 0)
    assert adapter.connection_state.last_message_at is None

    await sdk._mqtt.on_message(
        "/downlink/vehicle/abc/realtimeDate/state",
        b'{"state":"isDocked"}',
        "abc",
    )
    first_message_at = adapter.connection_state.last_message_at
    assert first_message_at is not None

    client.on_disconnect(client, None, 7)
    client.on_connect(client, None, {}, 0)
    assert adapter.connection_state.reconnect_count == 1
    assert adapter.connection_state.disconnect_count == 1
    assert adapter.connection_state.last_message_at == first_message_at


@pytest.mark.asyncio
async def test_cloud_diagnostics_never_log_secrets(
    caplog: pytest.LogCaptureFixture,
) -> None:
    adapter, sdk = await _connected_adapter()
    caplog.set_level(logging.INFO, logger="navimow2mqtt.cloud.real")
    client = sdk._mqtt.client

    client.on_connect_fail(client, None)
    client.on_disconnect(client, None, 7)

    assert "Cloud-MQTT-Verbindungsversuch fehlgeschlagen" in caplog.text
    for secret in ("access-secret", "password", "user"):
        assert secret not in caplog.text
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_regular_cloud_disconnect_is_not_logged_as_error(
    caplog: pytest.LogCaptureFixture,
) -> None:
    adapter, sdk = await _connected_adapter()
    caplog.set_level(logging.INFO, logger="navimow2mqtt.cloud.real")
    client = sdk._mqtt.client

    client.on_connect(client, None, {}, 0)
    client.on_disconnect(client, None, 0)

    assert "reason=regular_disconnect" in caplog.text
    assert not [record for record in caplog.records if record.levelno >= logging.WARNING]
    await adapter.disconnect()


class MonotonicClock:
    def __init__(self, value: float = 0.0) -> None:
        self.value = value

    def __call__(self) -> float:
        return self.value


async def _watchdog_adapter(
    clock: MonotonicClock, **settings: Any
) -> tuple[RealCloudAdapter, SDK]:
    WatchdogSDK.created = 0
    adapter, sdk = await _connected_adapter(
        monotonic=clock,
        watchdog_enabled=True,
        watchdog_active_seconds=120,
        watchdog_idle_seconds=2700,
        watchdog_check_interval_seconds=15,
        watchdog_cooldown_seconds=300,
        sdk_type=WatchdogSDK,
        **settings,
    )
    return adapter, sdk


async def _payload(sdk: SDK, state: str = "isRunning") -> None:
    await sdk._mqtt.on_message(
        "/downlink/vehicle/abc/realtimeDate/state",
        json.dumps({"state": state}).encode(),
        "abc",
    )


@pytest.mark.asyncio
async def test_watchdog_disabled_never_reconnects() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _connected_adapter(monotonic=clock, watchdog_enabled=False)
    sdk._mqtt.client.on_connect(sdk._mqtt.client, None, {}, 0)
    await _payload(sdk)
    clock.value = 10_000
    assert not await adapter._check_watchdog()
    assert not sdk.disconnected
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_active_threshold_and_startup_guard() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    assert not await adapter._check_watchdog()  # no payload after startup
    await _payload(sdk)
    clock.value = 119
    assert not await adapter._check_watchdog()
    clock.value = 121
    assert await adapter._check_watchdog()
    assert sdk.disconnected
    assert adapter.connection_state.watchdog_trigger_count == 1
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_idle_uses_longer_threshold() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await _payload(sdk, "isDocked")
    adapter._device_states["second"] = State.IDLE
    clock.value = 120
    assert not await adapter._check_watchdog()
    clock.value = 2701
    assert await adapter._check_watchdog()
    assert sdk.disconnected
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_uses_active_timeout_when_any_device_is_active() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await _payload(sdk, "isDocked")
    adapter._devices["second"] = DeviceInfo("second", "Second mower")
    adapter._device_states["second"] = State.MOWING
    clock.value = 121
    assert await adapter._check_watchdog()
    assert sdk.disconnected
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_treats_evidenced_location_vehicle_state_four_as_active() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await sdk._mqtt.on_message(
        "/downlink/vehicle/abc/realtimeDate/location",
        b'[{"vehicleState":4}]',
        "abc",
    )
    clock.value = 121
    assert await adapter._check_watchdog()
    assert sdk.disconnected
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_skips_disconnected_and_enforces_cooldown() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await _payload(sdk)
    adapter.connection_state.connected = False
    clock.value = 121
    assert not await adapter._check_watchdog()
    adapter.connection_state.connected = True
    assert await adapter._check_watchdog()
    adapter._watchdog_reconnect_in_progress = False
    clock.value = 200
    assert not await adapter._check_watchdog()
    clock.value = 422
    assert await adapter._check_watchdog()
    assert adapter.connection_state.watchdog_trigger_count == 2
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_payload_resets_timer_and_reuses_credential_path(
    caplog: pytest.LogCaptureFixture,
) -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await _payload(sdk)
    clock.value = 121
    assert await adapter._check_watchdog()
    rebuilt_sdk = adapter._sdk
    assert rebuilt_sdk is not sdk
    assert rebuilt_sdk.connected
    assert sdk.disconnected
    assert WatchdogSDK.created == 2
    clock.value = 123
    caplog.set_level(logging.INFO, logger="navimow2mqtt.cloud.real")
    await _payload(rebuilt_sdk)
    assert "Cloud-MQTT Watchdog recovery" in caplog.text
    clock.value = 200
    assert not await adapter._check_watchdog()
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_watchdog_credential_failure_releases_lock(
    caplog: pytest.LogCaptureFixture,
) -> None:
    clock = MonotonicClock()
    api = API()
    instances: list[SDK] = []

    def factory(**kwargs: Any) -> SDK:
        instance = WatchdogSDK(**kwargs)
        instances.append(instance)
        return instance

    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    adapter = RealCloudAdapter(
        RestAdapter(api),
        ExternalTokenProvider(Secret("access-secret")),
        asyncio.get_running_loop(),
        max_payload_bytes=100,
        sdk_factory=factory,
        run_sync=run_sync,
        monotonic=clock,
        watchdog_enabled=True,
    )
    await adapter.discover_devices()
    await adapter.connect()
    await _payload(instances[0])
    api.reject_mqtt_info = True
    clock.value = 121
    caplog.set_level(logging.INFO, logger="navimow2mqtt.cloud.real")
    assert not await adapter._check_watchdog()
    assert not adapter._refresh_lock.locked()
    assert not adapter._watchdog_reconnect_in_progress
    assert "Cloud-MQTT Watchdog reconnect failed" in caplog.text
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_location_activity_hint_expires_but_normalized_state_remains_active() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await sdk._mqtt.on_message(
        "/downlink/vehicle/abc/realtimeDate/location",
        b'[{"vehicleState":4}]',
        "abc",
    )
    clock.value = 301
    assert not adapter._device_is_active("abc", State.UNKNOWN, clock())
    clock.value = 2701
    assert await adapter._check_watchdog()
    await adapter.disconnect()

    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await _payload(sdk, "isRunning")
    clock.value = 301
    assert adapter._device_is_active("abc", State.MOWING, clock())
    assert await adapter._check_watchdog()
    await adapter.disconnect()


@pytest.mark.asyncio
async def test_external_disconnect_keeps_existing_credential_update_path() -> None:
    clock = MonotonicClock()
    adapter, sdk = await _watchdog_adapter(clock)
    await _payload(sdk)
    adapter.connection_state.connected = False
    await adapter._on_disconnected()
    assert sdk.credential_updates == 1
    assert not adapter._refresh_lock.locked()
    await adapter.disconnect()
