"""Strict parsing for the explicitly supported cloud MQTT topics."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

CHANNELS = frozenset({"state", "event", "attributes", "location"})


class CloudPayloadError(ValueError):
    """Cloud message is malformed or exceeds the configured boundary."""


@dataclass(frozen=True)
class CloudMessage:
    device_id: str
    channel: str
    payload: dict[str, Any] | list[Any]
    samples: tuple[dict[str, Any], ...]


def parse_cloud_topic(topic: str) -> tuple[str, str] | None:
    parts = topic.split("/")
    if parts and parts[0] == "":
        parts = parts[1:]
    if len(parts) != 5:
        return None
    if parts[:2] != ["downlink", "vehicle"] or parts[3] != "realtimeDate":
        return None
    if not parts[2] or "+" in parts[2] or "#" in parts[2] or parts[4] not in CHANNELS:
        return None
    return parts[2], parts[4]


def parse_cloud_message(topic: str, payload: bytes, max_bytes: int) -> CloudMessage:
    if len(payload) > max_bytes:
        raise CloudPayloadError("Cloud-Payload überschreitet das Größenlimit")
    parsed_topic = parse_cloud_topic(topic)
    if parsed_topic is None:
        raise CloudPayloadError("Unerwartetes Cloud-Topic")
    try:
        decoded = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CloudPayloadError("Cloud-Payload ist kein gültiges JSON") from exc
    device_id, channel = parsed_topic
    if isinstance(decoded, dict):
        return CloudMessage(device_id, channel, decoded, (decoded,))
    if channel == "location" and isinstance(decoded, list):
        return CloudMessage(
            device_id,
            channel,
            decoded,
            tuple(item for item in decoded if isinstance(item, dict)),
        )
    raise CloudPayloadError("Cloud-Payload muss ein JSON-Objekt sein")
