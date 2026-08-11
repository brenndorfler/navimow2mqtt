from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from navimow2mqtt.cloud.events import CloudEvent
from navimow2mqtt.cloud.fake import FakeCloudAdapter
from navimow2mqtt.cloud.rest import CloudAuthenticationError
from navimow2mqtt.config import Settings
from navimow2mqtt.model.snapshot import DeviceInfo, Snapshot, State
from navimow2mqtt.service import BridgeService


class RecordingPublisher:
    def __init__(self) -> None:
        self.statuses: list[str] = []
        self.snapshots: list[tuple[str, Snapshot]] = []
        self.connected = False
        self.disconnected = False

    async def connect(self) -> None:
        self.connected = True

    async def publish_bridge_status(self, status: str) -> None:
        self.statuses.append(status)

    async def publish_snapshot(self, key: str, snapshot: Snapshot) -> None:
        self.snapshots.append((key, snapshot))

    async def disconnect(self) -> None:
        self.statuses.append("offline")
        self.disconnected = True


class StubCloud:
    def __init__(self, devices: list[DeviceInfo], status: dict[str, Any] | None = None) -> None:
        self.devices = devices
        self.status = status
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()
        self.status_calls = 0
        self.connected = False
        self.disconnected = False

    async def discover_devices(self) -> list[DeviceInfo]:
        return self.devices

    async def connect(self) -> None:
        self.connected = True

    async def status_payload(self, device_id: str) -> dict[str, Any] | None:
        self.status_calls += 1
        await asyncio.sleep(0)
        return self.status

    async def disconnect(self) -> None:
        self.disconnected = True


class AuthFailedCloud(StubCloud):
    async def discover_devices(self) -> list[DeviceInfo]:
        raise CloudAuthenticationError("rejected")


class FailingStatusCloud(StubCloud):
    async def status_payload(self, device_id: str) -> dict[str, Any] | None:
        self.status_calls += 1
        raise OSError("transient")


class FailingShutdownCloud(StubCloud):
    async def disconnect(self) -> None:
        raise RuntimeError("shutdown failed")


def settings(*, fake: bool = False) -> Settings:
    env = {
        "NAVIMOW_FAKE_MODE": str(fake).lower(),
        "NAVIMOW_MQTT_INITIAL_WAIT_SECONDS": "0",
        "NAVIMOW_HTTP_FALLBACK_MIN_INTERVAL_SECONDS": "60",
        "NAVIMOW_STATE_STALE_SECONDS": "1",
        "MQTT_HOST": "unused",
    }
    if not fake:
        env["NAVIMOW_ACCESS_TOKEN"] = "secret"
    return Settings.from_env(env)


@pytest.mark.asyncio
async def test_initial_http_fallback_and_throttling() -> None:
    cloud = StubCloud([DeviceInfo("a", "One")], {"state": "isDocked", "battery": 80})
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    await service.start()
    assert cloud.status_calls == 1
    assert publisher.snapshots[-1][1].state is State.DOCKED
    await service.ensure_http_fallback("a")
    assert cloud.status_calls == 1
    await service.stop()


@pytest.mark.asyncio
async def test_parallel_fallback_requests_are_coalesced() -> None:
    cloud = StubCloud([DeviceInfo("a", "One")], {"state": "idle", "battery": 80})
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    service._devices = {"a": cloud.devices[0]}
    service._keys = {"a": "a"}
    first, second = await asyncio.gather(
        service.ensure_http_fallback("a", force=True),
        service.ensure_http_fallback("a", force=True),
    )
    assert first == second
    assert cloud.status_calls == 1


@pytest.mark.asyncio
async def test_multiple_devices_and_out_of_order_events() -> None:
    cloud = StubCloud([DeviceInfo("a", "One"), DeviceInfo("b", "Two")])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    service._devices = {device.device_id: device for device in cloud.devices}
    service._keys = {"a": "a", "b": "b"}
    await service.handle_event(CloudEvent("a", "state", {"state": "mowing", "battery": 70}))
    current = await service.cache.get("a")
    assert current is not None
    older = replace(current, state=State.DOCKED, updated_at=current.updated_at.replace(year=2020))
    assert not await service.cache.put(older)
    await service.handle_event(CloudEvent("b", "state", {"state": "charging", "battery": 40}))
    assert {snapshot.device_id for _, snapshot in publisher.snapshots} == {"a", "b"}


@pytest.mark.asyncio
async def test_event_receive_time_prevents_queued_old_event_overwrite() -> None:
    cloud = StubCloud([DeviceInfo("a", "One")])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    service._devices = {"a": cloud.devices[0]}
    service._keys = {"a": "a"}
    now = datetime.now(UTC)
    await service.handle_event(
        CloudEvent("a", "state", {"state": "mowing", "battery": 70}, received_at=now)
    )
    await service.handle_event(
        CloudEvent(
            "a",
            "state",
            {"state": "docked", "battery": 80},
            received_at=now - timedelta(seconds=1),
        )
    )
    assert (await service.cache.get("a")).state is State.MOWING  # type: ignore[union-attr]
    assert len(publisher.snapshots) == 1


@pytest.mark.asyncio
async def test_empty_device_list_is_degraded() -> None:
    cloud = StubCloud([])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    await service.start()
    assert publisher.statuses == ["starting", "degraded"]
    assert not cloud.connected
    await service.stop()


@pytest.mark.asyncio
async def test_duplicate_device_ids_are_degraded() -> None:
    cloud = StubCloud([DeviceInfo("same", "One"), DeviceInfo("same", "Two")])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    await service.start()
    assert publisher.statuses == ["starting", "degraded"]
    assert not cloud.connected
    await service.stop()


@pytest.mark.asyncio
async def test_rejected_external_token_sets_auth_required() -> None:
    cloud = AuthFailedCloud([])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    await service.start()
    assert publisher.statuses == ["starting", "auth_required"]
    await service.stop()


@pytest.mark.asyncio
async def test_runtime_auth_event_sets_auth_required_without_retry() -> None:
    cloud = StubCloud([DeviceInfo("a", "One")])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    await service.handle_event(CloudEvent("", "auth_required", {}))
    assert publisher.statuses == ["auth_required"]
    await service.check_stale()
    assert cloud.status_calls == 0


@pytest.mark.asyncio
async def test_transient_stale_fallback_is_degraded_and_backed_off() -> None:
    cloud = FailingStatusCloud([DeviceInfo("a", "One")])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher, monotonic=lambda: 100.0)  # type: ignore[arg-type]
    service._devices = {"a": cloud.devices[0]}
    service._keys = {"a": "a"}
    await service.check_stale()
    assert publisher.statuses == ["degraded"]
    assert cloud.status_calls == 1
    await service.check_stale()
    assert cloud.status_calls == 1


@pytest.mark.asyncio
async def test_cloud_shutdown_failure_does_not_skip_local_disconnect() -> None:
    cloud = FailingShutdownCloud([])
    publisher = RecordingPublisher()
    service = BridgeService(settings(), cloud, publisher)  # type: ignore[arg-type]
    await service.stop()
    assert publisher.disconnected


@pytest.mark.asyncio
async def test_fake_mode_uses_no_rest_fallback_and_needs_no_real_wait() -> None:
    cloud = FakeCloudAdapter(interval_seconds=0)
    publisher = RecordingPublisher()
    service = BridgeService(settings(fake=True), cloud, publisher)  # type: ignore[arg-type]
    await service.start()
    await cloud.events.join()
    assert publisher.snapshots
    assert publisher.snapshots[-1][1].state is State.UNKNOWN
    assert publisher.snapshots[-1][1].battery is None
    await service.stop()
    assert cloud._task is None
    assert publisher.disconnected
