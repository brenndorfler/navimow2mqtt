"""Stable local device snapshot."""

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any


class Availability(StrEnum):
    ONLINE = "online"
    OFFLINE = "offline"
    UNKNOWN = "unknown"


class State(StrEnum):
    UNKNOWN = "unknown"
    IDLE = "idle"
    DOCKED = "docked"
    CHARGING = "charging"
    MOWING = "mowing"
    PAUSED = "paused"
    RETURNING = "returning"
    ERROR = "error"


class Source(StrEnum):
    CLOUD_MQTT = "cloud_mqtt"
    CLOUD_HTTP = "cloud_http"
    FAKE = "fake"


@dataclass(frozen=True)
class DeviceInfo:
    device_id: str
    name: str


@dataclass(frozen=True)
class Snapshot:
    device_id: str
    name: str
    availability: Availability
    state: State
    battery: int | None
    updated_at: datetime
    source: Source
    raw_state: str | None = None
    stale: bool = False

    def mark_stale(self) -> Snapshot:
        """Return an unknown-availability stale snapshot."""
        return replace(self, availability=Availability.UNKNOWN, stale=True)

    def to_payload(self) -> dict[str, Any]:
        """Return the versioned public JSON document."""
        payload = asdict(self)
        payload["schema_version"] = 1
        payload["availability"] = self.availability.value
        payload["state"] = self.state.value
        payload["source"] = self.source.value
        payload["updated_at"] = self.updated_at.astimezone(UTC).isoformat().replace("+00:00", "Z")
        return {"schema_version": payload.pop("schema_version"), **payload}


@dataclass(frozen=True)
class NormalizedLocation:
    """Read-only local representation of one observed location sample."""

    device_id: str
    x: float | None
    y: float | None
    theta: float | None
    mowing_percentage: float | None
    vehicle_state_raw: str | int | float | bool | None
    upstream_time: datetime | None
    updated_at: datetime
    current_mow_boundary: int | None = None
    current_mow_progress: float | None = None
    partition_ids: tuple[int, ...] | None = None
    action_raw: int | None = None
    type_raw: int | None = None
    mowing_week_area: float | None = None
    subtotal_area: float | None = None
    source: Source = Source.CLOUD_MQTT

    def to_payload(self) -> dict[str, Any]:
        """Return the versioned public Location JSON document."""
        return {
            "schema_version": 1,
            "device_id": self.device_id,
            "x": self.x,
            "y": self.y,
            "theta": self.theta,
            "mowing_percentage": self.mowing_percentage,
            "vehicle_state_raw": self.vehicle_state_raw,
            "upstream_time": _utc_text(self.upstream_time),
            "current_mow_boundary": self.current_mow_boundary,
            "current_mow_progress": self.current_mow_progress,
            "partition_ids": list(self.partition_ids) if self.partition_ids is not None else None,
            "action_raw": self.action_raw,
            "type_raw": self.type_raw,
            "mowing_week_area": self.mowing_week_area,
            "subtotal_area": self.subtotal_area,
            "updated_at": _utc_text(self.updated_at),
            "source": self.source.value,
        }


@dataclass(frozen=True)
class ExperimentalLocationFields:
    """Observed Location fields outside the stable public contract."""

    device_id: str
    type_raw: int | None
    current_mow_boundary: int | None
    current_mow_progress: float | None
    action_raw: int | None
    sub_action_raw: int | None
    mowing_week_area: float | None
    subtotal_area: float | None
    partition_ids: tuple[int, ...] | None
    updated_at: datetime
    source: Source = Source.CLOUD_MQTT

    def to_payload(self) -> dict[str, Any]:
        """Return the separate versioned experimental JSON document."""
        return {
            "schema_version": 1,
            "device_id": self.device_id,
            "type_raw": self.type_raw,
            "current_mow_boundary": self.current_mow_boundary,
            "current_mow_progress": self.current_mow_progress,
            "action_raw": self.action_raw,
            "sub_action_raw": self.sub_action_raw,
            "mowing_week_area": self.mowing_week_area,
            "subtotal_area": self.subtotal_area,
            "partition_ids": list(self.partition_ids) if self.partition_ids is not None else None,
            "updated_at": _utc_text(self.updated_at),
            "source": self.source.value,
        }


@dataclass(frozen=True)
class BoundaryTransition:
    """Local observation of a change between two uninterpreted Boundary IDs."""

    previous: int
    current: int
    updated_at: datetime
    source: Source = Source.CLOUD_MQTT

    def to_payload(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "from": self.previous,
            "to": self.current,
            "updated_at": _utc_text(self.updated_at),
            "source": self.source.value,
        }


def _utc_text(value: datetime | None) -> str | None:
    if value is None:
        return None
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")
