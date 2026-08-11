from __future__ import annotations

import asyncio
import json
import logging
from types import SimpleNamespace
from typing import Any

import pytest

from navimow2mqtt.cloud.real import RealCloudAdapter
from navimow2mqtt.cloud.rest import RestAdapter
from navimow2mqtt.cloud.token import ExternalTokenProvider
from navimow2mqtt.config import Secret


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
        pass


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
