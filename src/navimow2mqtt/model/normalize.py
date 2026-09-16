"""Normalize only state aliases and battery shapes evidenced upstream."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

from .snapshot import (
    Availability,
    DeviceInfo,
    ExperimentalLocationFields,
    NormalizedLocation,
    Snapshot,
    Source,
    State,
)

STATE_ALIASES: dict[str, State] = {
    "isDocked": State.DOCKED,
    "isIdel": State.IDLE,
    "isIdle": State.IDLE,
    "isMapping": State.MOWING,
    "isRunning": State.MOWING,
    "isPaused": State.PAUSED,
    "isDocking": State.RETURNING,
    "Error": State.ERROR,
    "error": State.ERROR,
    "isLifted": State.ERROR,
    "inSoftwareUpdate": State.PAUSED,
    "Self-Checking": State.IDLE,
    "Self-checking": State.IDLE,
    "Offline": State.UNKNOWN,
    "offline": State.UNKNOWN,
}
_CANONICAL = {state.value: state for state in State}
_MIN_LOCATION_UNIX_MILLISECONDS = 946_684_800_000  # 2000-01-01 UTC
_MAX_LOCATION_UNIX_MILLISECONDS = 4_102_444_800_000  # 2100-01-01 UTC
_ACTIVE_STATES = frozenset({State.MOWING, State.RETURNING})


@dataclass(frozen=True)
class _ObservedLocationFields:
    type_raw: int | None
    current_mow_boundary: int | None
    current_mow_progress: float | None
    action_raw: int | None
    partition_ids: tuple[int, ...] | None
    mowing_week_area: float | None
    subtotal_area: float | None
    updated: frozenset[str]


def normalize_state(value: object) -> tuple[State, str | None]:
    """Return a canonical state and preserve unknown/raw values safely."""
    if not isinstance(value, str):
        return State.UNKNOWN, None
    if value in STATE_ALIASES:
        return STATE_ALIASES[value], value
    if value in _CANONICAL:
        return _CANONICAL[value], None
    return State.UNKNOWN, value[:256]


def is_active_state(state: State) -> bool:
    """Return whether the normalized state represents mower movement or work."""
    return state in _ACTIVE_STATES


def is_active_location_vehicle_state(value: object) -> bool:
    """Return whether an evidenced location vehicleState denotes active mowing."""
    if isinstance(value, bool):
        return False
    return value == 4 or value == "4"


def normalize_battery(payload: Mapping[str, Any]) -> int | None:
    """Extract the two upstream-backed battery formats without inventing zero."""
    direct = _valid_percentage(payload.get("battery"))
    if direct is not None:
        return direct
    capacity = payload.get("capacityRemaining")
    if not isinstance(capacity, list):
        return None
    for item in capacity:
        if isinstance(item, Mapping) and str(item.get("unit", "")).upper() == "PERCENTAGE":
            return _valid_percentage(item.get("rawValue"))
    if capacity and isinstance(capacity[0], Mapping):
        return _valid_percentage(capacity[0].get("rawValue"))
    return None


def _valid_percentage(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        result = value
    elif isinstance(value, str):
        try:
            result = int(value)
        except ValueError:
            return None
    else:
        return None
    return result if 0 <= result <= 100 else None


def normalize_payload(
    device: DeviceInfo,
    payload: Mapping[str, Any],
    source: Source,
    *,
    received_at: datetime | None = None,
) -> Snapshot:
    """Normalize a source payload into the stable local snapshot."""
    raw = payload.get("state") or payload.get("status") or payload.get("vehicleState")
    state, raw_state = normalize_state(raw)
    explicit_offline = raw in {"Offline", "offline"}
    return Snapshot(
        device_id=device.device_id,
        name=device.name,
        availability=Availability.OFFLINE if explicit_offline else Availability.ONLINE,
        state=state,
        battery=normalize_battery(payload),
        updated_at=received_at or datetime.now(UTC),
        source=source,
        raw_state=raw_state,
        stale=False,
    )


def normalize_location(
    device_id: str,
    payload: Mapping[str, Any],
    *,
    received_at: datetime,
    previous: NormalizedLocation | None = None,
) -> NormalizedLocation:
    """Normalize observed Location fields while preserving valid cached values."""
    observed = _observed_location_fields(payload, previous)
    return NormalizedLocation(
        device_id=device_id,
        x=_location_number(payload, "postureX", previous.x if previous else None),
        y=_location_number(payload, "postureY", previous.y if previous else None),
        theta=_location_number(payload, "postureTheta", previous.theta if previous else None),
        mowing_percentage=_percentage_number(
            payload,
            "mowingPercentage",
            previous.mowing_percentage if previous else None,
        ),
        vehicle_state_raw=_raw_vehicle_state(
            payload, previous.vehicle_state_raw if previous else None
        ),
        upstream_time=_upstream_time(payload, previous.upstream_time if previous else None),
        updated_at=received_at.astimezone(UTC),
        current_mow_boundary=observed.current_mow_boundary,
        current_mow_progress=observed.current_mow_progress,
        partition_ids=observed.partition_ids,
        action_raw=observed.action_raw,
        type_raw=observed.type_raw,
        mowing_week_area=observed.mowing_week_area,
        subtotal_area=observed.subtotal_area,
    )


def normalize_experimental_location(
    device_id: str,
    payload: Mapping[str, Any],
    *,
    received_at: datetime,
    previous: ExperimentalLocationFields | None = None,
) -> ExperimentalLocationFields | None:
    """Normalize only explicitly observed experimental Location fields."""
    observed = _observed_location_fields(payload, previous)
    valid_update = bool(observed.updated)
    values: dict[str, object] = {
        "type_raw": observed.type_raw,
        "current_mow_boundary": observed.current_mow_boundary,
        "current_mow_progress": observed.current_mow_progress,
        "action_raw": observed.action_raw,
        "partition_ids": observed.partition_ids,
        "mowing_week_area": observed.mowing_week_area,
        "subtotal_area": observed.subtotal_area,
    }
    prior_sub_action = previous.sub_action_raw if previous else None
    sub_action = _finite_integer(payload["subAction"]) if "subAction" in payload else None
    values["sub_action_raw"] = sub_action if sub_action is not None else prior_sub_action
    valid_update |= "subAction" in payload and sub_action is not None
    if not valid_update:
        return None
    return ExperimentalLocationFields(
        device_id=device_id,
        updated_at=received_at.astimezone(UTC),
        **values,  # type: ignore[arg-type]
    )


def _observed_location_fields(
    payload: Mapping[str, Any],
    previous: NormalizedLocation | ExperimentalLocationFields | None,
) -> _ObservedLocationFields:
    """Normalize fields shared by stable and experimental Location contracts."""
    integer_fields = {
        "type": "type_raw",
        "currentMowBoundary": "current_mow_boundary",
        "action": "action_raw",
    }
    values: dict[str, int | None] = {}
    updated: set[str] = set()
    for upstream, local in integer_fields.items():
        prior = getattr(previous, local) if previous else None
        parsed = _finite_integer(payload[upstream]) if upstream in payload else None
        values[local] = parsed if parsed is not None else prior
        if upstream in payload and parsed is not None:
            updated.add(local)
    prior_progress = previous.current_mow_progress if previous else None
    progress = (
        _bounded_number(payload["currentMowProgress"], minimum=0, maximum=10_000)
        if "currentMowProgress" in payload
        else None
    )
    if "currentMowProgress" in payload and progress is not None:
        updated.add("current_mow_progress")
    prior_partitions = previous.partition_ids if previous else None
    partitions = _partition_ids(payload.get("partitionIds")) if "partitionIds" in payload else None
    if "partitionIds" in payload and partitions is not None:
        updated.add("partition_ids")
    number_values: dict[str, float | None] = {}
    for upstream, local in (
        ("mowingWeekArea", "mowing_week_area"),
        ("subtotalArea", "subtotal_area"),
    ):
        prior = getattr(previous, local) if previous else None
        parsed_number = _finite_number(payload[upstream]) if upstream in payload else None
        number_values[local] = parsed_number if parsed_number is not None else prior
        if upstream in payload and parsed_number is not None:
            updated.add(local)
    return _ObservedLocationFields(
        type_raw=values["type_raw"],
        current_mow_boundary=values["current_mow_boundary"],
        current_mow_progress=progress if progress is not None else prior_progress,
        action_raw=values["action_raw"],
        partition_ids=partitions if partitions is not None else prior_partitions,
        mowing_week_area=number_values["mowing_week_area"],
        subtotal_area=number_values["subtotal_area"],
        updated=frozenset(updated),
    )


def _finite_number(value: object) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        candidate = value.strip()
        if not candidate:
            return None
        try:
            result = float(candidate)
        except ValueError:
            return None
    elif isinstance(value, (int, float)):
        try:
            result = float(value)
        except OverflowError:
            return None
    else:
        return None
    return result if math.isfinite(result) else None


def _finite_integer(value: object) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        return None
    result = _finite_number(value)
    if result is None or not result.is_integer():
        return None
    return int(result)


def _bounded_number(value: object, *, minimum: float, maximum: float) -> float | None:
    result = _finite_number(value)
    return result if result is not None and minimum <= result <= maximum else None


def _partition_ids(value: object) -> tuple[int, ...] | None:
    if not isinstance(value, list):
        return None
    result = tuple(parsed for item in value if (parsed := _finite_integer(item)) is not None)
    return result or None


def _location_number(
    payload: Mapping[str, Any], field: str, previous: float | None
) -> float | None:
    if field not in payload:
        return previous
    result = _finite_number(payload[field])
    return result if result is not None else previous


def _percentage_number(
    payload: Mapping[str, Any], field: str, previous: float | None
) -> float | None:
    if field not in payload:
        return previous
    result = _finite_number(payload[field])
    return result if result is not None and 0 <= result <= 100 else previous


def _raw_vehicle_state(
    payload: Mapping[str, Any], previous: str | int | float | bool | None
) -> str | int | float | bool | None:
    if "vehicleState" not in payload:
        return previous
    value = payload["vehicleState"]
    if isinstance(value, str):
        return value[:256]
    if isinstance(value, bool) or isinstance(value, int):
        return value
    if isinstance(value, float) and math.isfinite(value):
        return value
    return previous


def _upstream_time(payload: Mapping[str, Any], previous: datetime | None) -> datetime | None:
    if "time" not in payload:
        return previous
    value = payload["time"]
    if isinstance(value, bool):
        return previous
    if isinstance(value, (int, float)):
        parsed_milliseconds = _unix_milliseconds(value)
        return parsed_milliseconds if parsed_milliseconds is not None else previous
    if not isinstance(value, str):
        return previous
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return previous
    if parsed.tzinfo is None:
        return previous
    return parsed.astimezone(UTC)


def _unix_milliseconds(value: int | float) -> datetime | None:
    """Parse a plausible observed Location Unix timestamp in milliseconds."""
    try:
        milliseconds = float(value)
    except OverflowError:
        return None
    if not math.isfinite(milliseconds):
        return None
    if not _MIN_LOCATION_UNIX_MILLISECONDS <= milliseconds < _MAX_LOCATION_UNIX_MILLISECONDS:
        return None
    try:
        return datetime.fromtimestamp(milliseconds / 1000, tz=UTC)
    except (OSError, OverflowError, ValueError):
        return None
