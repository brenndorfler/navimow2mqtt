from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime, timedelta

import pytest

from navimow2mqtt.cloud.events import CloudEvent
from navimow2mqtt.commands import (
    MowerCommand,
    command_allowed_in_state,
    parse_command_payload,
    parse_command_topic,
)
from navimow2mqtt.config import Settings
from navimow2mqtt.model.snapshot import Availability, DeviceInfo, Snapshot, Source, State
from navimow2mqtt.service import BridgeService


@pytest.mark.parametrize("value", ["start", " PAUSE ", "ReSuMe", "dock", "STOP"])
def test_command_payload_allowlist(value: str) -> None:
    parsed = parse_command_payload(value.encode())
    assert parsed.value is MowerCommand(value.strip().lower())


@pytest.mark.parametrize("value", [b"", b"reboot", b'{"command":"start"}', b"\xff"])
def test_command_payload_rejects_non_allowlisted_input(value: bytes) -> None:
    assert parse_command_payload(value).value is None


def test_command_topic_requires_exact_safe_shape() -> None:
    assert (
        parse_command_topic("navimow2mqtt/test-device-001-a1b2c3d4e5/set/command", "navimow2mqtt")
        == "test-device-001-a1b2c3d4e5"
    )
    assert parse_command_topic("navimow2mqtt/+/set/command", "navimow2mqtt") is None
    assert parse_command_topic("navimow2mqtt/a/set/command/extra", "navimow2mqtt") is None
    assert parse_command_topic("navimow/a/set/command", "navimow2mqtt") is None


@pytest.mark.parametrize(
    ("command", "state", "allowed"),
    [
        (MowerCommand.START, State.DOCKED, True),
        (MowerCommand.START, State.IDLE, True),
        (MowerCommand.PAUSE, State.MOWING, True),
        (MowerCommand.RESUME, State.PAUSED, True),
        (MowerCommand.DOCK, State.IDLE, True),
        (MowerCommand.STOP, State.PAUSED, True),
        (MowerCommand.PAUSE, State.DOCKED, False),
        (MowerCommand.STOP, State.RETURNING, False),
    ],
)
def test_conservative_state_preconditions(
    command: MowerCommand, state: State, allowed: bool
) -> None:
    assert command_allowed_in_state(command, state) is allowed


class Publisher:
    def __init__(self) -> None:
        self.handler: object | None = None
        self.results: list[tuple[str, dict[str, object]]] = []

    def set_command_handler(self, handler: object) -> None:
        self.handler = handler

    async def connect(self) -> None:
        return

    async def publish_bridge_status(self, _status: str) -> None:
        return

    async def publish_snapshot(self, _key: str, _snapshot: Snapshot) -> None:
        return

    async def publish_command_result(self, device: str, payload: str) -> None:
        self.results.append((device, json.loads(payload)))

    async def disconnect(self) -> None:
        return


class Cloud:
    def __init__(self) -> None:
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()
        self.calls: list[tuple[str, str]] = []
        self.fail = False
        self.error_text = "cloud timed out"

    async def discover_devices(self) -> list[DeviceInfo]:
        return [DeviceInfo("mower", "Mower")]

    async def connect(self) -> None:
        return

    async def status_payload(self, _device_id: str) -> dict[str, object] | None:
        return {"state": "docked"}

    async def execute_command(self, device_id: str, command: str) -> None:
        self.calls.append((device_id, command))
        if self.fail:
            raise TimeoutError(self.error_text)

    async def disconnect(self) -> None:
        return


def command_settings(*, enabled: bool = True) -> Settings:
    return Settings.from_env(
        {
            "NAVIMOW_FAKE_MODE": "true",
            "MQTT_HOST": "unused",
            "NAVIMOW_COMMANDS_ENABLED": str(enabled).lower(),
            "NAVIMOW_MQTT_INITIAL_WAIT_SECONDS": "0",
        }
    )


async def make_service(
    state: State, *, age: float = 0, enabled: bool = True
) -> tuple[BridgeService, Cloud, Publisher]:
    cloud = Cloud()
    publisher = Publisher()
    service = BridgeService(command_settings(enabled=enabled), cloud, publisher)  # type: ignore[arg-type]
    service._devices = {"mower": DeviceInfo("mower", "Mower")}
    service._keys = {"mower": "mower"}
    await service.cache.put(
        Snapshot(
            "mower",
            "Mower",
            Availability.ONLINE,
            state,
            80,
            datetime.now(UTC) - timedelta(seconds=age),
            Source.CLOUD_MQTT,
        )
    )
    return service, cloud, publisher


@pytest.mark.parametrize(
    ("command", "state"),
    [
        ("start", State.DOCKED),
        ("pause", State.MOWING),
        ("resume", State.PAUSED),
        ("dock", State.IDLE),
        ("stop", State.MOWING),
    ],
)
async def test_accepted_command_has_one_write_and_non_synthetic_result(
    command: str, state: State
) -> None:
    service, cloud, publisher = await make_service(state)
    await service.handle_local_command("navimow2mqtt/mower/set/command", f" {command} ".encode())
    assert cloud.calls == [("mower", command)]
    assert publisher.results[0][1]["status"] == "accepted"


async def test_unsupported_unknown_stale_and_invalid_state_never_write() -> None:
    service, cloud, publisher = await make_service(State.DOCKED)
    await service.handle_local_command("navimow2mqtt/mower/set/command", b"reboot")
    await service.handle_local_command("navimow2mqtt/unknown/set/command", b"start")
    await service.handle_local_command("navimow2mqtt/mower/set/command", b"pause")
    assert cloud.calls == []
    assert [item[1]["reason"] for item in publisher.results] == [
        "unsupported_command",
        "unknown_device",
        "invalid_state",
    ]
    stale_service, stale_cloud, stale_publisher = await make_service(State.DOCKED, age=301)
    await stale_service.handle_local_command("navimow2mqtt/mower/set/command", b"start")
    assert stale_cloud.calls == []
    assert stale_publisher.results[0][1]["reason"] == "stale_state"


async def test_cloud_failure_logs_a_sanitized_traceback_once_without_retry(
    caplog: pytest.LogCaptureFixture,
) -> None:
    service, cloud, publisher = await make_service(State.MOWING)
    cloud.fail = True
    cloud.error_text = "response-secret"
    caplog.set_level("ERROR", logger="navimow2mqtt.service")
    await service.handle_local_command("navimow2mqtt/mower/set/command", b"dock")
    assert cloud.calls == [("mower", "dock")]
    result = publisher.results[0][1]
    assert result["status"] == "failed"
    assert result["reason"] == "cloud_error"
    assert result["error_type"] == "TimeoutError"
    assert "Traceback" in caplog.text
    assert "response-secret" not in caplog.text


async def test_device_topic_key_resolves_to_cloud_device_and_result_uses_same_key() -> None:
    service, cloud, publisher = await make_service(State.DOCKED)
    service._devices = {"TEST_DEVICE_001": DeviceInfo("TEST_DEVICE_001", "Mower")}
    service._keys = {"TEST_DEVICE_001": "test-device-001-a1b2c3d4e5"}
    snapshot = await service.cache.get("mower")
    assert snapshot is not None
    await service.cache.put(
        Snapshot(
            "TEST_DEVICE_001",
            snapshot.name,
            snapshot.availability,
            snapshot.state,
            snapshot.battery,
            snapshot.updated_at,
            snapshot.source,
        )
    )
    await service.handle_local_command(
        "navimow2mqtt/test-device-001-a1b2c3d4e5/set/command", b"start"
    )
    assert cloud.calls == [("TEST_DEVICE_001", "start")]
    assert publisher.results[0][0] == "test-device-001-a1b2c3d4e5"
    assert publisher.results[0][1]["device"] == "test-device-001-a1b2c3d4e5"


async def test_commands_disabled_does_not_register_handler() -> None:
    service, _cloud, publisher = await make_service(State.DOCKED, enabled=False)
    await service.start()
    assert publisher.handler is None
