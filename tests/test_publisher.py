from __future__ import annotations

import asyncio
import json
import socket
from dataclasses import dataclass
from datetime import UTC, datetime

import pytest
from paho.mqtt import MQTTException

from navimow2mqtt.config import Settings
from navimow2mqtt.model.snapshot import Availability, Snapshot, Source, State
from navimow2mqtt.mqtt.publisher import LocalMQTTConnectionError, LocalMQTTPublisher


@dataclass
class Result:
    rc: int = 0
    waited: bool = False

    def wait_for_publish(self, timeout: float | None = None) -> None:
        self.waited = True

    def is_published(self) -> bool:
        return self.waited


class FakeClient:
    def __init__(self) -> None:
        self.will: tuple[object, ...] | None = None
        self.published: list[tuple[str, str | bytes, int, bool]] = []
        self.results: list[Result] = []
        self.operations: list[str] = []
        self.disconnected = False
        self.subscriptions: list[tuple[str, int]] = []
        self.on_connect: object | None = None
        self.on_message: object | None = None

    def username_pw_set(self, username: str, password: str | None = None) -> None:
        pass

    def tls_set(self) -> None:
        pass

    def will_set(self, topic: str, payload: str, qos: int, retain: bool) -> None:
        self.will = (topic, payload, qos, retain)

    def connect(self, host: str, port: int, keepalive: int) -> int:
        return 0

    def loop_start(self) -> None:
        pass

    def loop_stop(self) -> None:
        pass

    def disconnect(self) -> int:
        self.operations.append("disconnect")
        self.disconnected = True
        return 0

    def publish(self, topic: str, payload: str | bytes, qos: int, retain: bool) -> Result:
        self.published.append((topic, payload, qos, retain))
        result = Result()
        original_wait = result.wait_for_publish

        def wait(timeout: float | None = None) -> None:
            original_wait(timeout)
            self.operations.append(f"published:{topic}")

        result.wait_for_publish = wait  # type: ignore[method-assign]
        self.results.append(result)
        return result

    def subscribe(self, topic: str, qos: int = 0) -> tuple[int, int]:
        self.subscriptions.append((topic, qos))
        return (0, 1)


class FailingConnectClient(FakeClient):
    def __init__(self, error: BaseException | None = None, result: int = 0) -> None:
        super().__init__()
        self.error = error
        self.result = result

    def connect(self, host: str, port: int, keepalive: int) -> int:
        if self.error is not None:
            raise self.error
        return self.result


def settings() -> Settings:
    return Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "local"})


@pytest.mark.parametrize(
    "error",
    [
        ConnectionRefusedError("refused"),
        TimeoutError("timed out"),
        socket.gaierror(-2, "name lookup failed"),
        OSError("network unavailable"),
        MQTTException("paho connect failed"),
    ],
)
@pytest.mark.asyncio
async def test_expected_connect_errors_are_wrapped_safely(error: BaseException) -> None:
    async def run_sync(function: object, *args: object) -> object:
        return function(*args)  # type: ignore[operator]

    client = FailingConnectClient(error)
    publisher = LocalMQTTPublisher(settings(), lambda _client_id: client, run_sync)
    with pytest.raises(LocalMQTTConnectionError) as raised:
        await publisher.connect()
    assert raised.value.host == "local"
    assert raised.value.port == 1883
    assert raised.value.__cause__ is error


@pytest.mark.asyncio
async def test_nonzero_paho_connect_result_is_wrapped() -> None:
    async def run_sync(function: object, *args: object) -> object:
        return function(*args)  # type: ignore[operator]

    publisher = LocalMQTTPublisher(
        settings(), lambda _client_id: FailingConnectClient(result=5), run_sync
    )
    with pytest.raises(LocalMQTTConnectionError) as raised:
        await publisher.connect()
    assert isinstance(raised.value.__cause__, MQTTException)


@pytest.mark.asyncio
async def test_last_will_retained_publications_and_null_battery_policy() -> None:
    async def run_sync(function: object, *args: object) -> object:
        return function(*args)  # type: ignore[operator]

    client = FakeClient()
    publisher = LocalMQTTPublisher(settings(), lambda _client_id: client, run_sync)
    await publisher.connect()
    assert client.will == ("navimow2mqtt/bridge/status", "offline", 1, True)
    snap = Snapshot(
        "abc",
        "Navimow",
        Availability.ONLINE,
        State.DOCKED,
        None,
        datetime(2026, 8, 5, 15, tzinfo=UTC),
        Source.FAKE,
    )
    await publisher.publish_snapshot("abc", snap)
    assert all(item[2:] == (1, True) for item in client.published)
    battery = next(item for item in client.published if item[0].endswith("/battery"))
    assert battery[1] == b""
    status = next(item for item in client.published if item[0].endswith("/status"))
    assert json.loads(status[1])["schema_version"] == 1  # type: ignore[arg-type]
    assert json.loads(status[1])["battery"] is None  # type: ignore[arg-type]
    await publisher.disconnect()
    assert client.published[-1][0] == "navimow2mqtt/bridge/status"
    assert client.published[-1][1] == "offline"
    assert all(result.waited for result in client.results)
    assert client.operations[-2:] == ["published:navimow2mqtt/bridge/status", "disconnect"]
    assert client.disconnected


@pytest.mark.asyncio
async def test_commands_subscribe_on_connect_and_results_are_not_retained() -> None:
    async def run_sync(function: object, *args: object) -> object:
        return function(*args)  # type: ignore[operator]

    received: list[tuple[str, bytes]] = []

    async def handler(topic: str, payload: bytes) -> None:
        received.append((topic, payload))

    settings_with_commands = Settings.from_env(
        {
            "NAVIMOW_FAKE_MODE": "true",
            "MQTT_HOST": "local",
            "NAVIMOW_COMMANDS_ENABLED": "true",
        }
    )
    client = FakeClient()
    publisher = LocalMQTTPublisher(settings_with_commands, lambda _: client, run_sync)
    publisher.set_command_handler(handler)
    await publisher.connect()
    assert callable(client.on_connect)
    client.on_connect(client, None, {}, 0)  # type: ignore[operator]
    assert client.subscriptions == [("navimow2mqtt/+/set/command", 1)]
    assert callable(client.on_message)
    client.on_message(  # type: ignore[operator]
        client,
        None,
        type("Message", (), {"topic": "navimow2mqtt/mower/set/command", "payload": b"start"})(),
    )
    await asyncio.sleep(0)
    await asyncio.sleep(0)
    assert received == [("navimow2mqtt/mower/set/command", b"start")]
    await publisher.publish_command_result("mower", '{"status":"accepted"}')
    assert client.published[-1] == (
        "navimow2mqtt/mower/command/result",
        '{"status":"accepted"}',
        1,
        False,
    )


@pytest.mark.asyncio
async def test_commands_disabled_does_not_subscribe() -> None:
    async def run_sync(function: object, *args: object) -> object:
        return function(*args)  # type: ignore[operator]

    client = FakeClient()
    publisher = LocalMQTTPublisher(settings(), lambda _: client, run_sync)
    await publisher.connect()
    assert client.on_connect is None
    assert client.on_message is None
