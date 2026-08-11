from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest

from navimow2mqtt.cloud.events import CloudEvent
from navimow2mqtt.config import Settings
from navimow2mqtt.model.cache import ExperimentalLocationCache
from navimow2mqtt.model.normalize import normalize_experimental_location
from navimow2mqtt.model.snapshot import DeviceInfo, ExperimentalLocationFields
from navimow2mqtt.mqtt.publisher import LocalMQTTPublisher
from navimow2mqtt.service import BridgeService

NOW = datetime(2026, 8, 8, 10, tzinfo=UTC)


def test_feature_flag_defaults_to_false_and_is_configurable() -> None:
    default = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "local"})
    enabled = Settings.from_env(
        {
            "NAVIMOW_FAKE_MODE": "true",
            "MQTT_HOST": "local",
            "NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS": "true",
        }
    )
    assert not default.experimental_location_fields
    assert enabled.experimental_location_fields


def test_numeric_strings_and_partition_order_are_normalized_without_semantics() -> None:
    snapshot = normalize_experimental_location(
        "abc",
        {
            "type": "1",
            "currentMowBoundary": "14.0",
            "currentMowProgress": "42.5",
            "action": "8",
            "subAction": 6,
            "mowingWeekArea": "123.4",
            "subtotalArea": 56.7,
            "partitionIds": [17, "14", "3.0"],
        },
        received_at=NOW,
    )
    assert snapshot is not None
    assert snapshot.type_raw == 1
    assert snapshot.current_mow_boundary == 14
    assert snapshot.current_mow_progress == 42.5
    assert snapshot.action_raw == 8
    assert snapshot.sub_action_raw == 6
    assert snapshot.mowing_week_area == 123.4
    assert snapshot.subtotal_area == 56.7
    assert snapshot.partition_ids == (17, 14, 3)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("type", True),
        ("type", 1.0),
        ("currentMowBoundary", "1.5"),
        ("currentMowProgress", float("nan")),
        ("action", "unknown"),
        ("subAction", float("inf")),
        ("mowingWeekArea", ""),
        ("subtotalArea", "Infinity"),
        ("partitionIds", "14"),
        ("partitionIds", [14.0]),
        ("partitionIds", [True, "bad"]),
    ],
)
def test_invalid_experimental_values_do_not_create_snapshot(field: str, value: object) -> None:
    assert normalize_experimental_location("abc", {field: value}, received_at=NOW) is None


@pytest.mark.asyncio
async def test_partial_payload_preserves_values_and_old_event_is_rejected() -> None:
    cache = ExperimentalLocationCache()
    first = await cache.update("abc", {"type": 1, "action": 8, "partitionIds": [14, 17]}, NOW)
    assert first is not None
    partial = await cache.update(
        "abc", {"currentMowProgress": "43.5", "action": False}, NOW + timedelta(seconds=1)
    )
    assert partial is not None
    assert partial.type_raw == 1
    assert partial.action_raw == 8
    assert partial.current_mow_progress == 43.5
    assert partial.partition_ids == (14, 17)
    assert await cache.update("abc", {"type": 4}, NOW) is None
    assert await cache.get("abc") == partial


class Result:
    rc = 0

    def wait_for_publish(self, timeout: float | None = None) -> None:
        pass

    def is_published(self) -> bool:
        return True


class Client:
    def __init__(self) -> None:
        self.published: list[tuple[str, str | bytes, int, bool]] = []

    def username_pw_set(self, *args: object) -> None:
        pass

    def tls_set(self) -> None:
        pass

    def will_set(self, *args: object, **kwargs: object) -> None:
        pass

    def connect(self, *args: object) -> int:
        return 0

    def loop_start(self) -> None:
        pass

    def loop_stop(self) -> None:
        pass

    def disconnect(self) -> int:
        return 0

    def publish(self, target: str, payload: str | bytes, qos: int, retain: bool) -> Result:
        self.published.append((target, payload, qos, retain))
        return Result()


@pytest.mark.asyncio
async def test_all_experimental_topics_are_retained_and_separate() -> None:
    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "local"})
    client = Client()
    publisher = LocalMQTTPublisher(settings, lambda _: client, run_sync)
    await publisher.connect()
    snapshot = ExperimentalLocationFields("abc", 1, 14, 42.0, 8, 6, 123.4, 56.7, (17, 14), NOW)
    await publisher.publish_experimental_location("mower", snapshot)
    published = {
        target: (payload, qos, retain) for target, payload, qos, retain in client.published
    }
    prefix = "navimow2mqtt/mower/experimental/location/"
    assert set(published) == {
        prefix + "type_raw",
        prefix + "current_mow_boundary",
        prefix + "current_mow_progress",
        prefix + "action_raw",
        prefix + "sub_action_raw",
        prefix + "mowing_week_area",
        prefix + "subtotal_area",
        prefix + "partition_ids",
        prefix + "status",
    }
    assert all(qos == 1 and retain for _, qos, retain in published.values())
    assert published[prefix + "partition_ids"][0] == "[17,14]"
    status = json.loads(published[prefix + "status"][0])
    assert status["schema_version"] == 1
    assert status["partition_ids"] == [17, 14]
    assert all(
        "/location/status" != target.removeprefix("navimow2mqtt/mower") for target in published
    )


class Publisher:
    def __init__(self) -> None:
        self.locations: list[tuple[str, object]] = []
        self.experimental: list[tuple[str, ExperimentalLocationFields]] = []
        self.transitions: list[tuple[str, object]] = []

    async def connect(self) -> None:
        pass

    async def disconnect(self) -> None:
        pass

    async def publish_bridge_status(self, status: str) -> None:
        pass

    async def publish_snapshot(self, key: str, snapshot: object) -> None:
        pass

    async def publish_location(
        self, key: str, snapshot: object, updated_fields: frozenset[str] | None = None
    ) -> None:
        self.locations.append((key, snapshot))

    async def publish_boundary_transition(self, key: str, transition: object) -> None:
        self.transitions.append((key, transition))

    async def publish_experimental_location(
        self, key: str, snapshot: ExperimentalLocationFields
    ) -> None:
        self.experimental.append((key, snapshot))


class Cloud:
    def __init__(self) -> None:
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()

    async def discover_devices(self) -> list[DeviceInfo]:
        return []

    async def connect(self) -> None:
        pass

    async def status_payload(self, device_id: str) -> dict[str, Any] | None:
        return None

    async def disconnect(self) -> None:
        pass


def service_settings(enabled: bool) -> Settings:
    return Settings.from_env(
        {
            "NAVIMOW_FAKE_MODE": "true",
            "MQTT_HOST": "local",
            "NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS": str(enabled).lower(),
        }
    )


@pytest.mark.asyncio
async def test_disabled_flag_publishes_no_experimental_topics() -> None:
    publisher = Publisher()
    service = BridgeService(service_settings(False), Cloud(), publisher)  # type: ignore[arg-type]
    service._devices = {"a": DeviceInfo("a", "One")}
    service._keys = {"a": "one"}
    await service.handle_event(CloudEvent("a", "location", {"type": 1}, NOW))
    assert publisher.locations
    assert publisher.experimental == []


@pytest.mark.asyncio
async def test_enabled_flag_keeps_two_devices_separate_and_logs_no_secret(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.DEBUG)
    publisher = Publisher()
    service = BridgeService(service_settings(True), Cloud(), publisher)  # type: ignore[arg-type]
    service._devices = {
        "secret-a": DeviceInfo("secret-a", "One"),
        "secret-b": DeviceInfo("secret-b", "Two"),
    }
    service._keys = {"secret-a": "one", "secret-b": "two"}
    await service.handle_event(CloudEvent("secret-a", "location", {"type": 1}, NOW))
    await service.handle_event(CloudEvent("secret-b", "location", {"type": 2}, NOW))
    assert [(key, item.type_raw) for key, item in publisher.experimental] == [
        ("one", 1),
        ("two", 2),
    ]
    assert "secret-a" not in caplog.text
    assert "secret-b" not in caplog.text


@pytest.mark.asyncio
async def test_service_publishes_exactly_one_event_per_real_boundary_change() -> None:
    publisher = Publisher()
    service = BridgeService(service_settings(False), Cloud(), publisher)  # type: ignore[arg-type]
    service._devices = {"a": DeviceInfo("a", "One")}
    service._keys = {"a": "one"}
    await service.handle_event(CloudEvent("a", "location", {"currentMowBoundary": 14}, NOW))
    await service.handle_event(
        CloudEvent("a", "location", {"currentMowBoundary": 14}, NOW + timedelta(seconds=1))
    )
    await service.handle_event(
        CloudEvent("a", "location", {"currentMowBoundary": 17}, NOW + timedelta(seconds=2))
    )
    await service.handle_event(
        CloudEvent("a", "location", {"currentMowBoundary": 28}, NOW + timedelta(seconds=1))
    )
    await service.handle_event(
        CloudEvent("a", "location", {"currentMowBoundary": 14}, NOW + timedelta(seconds=3))
    )
    assert [
        (item.previous, item.current)  # type: ignore[attr-defined]
        for _, item in publisher.transitions
    ] == [(14, 17), (17, 14)]


def test_promoted_fields_are_stable_but_sub_action_remains_experimental() -> None:
    from navimow2mqtt.model.normalize import normalize_location

    stable = normalize_location(
        "abc",
        {
            "postureX": 1,
            "type": 4,
            "action": 8,
            "currentMowProgress": 42,
            "mowingWeekArea": "123.4",
            "subtotalArea": "56.7",
            "partitionIds": [17, 18],
        },
        received_at=NOW,
    ).to_payload()
    assert stable["x"] == 1.0
    assert stable["type_raw"] == 4
    assert stable["action_raw"] == 8
    assert stable["current_mow_progress"] == 42
    assert stable["partition_ids"] == [17, 18]
    assert stable["mowing_week_area"] == 123.4
    assert stable["subtotal_area"] == 56.7
    assert "sub_action_raw" not in stable
