"""Deterministic network-free cloud source."""

from __future__ import annotations

import asyncio
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from navimow2mqtt.model.snapshot import DeviceInfo

from .events import CloudEvent

FAKE_SEQUENCE: tuple[dict[str, Any], ...] = (
    {"state": "docked", "battery": 80},
    {"state": "mowing", "battery": 79},
    {"state": "returning", "battery": 45},
    {"state": "charging", "battery": 44},
    {"state": "unknown"},
)


@dataclass
class FakeCloudAdapter:
    """A source that never opens HTTP, DNS, or MQTT connections."""

    sequence: Sequence[dict[str, Any]] = FAKE_SEQUENCE
    interval_seconds: float = 1.0
    commands: list[tuple[str, str]] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()
        self.devices = [DeviceInfo(device_id="fake-mower", name="Navimow Fake")]
        self._task: asyncio.Task[None] | None = None
        self._stopping = False

    async def discover_devices(self) -> list[DeviceInfo]:
        return list(self.devices)

    async def connect(self) -> None:
        self._stopping = False
        self._task = asyncio.create_task(self._produce())

    async def _produce(self) -> None:
        for payload in self.sequence:
            if self._stopping:
                return
            await self.events.put(CloudEvent("fake-mower", "state", dict(payload)))
            if self.interval_seconds:
                await asyncio.sleep(self.interval_seconds)

    async def status_payload(self, _device_id: str) -> dict[str, Any] | None:
        return None

    async def execute_command(self, device_id: str, command: str) -> None:
        """Record deterministic fake writes without contacting a cloud service."""
        if device_id not in {device.device_id for device in self.devices}:
            raise ValueError("unknown_device")
        self.commands.append((device_id, command))

    async def disconnect(self) -> None:
        self._stopping = True
        if self._task is not None:
            self._task.cancel()
            await asyncio.gather(self._task, return_exceptions=True)
            self._task = None
