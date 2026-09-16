"""Network-free cloud adapter for a missing or expired local token."""

from __future__ import annotations

import asyncio
from typing import Any

from navimow2mqtt.cloud.events import CloudEvent
from navimow2mqtt.cloud.rest import CloudAuthenticationError
from navimow2mqtt.model.snapshot import DeviceInfo


class AuthenticationRequiredCloudAdapter:
    """Drive the existing service state machine to auth_required without cloud I/O."""

    def __init__(self) -> None:
        self.events: asyncio.Queue[CloudEvent] = asyncio.Queue()

    async def discover_devices(self) -> list[DeviceInfo]:
        raise CloudAuthenticationError("Lokale Authentifizierung erforderlich")

    async def connect(self) -> None:
        return

    async def status_payload(self, device_id: str) -> dict[str, Any] | None:
        return None

    async def execute_command(self, device_id: str, command: str) -> None:
        raise CloudAuthenticationError("Lokale Authentifizierung erforderlich")

    async def disconnect(self) -> None:
        return
