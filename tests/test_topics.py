from __future__ import annotations

import json

import pytest

from navimow2mqtt.cloud.topics import (
    CloudPayloadError,
    parse_cloud_message,
    parse_cloud_topic,
)
from navimow2mqtt.mqtt.topics import device_topic_key, normalize_topic_segment, topic


@pytest.mark.parametrize("channel", ["state", "event", "attributes", "location"])
def test_exact_cloud_topics(channel: str) -> None:
    value = f"/downlink/vehicle/abc123/realtimeDate/{channel}"
    assert parse_cloud_topic(value) == ("abc123", channel)


@pytest.mark.parametrize(
    "value",
    [
        "/downlink/vehicle/+/realtimeDate/state",
        "/downlink/vehicle/abc/#",
        "device/abc/status",
        "/downlink/vehicle/abc/realtimeData/state",
    ],
)
def test_cloud_topic_rejects_wildcards_and_other_shapes(value: str) -> None:
    assert parse_cloud_topic(value) is None


def test_local_topic_normalization_removes_wildcards_and_slashes() -> None:
    assert normalize_topic_segment("mower/+/garden#") == "mower-garden"
    result = topic("navimow2mqtt", "mower/+/garden#", "state")
    assert "+" not in result and "#" not in result
    assert result == "navimow2mqtt/mower-garden/state"


def test_alias_is_suffixed_for_multiple_devices() -> None:
    assert device_topic_key("abc", "garden", multiple=False) == "garden"
    first = device_topic_key("abc", "garden", multiple=True)
    second = device_topic_key("def", "garden", multiple=True)
    assert first.startswith("garden-")
    assert first != second


def test_colliding_and_long_device_values_keep_unique_suffix() -> None:
    first = device_topic_key("mower/one", "a" * 200, multiple=True)
    second = device_topic_key("mower+one", "a" * 200, multiple=True)
    assert first != second
    assert len(first) <= 128
    assert len(second) <= 128
    assert topic("navimow2mqtt", first, "state").split("/")[1] == first


def test_invalid_and_oversized_json() -> None:
    topic_value = "/downlink/vehicle/abc/realtimeDate/state"
    with pytest.raises(CloudPayloadError, match="JSON"):
        parse_cloud_message(topic_value, b"not-json", 100)
    with pytest.raises(CloudPayloadError, match="Größenlimit"):
        parse_cloud_message(topic_value, json.dumps({"state": "docked"}).encode(), 2)


def test_location_accepts_object_and_ordered_object_array() -> None:
    topic_value = "/downlink/vehicle/abc/realtimeDate/location"
    single = parse_cloud_message(topic_value, b'{"postureX":1}', 100)
    assert single.samples == ({"postureX": 1},)
    array = parse_cloud_message(
        topic_value,
        b'[{"postureX":1},false,{"postureX":2},null]',
        100,
    )
    assert array.payload == [{"postureX": 1}, False, {"postureX": 2}, None]
    assert array.samples == ({"postureX": 1}, {"postureX": 2})


@pytest.mark.parametrize("payload", [b"[]", b"[false,1,null]"])
def test_location_empty_or_non_object_array_has_no_samples(payload: bytes) -> None:
    message = parse_cloud_message("/downlink/vehicle/abc/realtimeDate/location", payload, 100)
    assert message.samples == ()


@pytest.mark.parametrize("channel", ["state", "event", "attributes"])
def test_existing_channels_still_reject_arrays(channel: str) -> None:
    with pytest.raises(CloudPayloadError, match="JSON-Objekt"):
        parse_cloud_message(f"/downlink/vehicle/abc/realtimeDate/{channel}", b"[{}]", 100)
