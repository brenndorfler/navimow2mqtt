"""Persistent, robust start-time learning for the predictive telemetry guard."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from statistics import median
from zoneinfo import ZoneInfo

LOCAL_TZ = ZoneInfo("Europe/Berlin")
SCHEMA_VERSION = 1


def _seconds(value: datetime) -> float:
    local = value.astimezone(LOCAL_TZ)
    return local.hour * 3600 + local.minute * 60 + local.second + local.microsecond / 1_000_000


def _quantile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = (len(ordered) - 1) * fraction
    low = int(index)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (index - low)


def _clock_text(value: float) -> str:
    value %= 86_400
    return f"{int(value // 3600):02}:{int(value % 3600 // 60):02}:{int(value % 60):02}"


@dataclass(frozen=True)
class StartModel:
    expected_seconds: float
    source: str
    samples: int
    recent_samples: int
    confidence: str
    median_seconds: float
    mad_seconds: float
    p10_seconds: float
    p90_seconds: float
    drift_minutes_per_day: float | None = None

    @property
    def expected_start(self) -> str:
        return _clock_text(self.expected_seconds)


class StartHistory:
    """Versioned, atomically persisted individual start observations."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.devices: dict[str, list[dict[str, object]]] = {}

    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
            if value.get("schema_version") != SCHEMA_VERSION:
                raise ValueError("unsupported_schema")
            self.devices = {
                str(device): list(data.get("starts", []))
                for device, data in value.get("devices", {}).items()
                if isinstance(data, dict)
            }
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            corrupt = self.path.with_name(
                f"{self.path.name}.corrupt-{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}"
            )
            try:
                self.path.replace(corrupt)
            except OSError:
                pass
            self.devices = {}
            raise ValueError(f"history_load_failed:{type(exc).__name__}") from exc

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        value = {
            "schema_version": SCHEMA_VERSION,
            "generated_at": datetime.now(UTC).isoformat(),
            "timezone": "Europe/Berlin",
            "devices": {device: {"starts": starts} for device, starts in self.devices.items()},
        }
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        with temporary.open("w", encoding="utf-8") as handle:
            json.dump(value, handle, indent=2, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, self.path)

    def add(
        self, device_id: str, timestamp: datetime, quality: str, usable: bool, source: str
    ) -> bool:
        starts = self.devices.setdefault(device_id, [])
        text = timestamp.astimezone(LOCAL_TZ).isoformat()
        if any(item.get("timestamp") == text for item in starts):
            return False
        starts.append(
            {
                "timestamp": text,
                "weekday": timestamp.astimezone(LOCAL_TZ).isoweekday(),
                "quality": quality,
                "usable_for_prediction": usable,
                "source": source,
            }
        )
        return True

    def usable(self, device_id: str, now: datetime, days: int) -> list[datetime]:
        cutoff = now.astimezone(LOCAL_TZ) - timedelta(days=days)
        result = []
        for item in self.devices.get(device_id, []):
            if item.get("quality") != "confirmed" or item.get("usable_for_prediction") is not True:
                continue
            try:
                stamp = datetime.fromisoformat(str(item["timestamp"]))
            except (KeyError, ValueError):
                continue
            if stamp >= cutoff:
                result.append(stamp)
        return sorted(result)


def build_model(
    history: StartHistory, device_id: str, now: datetime, history_days: int, recent_starts: int
) -> StartModel | None:
    samples = history.usable(device_id, now, history_days)
    values = [_seconds(item) for item in samples]
    if len(values) < 2 or (len(values) == 2 and max(values) - min(values) > 900):
        return None
    weekday = [
        _seconds(item)
        for item in samples
        if item.astimezone(LOCAL_TZ).isoweekday() == now.astimezone(LOCAL_TZ).isoweekday()
    ]
    if len(weekday) >= 3 and _quantile(weekday, 0.9) - _quantile(weekday, 0.1) <= 900:
        values = weekday
        source = "weekday"
    else:
        source = "global"
    long = median(values)
    recent_values = [_seconds(item) for item in samples[-recent_starts:]]
    recent = median(recent_values)
    # Recent data adapts gradually: at most 10 minutes from robust long-term median.
    correction = max(-600.0, min(600.0, recent - long)) if len(recent_values) >= 3 else 0.0
    drift: float | None = None
    recent_samples = samples[-recent_starts:]
    recent_days = [item.astimezone(LOCAL_TZ).date().toordinal() for item in recent_samples]
    if len(set(recent_days)) >= 5 and median(abs(item - recent) for item in recent_values) <= 900:
        slopes = [
            (recent_values[right] - recent_values[left]) / (recent_days[right] - recent_days[left])
            for left in range(len(recent_values))
            for right in range(left + 1, len(recent_values))
            if recent_days[right] != recent_days[left]
        ]
        if slopes:
            drift = median(slopes) / 60.0
    days_since_recent = max(0, now.astimezone(LOCAL_TZ).date().toordinal() - recent_days[-1])
    trend_correction = (
        0.0 if drift is None else max(-600.0, min(600.0, drift * 60 * days_since_recent))
    )
    expected = long + 0.6 * correction + trend_correction
    mad = median([abs(item - long) for item in values])
    confidence = (
        "HIGH"
        if len(values) >= 3 and _quantile(values, 0.9) - _quantile(values, 0.1) <= 900
        else "MEDIUM"
    )
    return StartModel(
        expected,
        source,
        len(values),
        len(recent_values),
        confidence,
        long,
        mad,
        _quantile(values, 0.1),
        _quantile(values, 0.9),
        drift,
    )
