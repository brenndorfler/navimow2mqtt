from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from navimow2mqtt.model.cache import SnapshotCache
from navimow2mqtt.model.snapshot import Availability, Snapshot, Source, State


def snapshot(at: datetime, state: State) -> Snapshot:
    return Snapshot("abc", "Mower", Availability.ONLINE, state, 80, at, Source.CLOUD_MQTT)


@pytest.mark.asyncio
async def test_out_of_order_snapshot_is_ignored() -> None:
    cache = SnapshotCache()
    now = datetime.now(UTC)
    assert await cache.put(snapshot(now, State.MOWING))
    assert not await cache.put(snapshot(now - timedelta(seconds=1), State.DOCKED))
    assert (await cache.get("abc")).state is State.MOWING  # type: ignore[union-attr]


@pytest.mark.asyncio
async def test_equal_receive_time_does_not_replace_snapshot() -> None:
    cache = SnapshotCache()
    now = datetime.now(UTC)
    assert await cache.put(snapshot(now, State.MOWING))
    assert not await cache.put(snapshot(now, State.DOCKED))
