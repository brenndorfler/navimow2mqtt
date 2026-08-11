"""Cloud event types exchanged with the async bridge."""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field as dataclass_field
from datetime import UTC, datetime
from typing import Any


@dataclass(frozen=True)
class CloudEvent:
    device_id: str
    channel: str
    payload: dict[str, Any]
    received_at: datetime = dataclass_field(default_factory=lambda: datetime.now(UTC))
