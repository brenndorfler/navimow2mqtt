"""Deterministic, observation-only research reports for RAW MQTT recordings."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

from navimow2mqtt import __version__
from navimow2mqtt.recording.raw import REDACTED, sanitize_payload

KNOWN_CHANNELS = ("state", "event", "attributes", "location")
REPORT_NAMES = (
    "discovery-field-inventory.md",
    "discovery-enums.md",
    "discovery-new-fields.md",
    "discovery-dynamics.md",
    "discovery-correlations.md",
    "discovery-events.md",
    "discovery-attributes.md",
    "discovery-topics.md",
    "discovery-sequences.md",
    "discovery-anomalies.md",
    "discovery-transition-summary.md",
)
NORMALIZED_FIELDS = {
    "state.state",
    "state.status",
    "state.vehicleState",
    "state.battery",
    "state.capacityRemaining",
    "state.capacityRemaining[].unit",
    "state.capacityRemaining[].rawValue",
    "location.postureX",
    "location.postureY",
    "location.postureTheta",
    "location.mowingPercentage",
    "location.vehicleState",
    "location.time",
}
DOCUMENTED_FIELDS = NORMALIZED_FIELDS | {
    "state.device_id",
    "state.timestamp",
    "location.action",
    "location.currentMowBoundary",
    "location.currentMowProgress",
    "location.mapWorkPosition",
    "location.mowStartType",
    "location.mowingWeekArea",
    "location.partitionIds",
    "location.partitionIds[]",
    "location.subAction",
    "location.subtotalArea",
    "location.taskDelay",
    "location.type",
}
_IDENTIFIER_MARKERS = (
    "serial",
    "mac",
    "imei",
    "iotid",
    "deviceid",
    "device_id",
    "productkey",
    "product_key",
)
_CONTINUOUS_MARKERS = (
    "time",
    "timestamp",
    "posture",
    "position",
    "percentage",
    "battery",
    "progress",
    "area",
    "latitude",
    "longitude",
)
_INTERESTING_MARKERS = (
    "vehiclestate",
    "type",
    "raw_state",
    "error",
    "status",
    "mode",
    "code",
    "mowingpercentage",
)
_KNOWN_TOPIC = re.compile(
    r"^/downlink/vehicle/([^/]+)/realtimeDate/(state|event|attributes|location)$"
)
_TOPIC_CREDENTIAL = re.compile(
    r"(?i)(access[_-]?token|refresh[_-]?token|token|password|pwdinfo|cookie|authorization|username)"
    r"=([^&/?#]+)"
)
_NUMERIC_STRING = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


class DiscoveryInputError(ValueError):
    """A recorder input or CLI filter is invalid."""


@dataclass(frozen=True)
class DiscoveryOptions:
    input_dir: Path = Path("data/raw-mqtt")
    output_dir: Path = Path("docs")
    correlation_window_seconds: float = 5.0
    device: str | None = None
    since: datetime | None = None
    until: datetime | None = None
    include_device_ids: bool = False


@dataclass(frozen=True)
class Record:
    timestamp: datetime
    device_id: str
    device_name: str
    topic: str
    channel: str
    payload: Any
    samples: tuple[dict[str, Any], ...]
    payload_form: str
    path: Path


@dataclass
class FieldStats:
    channel: str
    path: str
    seen: int = 0
    nulls: int = 0
    types: set[str] = field(default_factory=set)
    distinct: Counter[str] = field(default_factory=Counter)
    values: dict[str, Any] = field(default_factory=dict)
    first: datetime | None = None
    last: datetime | None = None
    devices: set[str] = field(default_factory=set)
    minimum: float | None = None
    maximum: float | None = None
    min_string_length: int | None = None
    max_string_length: int | None = None
    present_samples: set[tuple[str, int]] = field(default_factory=set)
    series: dict[str, list[tuple[datetime, str]]] = field(default_factory=lambda: defaultdict(list))

    @property
    def full_path(self) -> str:
        return f"{self.channel}.{self.path}"

    def observe(
        self,
        value: Any,
        timestamp: datetime,
        device_id: str,
        sample_token: tuple[str, int],
    ) -> None:
        encoded = _encode(value)
        self.seen += 1
        self.nulls += value is None
        self.types.add(_json_type(value))
        self.distinct[encoded] += 1
        self.values.setdefault(encoded, value)
        self.first = timestamp if self.first is None else min(self.first, timestamp)
        self.last = timestamp if self.last is None else max(self.last, timestamp)
        self.devices.add(device_id)
        self.present_samples.add(sample_token)
        self.series[device_id].append((timestamp, encoded))
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            number = float(value)
            if math.isfinite(number):
                self.minimum = number if self.minimum is None else min(self.minimum, number)
                self.maximum = number if self.maximum is None else max(self.maximum, number)
        if isinstance(value, str):
            length = len(value)
            self.min_string_length = (
                length if self.min_string_length is None else min(self.min_string_length, length)
            )
            self.max_string_length = (
                length if self.max_string_length is None else max(self.max_string_length, length)
            )
            candidate = value.strip()
            number = (
                float(candidate)
                if len(candidate) <= 32 and _NUMERIC_STRING.fullmatch(candidate)
                else math.nan
            )
            if math.isfinite(number):
                self.minimum = number if self.minimum is None else min(self.minimum, number)
                self.maximum = number if self.maximum is None else max(self.maximum, number)


@dataclass(frozen=True)
class DiscoveryResult:
    files: int
    channel_counts: dict[str, int]
    fields: int
    new_fields: int
    enum_candidates: int
    events: int
    unknown_topics: int
    reports: tuple[Path, ...]

    def summary(self) -> str:
        channels = ", ".join(
            f"{channel}={self.channel_counts.get(channel, 0)}"
            for channel in (*KNOWN_CHANNELS, "unknown")
        )
        return (
            f"Dateien: {self.files}; Payloads: {channels}; Felder: {self.fields}; "
            f"neue Felder: {self.new_fields}; Enum-Kandidaten: {self.enum_candidates}; "
            f"Events: {self.events}; unbekannte Topics: {self.unknown_topics}"
        )


@dataclass(frozen=True)
class DiscoveryData:
    records: list[Record]
    fields: dict[str, FieldStats]
    sample_counts: Counter[str]
    enum_fields: list[FieldStats]
    state_changes: list[tuple[datetime, str, str]]
    options: DiscoveryOptions


def parse_iso_filter(value: str) -> datetime:
    """Parse a timezone-aware ISO timestamp for CLI filtering."""
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DiscoveryInputError("Zeitfilter ist kein gültiger ISO-Zeitpunkt") from exc
    if parsed.tzinfo is None:
        raise DiscoveryInputError("Zeitfilter benötigt eine Zeitzone")
    return parsed.astimezone(UTC)


def discover(options: DiscoveryOptions) -> DiscoveryResult:
    """Load recorder files and atomically write all offline discovery reports."""
    if (
        not math.isfinite(options.correlation_window_seconds)
        or options.correlation_window_seconds < 0
    ):
        raise DiscoveryInputError("Korrelationsfenster muss eine nichtnegative endliche Zahl sein")
    if options.since and options.until and options.since > options.until:
        raise DiscoveryInputError("--since darf nicht nach --until liegen")
    records = _load_records(options)
    data = _build_data(records, options)
    options.output_dir.mkdir(parents=True, exist_ok=True)
    from .sequences import render_sequence_reports

    rendered = {
        REPORT_NAMES[0]: _render_inventory(data),
        REPORT_NAMES[1]: _render_enums(data),
        REPORT_NAMES[2]: _render_new_fields(data),
        REPORT_NAMES[3]: _render_dynamics(data),
        REPORT_NAMES[4]: _render_correlations(data),
        REPORT_NAMES[5]: _render_events(data),
        REPORT_NAMES[6]: _render_attributes(data),
        REPORT_NAMES[7]: _render_topics(data),
    }
    rendered.update(render_sequence_reports(data))
    reports: list[Path] = []
    for name in REPORT_NAMES:
        path = options.output_dir / name
        _write_atomic(path, rendered[name])
        reports.append(path)
    counts = Counter(
        record.channel if record.channel in KNOWN_CHANNELS else "unknown" for record in records
    )
    new_fields = sum(_classification(item) == "neu/unbekannt" for item in data.fields.values())
    unknown_topics = len({_safe_topic(item, options) for item in records if _unknown_topic(item)})
    return DiscoveryResult(
        files=len(records),
        channel_counts=dict(counts),
        fields=len(data.fields),
        new_fields=new_fields,
        enum_candidates=len(data.enum_fields),
        events=counts["event"],
        unknown_topics=unknown_topics,
        reports=tuple(reports),
    )


def _load_records(options: DiscoveryOptions) -> list[Record]:
    if not options.input_dir.exists():
        return []
    records: list[Record] = []
    for path in sorted(options.input_dir.rglob("*.json")):
        record = _load_record(path)
        if options.device and options.device not in {
            record.device_id,
            record.device_name,
            _device_label(record.device_id, False),
        }:
            continue
        if options.since and record.timestamp < options.since:
            continue
        if options.until and record.timestamp > options.until:
            continue
        records.append(record)
    records.sort(key=lambda item: (item.timestamp, str(item.path)))
    return records


def _load_record(path: Path) -> Record:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise DiscoveryInputError(f"Ungültige Recorderdatei: {path.name}") from exc
    if not isinstance(document, dict) or document.get("source") != "cloud_mqtt":
        raise DiscoveryInputError(f"Nicht unterstützte Recorderdatei: {path.name}")
    device = document.get("device")
    topic = document.get("topic")
    if not isinstance(device, dict) or not isinstance(topic, str):
        raise DiscoveryInputError(f"Recorderhülle ist ungültig: {path.name}")
    device_id, device_name = device.get("id"), device.get("name")
    if not isinstance(device_id, str) or not isinstance(device_name, str):
        raise DiscoveryInputError(f"Gerätemetadaten sind ungültig: {path.name}")
    timestamp = _timestamp(document.get("timestamp"), path.name)
    payload = sanitize_payload(document.get("payload"))
    channel = topic.rstrip("/").rsplit("/", 1)[-1] or "<empty>"
    samples: tuple[dict[str, Any], ...]
    if isinstance(payload, dict):
        samples = (payload,)
    elif isinstance(payload, list):
        samples = tuple(item for item in payload if isinstance(item, dict))
    else:
        samples = ()
    return Record(
        timestamp,
        device_id,
        device_name,
        topic,
        channel,
        payload,
        samples,
        _json_type(payload),
        path,
    )


def _timestamp(value: object, filename: str) -> datetime:
    if not isinstance(value, str):
        raise DiscoveryInputError(f"Recorderzeit fehlt: {filename}")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DiscoveryInputError(f"Recorderzeit ist ungültig: {filename}") from exc
    if parsed.tzinfo is None:
        raise DiscoveryInputError(f"Recorderzeit hat keine Zeitzone: {filename}")
    return parsed.astimezone(UTC)


def _build_data(records: list[Record], options: DiscoveryOptions) -> DiscoveryData:
    fields: dict[str, FieldStats] = {}
    sample_counts: Counter[str] = Counter()
    state_changes: list[tuple[datetime, str, str]] = []
    previous_state: dict[str, str] = {}
    for record in records:
        sample_counts[record.channel] += len(record.samples)
        for sample_index, sample in enumerate(record.samples):
            token = (str(record.path), sample_index)
            for path, value in _flatten(sample):
                key = f"{record.channel}.{path}"
                stats = fields.setdefault(key, FieldStats(record.channel, path))
                stats.observe(value, record.timestamp, record.device_id, token)
            if record.channel == "state":
                raw = _state_value(sample)
                if raw is not None and previous_state.get(record.device_id) != raw:
                    state_changes.append((record.timestamp, record.device_id, raw))
                    previous_state[record.device_id] = raw
    enums = [item for item in fields.values() if _is_enum_candidate(item)]
    enums.sort(key=lambda item: item.full_path)
    return DiscoveryData(records, fields, sample_counts, enums, state_changes, options)


def _flatten(value: Any, path: str = "") -> list[tuple[str, Any]]:
    result: list[tuple[str, Any]] = []
    if isinstance(value, dict):
        for key in sorted(value, key=str):
            child = f"{path}.{key}" if path else str(key)
            item = value[key]
            if isinstance(item, dict):
                result.extend(_flatten(item, child))
            elif isinstance(item, list):
                result.append((child, item))
                for entry in item:
                    result.extend(_flatten(entry, f"{child}[]"))
            else:
                result.append((child, item))
    elif path:
        result.append((path, value))
    return result


def _json_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "unknown"


def _encode(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _is_identifier_path(path: str) -> bool:
    lowered = re.sub(r"[^a-z0-9]", "", path.lower())
    return any(re.sub(r"[^a-z0-9]", "", marker) in lowered for marker in _IDENTIFIER_MARKERS)


def _safe_value(path: str, value: Any) -> str:
    if _is_identifier_path(path):
        return "`<identifier-redacted>`"
    sanitized = sanitize_payload(value)
    encoded = _encode(sanitized)
    if REDACTED in encoded:
        return "`<redacted>`"
    if isinstance(sanitized, str) and len(sanitized) > 80:
        encoded = _encode(sanitized[:77] + "…")
    elif len(encoded) > 120:
        encoded = encoded[:117] + "…"
    return f"`{_cell(encoded)}`"


def _device_label(device_id: str, include: bool) -> str:
    if include:
        return device_id
    digest = hashlib.sha256(device_id.encode()).hexdigest()[:10]
    return f"device-{digest}"


def _classification(item: FieldStats) -> str:
    if item.full_path in NORMALIZED_FIELDS:
        return "bereits normalisiert"
    if item.full_path in DOCUMENTED_FIELDS:
        return "dokumentiert, aber nicht normalisiert"
    return "neu/unbekannt"


def _is_enum_candidate(item: FieldStats) -> bool:
    distinct = len(item.distinct)
    if item.seen < 3 or distinct == 0 or distinct > 12:
        return False
    lowered = item.full_path.lower()
    highlighted = any(marker in lowered for marker in _INTERESTING_MARKERS)
    if not highlighted and any(marker in lowered for marker in _CONTINUOUS_MARKERS):
        return False
    scalar_values = list(item.values.values())
    if all(isinstance(value, (str, bool)) or value is None for value in scalar_values):
        return True
    if not highlighted and distinct / item.seen > 0.25:
        return False
    return all(isinstance(value, (str, int, bool)) or value is None for value in scalar_values)


def _dynamics(item: FieldStats) -> tuple[str, float, float, float | None]:
    comparisons = changes = 0
    intervals: list[float] = []
    for series in item.series.values():
        ordered = sorted(series, key=lambda entry: entry[0])
        last_change: datetime | None = None
        for before, after in pairwise(ordered):
            comparisons += 1
            if before[1] != after[1]:
                changes += 1
                if last_change is not None:
                    intervals.append((after[0] - last_change).total_seconds())
                last_change = after[0]
    rate = changes / comparisons if comparisons else 0.0
    repetition = 1.0 - rate if comparisons else 0.0
    distinct_ratio = len(item.distinct) / item.seen if item.seen else 0.0
    if item.seen == 1:
        label = "nur in einzelnen Payloads sichtbar"
    elif len(item.distinct) == 1:
        label = "konstant"
    elif (
        item.seen >= 4
        and distinct_ratio >= 0.5
        and item.minimum is not None
        and not _is_enum_candidate(item)
    ):
        label = "kontinuierlich"
    elif rate >= 0.5:
        label = "häufig geändert"
    else:
        label = "selten geändert"
    mean = sum(intervals) / len(intervals) if intervals else None
    return label, rate, repetition, mean


def _state_value(sample: dict[str, Any]) -> str | None:
    for name in ("raw_state", "state", "status", "vehicleState"):
        value = sample.get(name)
        if isinstance(value, str):
            return value
    return None


def _metadata(data: DiscoveryData) -> list[str]:
    records = data.records
    generated = records[-1].timestamp if records else datetime(1970, 1, 1, tzinfo=UTC)
    period = (
        f"{_time(records[0].timestamp)} bis {_time(records[-1].timestamp)}"
        if records
        else "keine Daten"
    )
    options = data.options
    lines = [
        "> Reproduzierbarer Offline-Forschungsbericht; Beobachtungen sind keine",
        "> Protokollspezifikation.",
        "",
        f"- Generierungszeit/Datenstand: `{_time(generated)}`",
        f"- Analysierte Dateien: {len(records)}",
        f"- Zeitraum: {period}",
        f"- Geräte: {len({item.device_id for item in records})}",
        f"- Analyzer-Version: `{__version__}`",
        f"- Optionen: `correlation_window_seconds={options.correlation_window_seconds:g}; "
        f"device={_option_device(options)}; since={_optional_time(options.since)}; "
        f"until={_optional_time(options.until)}; "
        f"include_device_ids={str(options.include_device_ids).lower()}`",
        "",
    ]
    if options.include_device_ids:
        lines.extend(
            (
                "> **WARNUNG:** Geräte-IDs sind enthalten; dieser Bericht ist nicht zur",
                "> Veröffentlichung geeignet.",
                "",
            )
        )
    return lines


def _render_inventory(data: DiscoveryData) -> str:
    lines = ["# Discovery: Feldinventar", "", *_metadata(data)]
    for channel in sorted({item.channel for item in data.records} | set(KNOWN_CHANNELS)):
        lines.extend(
            (
                f"## {_cell(channel)}",
                "",
                "| Feldpfad | Typ | Vorkommen | Verschieden | Erste/letzte Beobachtung | "
                "Geräte | Beispiele | Min/Max | Stringlänge | Null | Fehlend |",
                "|---|---|---:|---:|---|---:|---|---|---|---:|---:|",
            )
        )
        items = sorted(
            (item for item in data.fields.values() if item.channel == channel),
            key=lambda item: item.full_path,
        )
        if not items:
            lines.append("| — | — | 0 | 0 | — | 0 | — | — | — | 0 | 0 |")
        for item in items:
            examples = ", ".join(
                _safe_value(item.full_path, item.values[key]) for key in sorted(item.distinct)[:5]
            )
            numeric = (
                f"{_number(item.minimum)}..{_number(item.maximum)}"
                if item.minimum is not None and item.maximum is not None
                else "—"
            )
            lengths = (
                f"{item.min_string_length}..{item.max_string_length}"
                if item.min_string_length is not None
                else "—"
            )
            missing = max(0, data.sample_counts[channel] - len(item.present_samples))
            lines.append(
                f"| `{_cell(item.full_path)}` | {', '.join(sorted(item.types))} | {item.seen} | "
                f"{len(item.distinct)} | {_time(item.first)} / {_time(item.last)} | "
                f"{len(item.devices)} | {examples or '—'} | {numeric} | {lengths} | "
                f"{item.nulls} | {missing} |"
            )
        lines.append("")
    return _finish(lines)


def _render_enums(data: DiscoveryData) -> str:
    lines = ["# Discovery: Enum-Kandidaten", "", *_metadata(data)]
    lines.extend(
        (
            "Heuristik: mindestens drei Beobachtungen, höchstens zwölf Werte,",
            "geringe Kardinalität; kontinuierliche Messfelder werden ausgeschlossen.",
            "Bedeutungen werden nicht abgeleitet.",
            "",
        )
    )
    if not data.enum_fields:
        lines.append("Keine Enum-Kandidaten erkannt.")
    for item in data.enum_fields:
        lines.extend((f"## `{_cell(item.full_path)}`", ""))
        lines.append(
            f"Kanal: `{_cell(item.channel)}` · Zeitraum: {_time(item.first)} bis "
            f"{_time(item.last)} · "
            f"Geräte: {_devices(item.devices, data.options)}"
        )
        lines.extend(("", "| Wert | Häufigkeit |", "|---|---:|"))
        for encoded, count in sorted(item.distinct.items()):
            lines.append(f"| {_safe_value(item.full_path, item.values[encoded])} | {count} |")
        lines.append("")
    return _finish(lines)


def _render_new_fields(data: DiscoveryData) -> str:
    lines = ["# Discovery: Feldklassifikation", "", *_metadata(data)]
    lines.extend(("| Feldpfad | Kategorie | Vorkommen | Hinweis |", "|---|---|---:|---|"))
    for item in sorted(data.fields.values(), key=lambda value: value.full_path):
        category = _classification(item)
        rare = "nur selten beobachtet" if item.seen <= 2 else "—"
        lines.append(f"| `{_cell(item.full_path)}` | {category} | {item.seen} | {rare} |")
    if not data.fields:
        lines.append("| — | — | 0 | — |")
    return _finish(lines)


def _render_dynamics(data: DiscoveryData) -> str:
    lines = ["# Discovery: Änderungsverhalten", "", *_metadata(data)]
    lines.extend(
        (
            "| Feldpfad | Einordnung | Änderungsrate | Wiederholungsrate | Verschieden | "
            "Mittlere Zeit zwischen Änderungen |",
            "|---|---|---:|---:|---:|---:|",
        )
    )
    for item in sorted(data.fields.values(), key=lambda value: value.full_path):
        label, rate, repetition, mean = _dynamics(item)
        if _only_at_state_changes(item, data):
            label = "nur bei Zustandswechsel sichtbar"
        mean_text = f"{mean:.3f} s" if mean is not None else "—"
        lines.append(
            f"| `{_cell(item.full_path)}` | {label} | {rate:.3f} | {repetition:.3f} | "
            f"{len(item.distinct)} | {mean_text} |"
        )
    if not data.fields:
        lines.append("| — | — | 0 | 0 | 0 | — |")
    return _finish(lines)


def _render_correlations(data: DiscoveryData) -> str:
    lines = ["# Discovery: Zeitliche Korrelationen", "", *_metadata(data)]
    lines.extend(
        (
            f"Zeitfenster: ±{data.options.correlation_window_seconds:g} Sekunden. "
            "Die Treffer zeigen nur zeitliche Nähe, keine Kausalität.",
            "",
            "| Zustand | Nahes Feld | Wert | Treffer | Abstand Min/Max | Geräte |",
            "|---|---|---|---:|---:|---|",
        )
    )
    candidates = [
        item
        for item in data.fields.values()
        if item.channel != "state"
        and (
            any(marker in item.full_path.lower() for marker in _INTERESTING_MARKERS)
            or item.channel in {"event", "attributes"}
        )
    ]
    groups: dict[tuple[str, str, str], tuple[list[float], set[str]]] = {}
    window = data.options.correlation_window_seconds
    for state_time, device_id, state in data.state_changes:
        for item in candidates:
            for timestamp, encoded in item.series.get(device_id, []):
                delta = (timestamp - state_time).total_seconds()
                if abs(delta) <= window:
                    key = (state, item.full_path, encoded)
                    deltas, devices = groups.setdefault(key, ([], set()))
                    deltas.append(delta)
                    devices.add(device_id)
    candidate_by_path = {item.full_path: item for item in candidates}
    for (state, path, encoded), (deltas, devices) in sorted(groups.items()):
        item = candidate_by_path[path]
        value = _safe_value(path, item.values[encoded])
        lines.append(
            f"| `{_cell(state)}` | `{_cell(path)}` | {value} | {len(deltas)} | "
            f"{min(deltas):+.3f}..{max(deltas):+.3f} s | {_devices(devices, data.options)} |"
        )
    if not groups:
        lines.append("| — | — | — | 0 | — | — |")
    return _finish(lines)


def _render_events(data: DiscoveryData) -> str:
    lines = ["# Discovery: Events", "", *_metadata(data)]
    events = [item for item in data.records if item.channel == "event"]
    if not events:
        lines.append("Keine Event-Payloads beobachtet.")
        return _finish(lines)
    lines.extend(
        (
            "| Signatur | Häufigkeit | Erste/letzte Beobachtung | Felder | Werte | "
            "Zustand davor/danach | Location davor/danach |",
            "|---|---:|---|---|---|---|---|",
        )
    )
    groups: dict[str, list[tuple[Record, dict[str, Any]]]] = defaultdict(list)
    for record in events:
        for sample in record.samples:
            paths = tuple(path for path, _ in _flatten(sample))
            preferred = next(
                (sample.get(name) for name in ("type", "event", "code", "name") if name in sample),
                None,
            )
            signature = _encode(preferred) if preferred is not None else ",".join(paths)
            groups[signature].append((record, sample))
    for signature in sorted(groups):
        entries = groups[signature]
        record, sample = entries[0]
        first = min(item[0].timestamp for item in entries)
        last = max(item[0].timestamp for item in entries)
        fields = ", ".join(f"`{_cell(path)}`" for path, _ in _flatten(sample))
        values = ", ".join(_safe_value(f"event.{path}", value) for path, value in _flatten(sample))
        state_context = _context(data.records, record, "state")
        location_context = _context(data.records, record, "location")
        lines.append(
            f"| `{_cell(signature)}` | {len(entries)} | {_time(first)} / {_time(last)} | "
            f"{fields or '—'} | {values or '—'} | "
            f"{state_context} | {location_context} |"
        )
    return _finish(lines)


def _render_attributes(data: DiscoveryData) -> str:
    lines = ["# Discovery: Attributes", "", *_metadata(data)]
    items = sorted(
        (item for item in data.fields.values() if item.channel == "attributes"),
        key=lambda item: item.full_path,
    )
    if not items:
        lines.append("Keine Attributes-Payloads beobachtet.")
        return _finish(lines)
    lines.extend(("| Feldpfad | Verhalten | Werte | Beobachtungshinweis |", "|---|---|---|---|"))
    for item in items:
        behavior = _dynamics(item)[0]
        values = ", ".join(
            _safe_value(item.full_path, item.values[key]) for key in sorted(item.distinct)[:5]
        )
        lower = item.path.lower()
        hint = (
            "Name wirkt firmware-/gerätetypähnlich; Bedeutung unbestätigt."
            if any(marker in lower for marker in ("firmware", "model", "version", "serial"))
            else "Nur beobachtet; mögliche Konfigurationsbedeutung unbestätigt."
        )
        lines.append(f"| `{_cell(item.full_path)}` | {behavior} | {values or '—'} | {hint} |")
    return _finish(lines)


def _render_topics(data: DiscoveryData) -> str:
    lines = ["# Discovery: Unbekannte Topics", "", *_metadata(data)]
    groups: dict[str, list[Record]] = defaultdict(list)
    for record in data.records:
        if _unknown_topic(record):
            groups[_safe_topic(record, data.options)].append(record)
    lines.extend(
        (
            "| Topic | Payloads | Formen | Felder | Geräte | Erste/letzte Beobachtung |",
            "|---|---:|---|---|---:|---|",
        )
    )
    for topic, records in sorted(groups.items()):
        fields = sorted(
            {
                path
                for record in records
                for sample in record.samples
                for path, _ in _flatten(sample)
            }
        )
        lines.append(
            f"| `{_cell(topic)}` | {len(records)} | "
            f"{', '.join(sorted({item.payload_form for item in records}))} | "
            f"{', '.join(f'`{_cell(path)}`' for path in fields) or '—'} | "
            f"{len({item.device_id for item in records})} | {_time(records[0].timestamp)} / "
            f"{_time(records[-1].timestamp)} |"
        )
    if not groups:
        lines.append("| — | 0 | — | — | 0 | — |")
    return _finish(lines)


def _unknown_topic(record: Record) -> bool:
    match = _KNOWN_TOPIC.fullmatch(record.topic)
    return match is None or match.group(1) != record.device_id


def _only_at_state_changes(item: FieldStats, data: DiscoveryData) -> bool:
    if item.channel == "state" or item.seen < 2:
        return False
    window = data.options.correlation_window_seconds
    occurrences = [
        (timestamp, device_id)
        for device_id, series in item.series.items()
        for timestamp, _ in series
    ]
    return bool(occurrences) and all(
        any(
            state_device == device_id and abs((timestamp - state_time).total_seconds()) <= window
            for state_time, state_device, _ in data.state_changes
        )
        for timestamp, device_id in occurrences
    )


def _safe_topic(record: Record, options: DiscoveryOptions) -> str:
    topic = sanitize_payload(record.topic)
    safe = _TOPIC_CREDENTIAL.sub(lambda match: f"{match.group(1)}={REDACTED}", str(topic))
    if not options.include_device_ids:
        safe = safe.replace(record.device_id, _device_label(record.device_id, False))
    return safe[:512]


def _context(records: list[Record], target: Record, channel: str) -> str:
    candidates = [
        item
        for item in records
        if item.device_id == target.device_id and item.channel == channel and item.samples
    ]
    before = [item for item in candidates if item.timestamp <= target.timestamp]
    after = [item for item in candidates if item.timestamp >= target.timestamp]
    parts: list[str] = []
    for label, items, select in (("vor", before, -1), ("nach", after, 0)):
        if not items:
            continue
        record = items[select]
        sample = record.samples[-1]
        if channel == "state":
            shown = _state_value(sample) or "<kein Rohzustand>"
        else:
            shown = ",".join(path for path, _ in _flatten(sample)) or "<keine Felder>"
        parts.append(f"{label}: `{_cell(shown)}`")
    return "; ".join(parts) or "—"


def _devices(devices: set[str], options: DiscoveryOptions) -> str:
    return ", ".join(_device_label(value, options.include_device_ids) for value in sorted(devices))


def _time(value: datetime | None) -> str:
    if value is None:
        return "—"
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _optional_time(value: datetime | None) -> str:
    return _time(value) if value is not None else "-"


def _option_device(options: DiscoveryOptions) -> str:
    if options.device is None:
        return "-"
    return options.device if options.include_device_ids else "<filtered-device>"


def _number(value: float | None) -> str:
    if value is None:
        return "—"
    return str(int(value)) if value.is_integer() else f"{value:g}"


def _cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def _finish(lines: list[str]) -> str:
    return "\n".join(lines).rstrip() + "\n"


def _write_atomic(path: Path, content: str) -> None:
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
