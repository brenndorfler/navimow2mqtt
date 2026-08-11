"""Ordering-aware in-memory snapshot cache."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from datetime import UTC, datetime

from .normalize import normalize_experimental_location, normalize_location
from .snapshot import BoundaryTransition, ExperimentalLocationFields, NormalizedLocation, Snapshot


@dataclass(frozen=True)
class LocationUpdate:
    snapshot: NormalizedLocation
    updated_fields: frozenset[str]
    boundary_transition: BoundaryTransition | None


class SnapshotCache:
    def __init__(self) -> None:
        self._snapshots: dict[str, Snapshot] = {}
        self._lock = asyncio.Lock()

    async def put(self, snapshot: Snapshot) -> bool:
        """Store a snapshot unless it is older than the current one."""
        async with self._lock:
            current = self._snapshots.get(snapshot.device_id)
            if current is not None and snapshot.updated_at <= current.updated_at:
                return False
            self._snapshots[snapshot.device_id] = snapshot
            return True

    async def get(self, device_id: str) -> Snapshot | None:
        async with self._lock:
            return self._snapshots.get(device_id)

    async def mark_stale(self, device_id: str) -> Snapshot | None:
        async with self._lock:
            current = self._snapshots.get(device_id)
            if current is None:
                return None
            stale = current.mark_stale()
            self._snapshots[device_id] = stale
            return stale

    async def is_stale(self, device_id: str, stale_seconds: float) -> bool:
        current = await self.get(device_id)
        if current is None:
            return True
        age = (datetime.now(UTC) - current.updated_at).total_seconds()
        return age > stale_seconds


class LocationCache:
    """Ordering-aware cache that merges partial Location payloads per device."""

    def __init__(self) -> None:
        self._snapshots: dict[str, NormalizedLocation] = {}
        self._lock = asyncio.Lock()

    async def update(
        self, device_id: str, payload: dict[str, object], received_at: datetime
    ) -> NormalizedLocation | None:
        update = await self.update_with_transition(device_id, payload, received_at)
        return update.snapshot if update is not None else None

    async def update_with_transition(
        self, device_id: str, payload: dict[str, object], received_at: datetime
    ) -> LocationUpdate | None:
        """Merge one ordered sample and report a real Boundary value change atomically."""
        async with self._lock:
            current = self._snapshots.get(device_id)
            if current is not None and received_at <= current.updated_at:
                return None
            snapshot = normalize_location(
                device_id, payload, received_at=received_at, previous=current
            )
            self._snapshots[device_id] = snapshot
            tracked = {
                "current_mow_boundary": (current.current_mow_boundary if current else None),
                "current_mow_progress": (current.current_mow_progress if current else None),
                "partition_ids": (current.partition_ids if current else None),
                "mowing_week_area": (current.mowing_week_area if current else None),
                "subtotal_area": (current.subtotal_area if current else None),
                "action_raw": (current.action_raw if current else None),
                "type_raw": (current.type_raw if current else None),
            }
            changed = frozenset(
                name for name, before in tracked.items() if getattr(snapshot, name) != before
            )
            previous_boundary = current.current_mow_boundary if current else None
            transition = (
                BoundaryTransition(previous_boundary, snapshot.current_mow_boundary, received_at)
                if previous_boundary is not None
                and snapshot.current_mow_boundary is not None
                and snapshot.current_mow_boundary != previous_boundary
                else None
            )
            return LocationUpdate(snapshot, changed, transition)

    async def get(self, device_id: str) -> NormalizedLocation | None:
        async with self._lock:
            return self._snapshots.get(device_id)


class ExperimentalLocationCache:
    """Separate ordering-aware cache for opt-in experimental fields."""

    def __init__(self) -> None:
        self._snapshots: dict[str, ExperimentalLocationFields] = {}
        self._lock = asyncio.Lock()

    async def update(
        self, device_id: str, payload: dict[str, object], received_at: datetime
    ) -> ExperimentalLocationFields | None:
        async with self._lock:
            current = self._snapshots.get(device_id)
            if current is not None and received_at <= current.updated_at:
                return None
            snapshot = normalize_experimental_location(
                device_id, payload, received_at=received_at, previous=current
            )
            if snapshot is None:
                return None
            self._snapshots[device_id] = snapshot
            return snapshot

    async def get(self, device_id: str) -> ExperimentalLocationFields | None:
        async with self._lock:
            return self._snapshots.get(device_id)
