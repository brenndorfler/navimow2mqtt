"""Deterministic, network-free CSV export of RAW Location recordings."""

from __future__ import annotations

import csv
import json
import math
import os
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from navimow2mqtt.model.normalize import normalize_location
from navimow2mqtt.recording.raw import sanitize_payload

CSV_COLUMNS = (
    "timestamp_receive",
    "timestamp_upstream",
    "device_id",
    "device_name",
    "x",
    "y",
    "theta",
    "vehicle_state",
    "type",
    "current_mow_boundary",
    "current_mow_progress",
    "action",
    "sub_action",
    "mowing_percentage",
    "subtotal_area",
    "mowing_week_area",
)


class ExportInputError(ValueError):
    """An exporter option is invalid."""


@dataclass(frozen=True)
class ExportOptions:
    """Validated inputs for one offline export."""

    input_dir: Path = Path("data/raw-mqtt")
    output_file: Path = Path("exports/location.csv")
    device: str | None = None
    since: datetime | None = None
    until: datetime | None = None
    delimiter: str = ";"
    decimal_point: str = "."
    include_raw: bool = False


@dataclass(frozen=True)
class ExportResult:
    """Summary of a completed CSV export."""

    files: int
    samples: int
    devices: int
    first_timestamp: datetime | None
    last_timestamp: datetime | None
    output_file: Path

    def summary(self) -> str:
        """Return the stable, human-readable CLI summary."""
        period = (
            f"{_utc_text(self.first_timestamp)} bis {_utc_text(self.last_timestamp)}"
            if self.first_timestamp is not None and self.last_timestamp is not None
            else "keine Samples"
        )
        return "\n".join(
            (
                "CSV exportiert",
                f"Dateien: {self.files}",
                f"Samples: {self.samples}",
                f"Geräte: {self.devices}",
                f"Zeitraum: {period}",
                f"Ausgabedatei: {self.output_file}",
            )
        )


@dataclass(frozen=True)
class _Row:
    timestamp: datetime
    path: str
    sample_index: int
    device_id: str
    values: tuple[str, ...]


def parse_iso_time(value: str) -> datetime:
    """Parse a timezone-aware ISO timestamp used by CLI filters."""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ExportInputError("Zeitfilter ist kein gültiger ISO-Zeitpunkt") from exc
    if parsed.tzinfo is None:
        raise ExportInputError("Zeitfilter benötigt eine Zeitzone")
    return parsed.astimezone(UTC)


def export_location_csv(options: ExportOptions) -> ExportResult:
    """Export recorded Location objects without opening any network client."""
    _validate_options(options)
    rows: list[_Row] = []
    contributing_files = 0
    if options.input_dir.exists():
        for path in sorted(options.input_dir.rglob("*.json")):
            loaded = _load_location_file(path, options)
            if loaded:
                contributing_files += 1
                rows.extend(loaded)
    rows.sort(key=lambda row: (row.timestamp, row.path, row.sample_index))
    _write_csv(options, rows)
    timestamps = [row.timestamp for row in rows]
    return ExportResult(
        files=contributing_files,
        samples=len(rows),
        devices=len({row.device_id for row in rows}),
        first_timestamp=min(timestamps, default=None),
        last_timestamp=max(timestamps, default=None),
        output_file=options.output_file,
    )


def _validate_options(options: ExportOptions) -> None:
    characters = (
        (options.delimiter, "--delimiter"),
        (options.decimal_point, "--decimal-point"),
    )
    for value, name in characters:
        if len(value) != 1 or value in {"\r", "\n", '"'}:
            raise ExportInputError(f"{name} muss genau ein zulässiges Zeichen sein")
    if options.since and options.until and options.since > options.until:
        raise ExportInputError("--since darf nicht nach --until liegen")


def _load_location_file(path: Path, options: ExportOptions) -> list[_Row]:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return []
    if not isinstance(document, dict) or document.get("source") != "cloud_mqtt":
        return []
    topic = document.get("topic")
    device = document.get("device")
    if not isinstance(topic, str) or topic.rstrip("/").rsplit("/", 1)[-1] != "location":
        return []
    if not isinstance(device, dict):
        return []
    device_id, device_name = device.get("id"), device.get("name")
    if not isinstance(device_id, str) or not isinstance(device_name, str):
        return []
    if options.device is not None and options.device not in {device_id, device_name}:
        return []
    received = _parse_recorder_timestamp(document.get("timestamp"))
    if received is None:
        return []
    if options.since and received < options.since:
        return []
    if options.until and received > options.until:
        return []
    payload = sanitize_payload(document.get("payload"))
    if isinstance(payload, dict):
        samples = [payload]
    elif isinstance(payload, list):
        samples = payload
    else:
        samples = []
    return [
        _make_row(path, index, received, device_id, device_name, sample, options)
        for index, sample in enumerate(samples)
        if isinstance(sample, dict)
    ]


def _make_row(
    path: Path,
    sample_index: int,
    received: datetime,
    device_id: str,
    device_name: str,
    sample: dict[str, Any],
    options: ExportOptions,
) -> _Row:
    normalized = normalize_location(device_id, sample, received_at=received)
    values: tuple[str, ...] = (
        _utc_text(received),
        _utc_text(normalized.upstream_time),
        device_id,
        device_name,
        _number(sample.get("postureX"), options.decimal_point),
        _number(sample.get("postureY"), options.decimal_point),
        _number(sample.get("postureTheta"), options.decimal_point),
        _scalar(sample.get("vehicleState")),
        _integer(sample.get("type")),
        _integer(sample.get("currentMowBoundary")),
        _number(sample.get("currentMowProgress"), options.decimal_point),
        _integer(sample.get("action")),
        _integer(sample.get("subAction")),
        _number(sample.get("mowingPercentage"), options.decimal_point),
        _number(sample.get("subtotalArea"), options.decimal_point),
        _number(sample.get("mowingWeekArea"), options.decimal_point),
    )
    if options.include_raw:
        compact = json.dumps(sample, ensure_ascii=False, separators=(",", ":"))
        values = (*values, compact)
    return _Row(received, str(path), sample_index, device_id, values)


def _parse_recorder_timestamp(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed.astimezone(UTC) if parsed.tzinfo is not None else None


def _decimal(value: object) -> Decimal | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    candidate = str(value).strip()
    if not candidate:
        return None
    try:
        result = Decimal(candidate)
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def _number(value: object, decimal_point: str) -> str:
    number = _decimal(value)
    if number is None:
        return ""
    rendered = format(number, "f")
    return rendered.replace(".", decimal_point)


def _integer(value: object) -> str:
    number = _decimal(value)
    return str(int(number)) if number is not None and number == number.to_integral_value() else ""


def _scalar(value: object) -> str:
    if value is None or isinstance(value, (dict, list, bool)):
        return ""
    if isinstance(value, float) and not math.isfinite(value):
        return ""
    return str(value)


def _utc_text(value: datetime | None) -> str:
    if value is None:
        return ""
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _write_csv(options: ExportOptions, rows: list[_Row]) -> None:
    options.output_file.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{options.output_file.name}.", dir=options.output_file.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.writer(handle, delimiter=options.delimiter, lineterminator="\n")
            writer.writerow((*CSV_COLUMNS, "raw_json") if options.include_raw else CSV_COLUMNS)
            writer.writerows(row.values for row in rows)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, options.output_file)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
