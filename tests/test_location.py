from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from navimow2mqtt.config import Settings
from navimow2mqtt.model.cache import LocationCache
from navimow2mqtt.model.normalize import normalize_location
from navimow2mqtt.model.snapshot import BoundaryTransition, DeviceInfo, NormalizedLocation, Source
from navimow2mqtt.mqtt.publisher import LocalMQTTPublisher
from navimow2mqtt.recording.raw import RawMQTTRecorder

NOW = datetime(2026, 8, 7, 12, tzinfo=UTC)


def test_location_numeric_validation_and_raw_state() -> None:
    location = normalize_location(
        "abc",
        {
            "postureX": 12,
            "postureY": 5.5,
            "postureTheta": 1.234,
            "mowingPercentage": 42,
            "vehicleState": 3,
            "time": "2026-08-07T11:59:00Z",
        },
        received_at=NOW,
    )
    assert (location.x, location.y, location.theta) == (12.0, 5.5, 1.234)
    assert location.mowing_percentage == 42.0
    assert location.vehicle_state_raw == 3
    assert location.upstream_time == datetime(2026, 8, 7, 11, 59, tzinfo=UTC)
    assert location.updated_at == NOW
    assert location.source is Source.CLOUD_MQTT


def test_real_i210_lidar_location_payload() -> None:
    location = normalize_location(
        "i210",
        {
            "postureTheta": "-1.678",
            "postureX": "0.504",
            "postureY": "-1.151",
            "time": 1786108300460,
            "type": 1,
            "vehicleState": 4,
        },
        received_at=NOW,
    )
    assert location.x == 0.504
    assert location.y == -1.151
    assert location.theta == -1.678
    assert location.vehicle_state_raw == 4
    assert location.upstream_time == datetime(2026, 8, 7, 13, 11, 40, 460000, tzinfo=UTC)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("12", 12.0), ("12.5", 12.5), ("-12", -12.0), ("-12.5", -12.5), (7, 7.0), (-2.5, -2.5)],
)
def test_location_coordinates_accept_observed_numeric_forms(value: object, expected: float) -> None:
    result = normalize_location("abc", {"postureX": value}, received_at=NOW)
    assert result.x == expected


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        float("nan"),
        float("inf"),
        float("-inf"),
        10**1000,
        "",
        "   ",
        "NaN",
        "Infinity",
        "-Infinity",
        "not-a-number",
        None,
    ],
)
def test_location_coordinates_reject_invalid_numbers(value: object) -> None:
    result = normalize_location("abc", {"postureX": value}, received_at=NOW)
    assert result.x is None


@pytest.mark.parametrize("value", [0, 25.5, 100, "42", "12.5"])
def test_mowing_percentage_accepts_range(value: int | float | str) -> None:
    result = normalize_location("abc", {"mowingPercentage": value}, received_at=NOW)
    assert result.mowing_percentage == float(value)


@pytest.mark.parametrize("value", [True, -1, 101, float("nan"), "invalid"])
def test_mowing_percentage_rejects_invalid_values(value: object) -> None:
    result = normalize_location("abc", {"mowingPercentage": value}, received_at=NOW)
    assert result.mowing_percentage is None


def test_unparseable_or_naive_upstream_time_is_not_used() -> None:
    for value in (
        123456,
        True,
        float("nan"),
        float("inf"),
        -1,
        9_999_999_999_999,
        10**1000,
        "not-a-date",
        "2026-08-07T12:00:00",
    ):
        result = normalize_location("abc", {"time": value}, received_at=NOW)
        assert result.upstream_time is None
        assert result.updated_at == NOW


def test_upstream_time_keeps_iso_and_accepts_unix_milliseconds() -> None:
    iso = normalize_location("abc", {"time": "2026-08-07T11:59:00Z"}, received_at=NOW)
    milliseconds = normalize_location("abc", {"time": 1_786_108_300_460.0}, received_at=NOW)
    assert iso.upstream_time == datetime(2026, 8, 7, 11, 59, tzinfo=UTC)
    assert milliseconds.upstream_time == datetime(2026, 8, 7, 13, 11, 40, 460000, tzinfo=UTC)


async def test_partial_invalid_and_old_payloads_preserve_newer_values() -> None:
    cache = LocationCache()
    first = await cache.update(
        "abc",
        {"postureX": 1, "postureY": 2, "mowingPercentage": 50},
        NOW,
    )
    assert first is not None
    merged = await cache.update(
        "abc",
        {"postureX": 3, "postureY": True, "vehicleState": "raw-7"},
        NOW + timedelta(seconds=1),
    )
    assert merged is not None
    assert (merged.x, merged.y, merged.mowing_percentage) == (3.0, 2.0, 50.0)
    assert merged.vehicle_state_raw == "raw-7"
    assert await cache.update("abc", {"postureX": 99}, NOW) is None
    assert (await cache.get("abc")) == merged


async def test_location_cache_keeps_two_devices_separate() -> None:
    cache = LocationCache()
    await cache.update("first", {"postureX": 1}, NOW)
    await cache.update("second", {"postureX": 2}, NOW)
    assert (await cache.get("first")).x == 1.0  # type: ignore[union-attr]
    assert (await cache.get("second")).x == 2.0  # type: ignore[union-attr]


async def test_location_cache_ends_with_last_valid_array_sample() -> None:
    cache = LocationCache()
    samples = [{"postureX": 1}, {"postureX": 2}, {"postureX": 3}]
    for index, sample in enumerate(samples):
        await cache.update("abc", sample, NOW + timedelta(microseconds=index))
    current = await cache.get("abc")
    assert current is not None
    assert current.x == 3.0


async def test_stable_fields_merge_validate_and_preserve_partition_order() -> None:
    cache = LocationCache()
    first = await cache.update(
        "abc",
        {
            "currentMowBoundary": "14",
            "currentMowProgress": 0,
            "partitionIds": [17, "14", "3.0"],
            "action": -1,
            "type": 4,
            "mowingWeekArea": "123.45",
            "subtotalArea": 456.78,
        },
        NOW,
    )
    assert first is not None
    assert first.current_mow_boundary == 14
    assert first.current_mow_progress == 0
    assert first.partition_ids == (17, 14, 3)
    assert first.action_raw == -1
    assert first.type_raw == 4
    assert first.mowing_week_area == 123.45
    assert first.subtotal_area == 456.78
    merged = await cache.update(
        "abc",
        {
            "currentMowBoundary": True,
            "currentMowProgress": 10_001,
            "partitionIds": "invalid",
            "action": "unknown",
            "type": 1.5,
            "mowingWeekArea": True,
            "subtotalArea": "Infinity",
        },
        NOW + timedelta(seconds=1),
    )
    assert merged is not None
    assert merged.current_mow_boundary == 14
    assert merged.current_mow_progress == 0
    assert merged.partition_ids == (17, 14, 3)
    assert merged.action_raw == -1
    assert merged.type_raw == 4
    assert merged.mowing_week_area == 123.45
    assert merged.subtotal_area == 456.78


@pytest.mark.parametrize(
    ("field", "value", "attribute", "expected"),
    [
        ("mowingWeekArea", 12.5, "mowing_week_area", 12.5),
        ("mowingWeekArea", "123.45", "mowing_week_area", 123.45),
        ("subtotalArea", 56.7, "subtotal_area", 56.7),
        ("subtotalArea", "456.78", "subtotal_area", 456.78),
    ],
)
def test_stable_area_values_accept_finite_numbers_and_numeric_strings(
    field: str, value: object, attribute: str, expected: float
) -> None:
    snapshot = normalize_location("abc", {field: value}, received_at=NOW)
    assert getattr(snapshot, attribute) == expected


@pytest.mark.parametrize("value", [True, float("nan"), float("inf"), "-Infinity"])
@pytest.mark.parametrize("field", ["mowingWeekArea", "subtotalArea"])
def test_stable_area_values_reject_boolean_and_non_finite(field: str, value: object) -> None:
    snapshot = normalize_location("abc", {field: value}, received_at=NOW)
    assert snapshot.mowing_week_area is None
    assert snapshot.subtotal_area is None


async def test_area_updates_do_not_create_boundary_transition() -> None:
    cache = LocationCache()
    first = await cache.update_with_transition(
        "abc", {"currentMowBoundary": 14, "mowingWeekArea": 1}, NOW
    )
    update = await cache.update_with_transition(
        "abc", {"mowingWeekArea": 2, "subtotalArea": 3}, NOW + timedelta(seconds=1)
    )
    assert first is not None and first.boundary_transition is None
    assert update is not None and update.boundary_transition is None


@pytest.mark.parametrize("value", [0, 42, 10_000, "5321", 12.5])
def test_current_mow_progress_preserves_valid_raw_range(value: object) -> None:
    result = normalize_location("abc", {"currentMowProgress": value}, received_at=NOW)
    assert result.current_mow_progress == float(value)  # type: ignore[arg-type]


async def test_boundary_transition_detection_first_repeat_change_reverse_and_old() -> None:
    cache = LocationCache()
    first = await cache.update_with_transition("abc", {"currentMowBoundary": 14}, NOW)
    assert first is not None and first.boundary_transition is None
    repeat = await cache.update_with_transition(
        "abc", {"currentMowBoundary": 14}, NOW + timedelta(seconds=1)
    )
    assert repeat is not None and repeat.boundary_transition is None
    forward = await cache.update_with_transition(
        "abc", {"currentMowBoundary": 17}, NOW + timedelta(seconds=2)
    )
    assert forward is not None
    assert forward.boundary_transition == BoundaryTransition(14, 17, NOW + timedelta(seconds=2))
    reverse = await cache.update_with_transition(
        "abc", {"currentMowBoundary": 14}, NOW + timedelta(seconds=3)
    )
    assert reverse is not None
    assert reverse.boundary_transition == BoundaryTransition(17, 14, NOW + timedelta(seconds=3))
    assert (
        await cache.update_with_transition(
            "abc", {"currentMowBoundary": 28}, NOW + timedelta(seconds=1)
        )
        is None
    )


class Result:
    rc = 0

    def wait_for_publish(self, timeout: float | None = None) -> None:
        return None

    def is_published(self) -> bool:
        return True


class Client:
    def __init__(self) -> None:
        self.published: list[tuple[str, str | bytes, int, bool]] = []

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

    def username_pw_set(self, *args: object) -> None:
        pass

    def tls_set(self) -> None:
        pass

    def publish(self, topic: str, payload: str | bytes, qos: int, retain: bool) -> Result:
        self.published.append((topic, payload, qos, retain))
        return Result()


async def test_retained_location_topics_status_schema_and_missing_policy() -> None:
    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    client = Client()
    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "local"})
    publisher = LocalMQTTPublisher(settings, lambda _: client, run_sync)
    await publisher.connect()
    location = NormalizedLocation("abc", 1.0, None, 2.0, None, 3, None, NOW)
    await publisher.publish_location("mower", location)
    topics = {item[0]: item for item in client.published}
    assert set(topics) == {
        "navimow2mqtt/mower/location/x",
        "navimow2mqtt/mower/location/theta",
        "navimow2mqtt/mower/location/vehicle_state_raw",
        "navimow2mqtt/mower/location/status",
    }
    assert all(item[2:] == (1, True) for item in topics.values())
    status = json.loads(topics["navimow2mqtt/mower/location/status"][1])
    assert status["schema_version"] == 1
    assert status["y"] is None and status["mowing_percentage"] is None


async def test_stable_location_topics_retained_and_transition_not_retained() -> None:
    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    client = Client()
    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "local"})
    publisher = LocalMQTTPublisher(settings, lambda _: client, run_sync)
    await publisher.connect()
    location = NormalizedLocation(
        "abc",
        None,
        None,
        None,
        None,
        None,
        None,
        NOW,
        current_mow_boundary=14,
        current_mow_progress=5321,
        partition_ids=(17, 14),
        action_raw=-1,
        type_raw=1,
        mowing_week_area=123.45,
        subtotal_area=456.78,
    )
    await publisher.publish_location("mower", location)
    await publisher.publish_boundary_transition("mower", BoundaryTransition(14, 17, NOW))
    topics = {item[0]: item for item in client.published}
    prefix = "navimow2mqtt/mower/location/"
    for suffix in (
        "current_mow_boundary",
        "current_mow_progress",
        "partition_ids",
        "action_raw",
        "type_raw",
        "mowing_week_area",
        "subtotal_area",
        "status",
    ):
        assert topics[prefix + suffix][3] is True
    assert topics[prefix + "partition_ids"][1] == "[17,14]"
    status = json.loads(topics[prefix + "status"][1])
    assert status["schema_version"] == 1
    assert status["current_mow_boundary"] == 14
    assert status["current_mow_progress"] == 5321
    assert status["partition_ids"] == [17, 14]
    assert status["action_raw"] == -1
    assert status["type_raw"] == 1
    assert status["mowing_week_area"] == 123.45
    assert status["subtotal_area"] == 456.78
    transition = topics[prefix + "boundary_transition"]
    assert transition[3] is False
    assert json.loads(transition[1]) == {
        "schema_version": 1,
        "from": 14,
        "to": 17,
        "updated_at": "2026-08-07T12:00:00Z",
        "source": "cloud_mqtt",
    }


async def test_invalid_area_update_preserves_cache_and_retained_scalar() -> None:
    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    cache = LocationCache()
    first = await cache.update_with_transition(
        "abc", {"mowingWeekArea": "123.45", "subtotalArea": 456.78}, NOW
    )
    invalid = await cache.update_with_transition(
        "abc",
        {"mowingWeekArea": True, "subtotalArea": float("inf")},
        NOW + timedelta(seconds=1),
    )
    assert first is not None and invalid is not None
    assert invalid.snapshot.mowing_week_area == 123.45
    assert invalid.snapshot.subtotal_area == 456.78
    assert not {"mowing_week_area", "subtotal_area"} & invalid.updated_fields

    client = Client()
    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "local"})
    publisher = LocalMQTTPublisher(settings, lambda _: client, run_sync)
    await publisher.connect()
    await publisher.publish_location("mower", first.snapshot, first.updated_fields)
    await publisher.publish_location("mower", invalid.snapshot, invalid.updated_fields)
    area_messages = [
        item
        for item in client.published
        if item[0].endswith(("/mowing_week_area", "/subtotal_area"))
    ]
    assert [(item[0].rsplit("/", 1)[-1], item[1], item[3]) for item in area_messages] == [
        ("mowing_week_area", "123.45", True),
        ("subtotal_area", "456.78", True),
    ]


async def test_recorder_writes_location_before_normalization(tmp_path: Path) -> None:
    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    recorder = RawMQTTRecorder(tmp_path, run_sync=run_sync)
    target = await recorder.record(
        DeviceInfo("abc", "i210"),
        "/downlink/vehicle/abc/realtimeDate/location",
        {"postureX": "observed-raw", "access_token": "never-store"},
        timestamp=NOW,
    )
    assert target.name.endswith("_i210_location.json")
    document = json.loads(target.read_text(encoding="utf-8"))
    assert document["payload"]["postureX"] == "observed-raw"
    assert "never-store" not in target.read_text(encoding="utf-8")


async def test_recorder_preserves_location_array_structure(tmp_path: Path) -> None:
    async def run_sync(function: Any, *args: Any) -> Any:
        return function(*args)

    recorder = RawMQTTRecorder(tmp_path, run_sync=run_sync)
    raw = [{"postureX": 1}, False, {"postureX": 2, "password": "secret"}]
    target = await recorder.record(
        DeviceInfo("abc", "i210"),
        "/downlink/vehicle/abc/realtimeDate/location",
        raw,
        timestamp=NOW,
    )
    payload = json.loads(target.read_text(encoding="utf-8"))["payload"]
    assert isinstance(payload, list)
    assert payload[:2] == [{"postureX": 1}, False]
    assert payload[2] == {"postureX": 2, "password": "<redacted>"}


def test_production_source_contains_no_control_or_command_subscription() -> None:
    source_root = Path(__file__).parents[1] / "src" / "navimow2mqtt"
    source = "\n".join(path.read_text(encoding="utf-8") for path in source_root.rglob("*.py"))
    for forbidden in (
        "start_mowing(",
        "set_blade_height(",
        "return_to_base(",
        "/command/#",
        "/commands/#",
    ):
        assert forbidden not in source
