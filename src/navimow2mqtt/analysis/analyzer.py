"""Deterministic documentation generator for observed MQTT payload files."""

from __future__ import annotations

import json
import os
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

from navimow2mqtt.recording.raw import sanitize_payload

_CHANNEL_ORDER = ("state", "attributes", "event", "location")
_TITLES = {
    "state": "State",
    "attributes": "Attributes",
    "event": "Event",
    "location": "Location",
}
_IDENTIFIER_FIELDS = {
    "device_id",
    "deviceid",
    "serial",
    "serial_number",
    "serialnumber",
    "mac",
    "mac_address",
}
_KNOWN_FIELDS = {
    ("state", "state"): ("Beobachteter Rohzustand.", "state"),
    ("state", "status"): ("Alternatives beobachtetes Rohzustandsfeld.", "state"),
    ("state", "vehicleState"): ("Alternatives beobachtetes Rohzustandsfeld.", "state"),
    ("state", "battery"): ("Direkt beobachteter Batteriewert.", "battery"),
    ("state", "capacityRemaining"): ("Beobachtete Kapazitätsliste.", "battery"),
    ("state", "capacityRemaining[]"): (
        "Eintrag der beobachteten Kapazitätsliste.",
        "battery",
    ),
    ("state", "capacityRemaining[].unit"): (
        "Einheit eines Kapazitätseintrags.",
        "battery",
    ),
    ("state", "capacityRemaining[].rawValue"): (
        "Rohwert eines Kapazitätseintrags.",
        "battery",
    ),
    ("location", "postureX"): ("Beobachtete lokale/relative X-Koordinate.", "location.x"),
    ("location", "postureY"): ("Beobachtete lokale/relative Y-Koordinate.", "location.y"),
    ("location", "postureTheta"): (
        "Beobachteter Ausrichtungswinkel ohne Umrechnung.",
        "location.theta",
    ),
    ("location", "mowingPercentage"): (
        "Beobachteter Mähfortschritt.",
        "location.mowing_percentage",
    ),
    ("location", "vehicleState"): (
        "Uninterpretierter beobachteter Rohwert.",
        "location.vehicle_state_raw",
    ),
    ("location", "time"): (
        "Beobachtetes Zeitfeld; Semantik nicht belegt.",
        "location.upstream_time",
    ),
}


class AnalysisInputError(ValueError):
    """A recorder file is malformed and cannot be analyzed safely."""


@dataclass(frozen=True)
class Observation:
    timestamp: datetime
    device_id: str
    device_name: str
    topic: str
    channel: str
    payload: dict[str, Any] | list[Any]
    payload_bytes: int
    path: Path


@dataclass
class FieldStatistics:
    """Aggregated observations for one flattened JSON path."""

    seen: int = 0
    types: set[str] = field(default_factory=set)
    distinct: dict[str, Any] = field(default_factory=dict)
    minimum: float | None = None
    maximum: float | None = None

    def observe(self, value: Any) -> str:
        encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        self.seen += 1
        self.types.add(_json_type(value))
        self.distinct.setdefault(encoded, value)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            number = float(value)
            self.minimum = number if self.minimum is None else min(self.minimum, number)
            self.maximum = number if self.maximum is None else max(self.maximum, number)
        return encoded


@dataclass(frozen=True)
class AnalysisResult:
    """Paths and input count produced by one complete analysis."""

    files: int
    payload_document: Path
    timeline_document: Path
    statistics_document: Path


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


def _flatten(value: Any, path: str = "") -> list[tuple[str, Any]]:
    fields: list[tuple[str, Any]] = []
    if isinstance(value, dict):
        if path:
            fields.append((path, value))
        for key, item in value.items():
            child = f"{path}.{key}" if path else str(key)
            fields.extend(_flatten(item, child))
    elif isinstance(value, list):
        if path:
            fields.append((path, value))
        for item in value:
            fields.extend(_flatten(item, f"{path}[]"))
    elif path:
        fields.append((path, value))
    return fields


def _redact_identifiers(value: Any) -> Any:
    """Remove device identifiers from publishable generated documentation."""
    if isinstance(value, dict):
        return {
            key: (
                "<identifier-redacted>"
                if key.casefold() in _IDENTIFIER_FIELDS
                else _redact_identifiers(item)
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact_identifiers(item) for item in value]
    return value


def _parse_timestamp(value: object) -> datetime:
    if not isinstance(value, str):
        raise AnalysisInputError("timestamp fehlt oder ist ungültig")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise AnalysisInputError("timestamp ist kein ISO-Zeitpunkt") from exc
    if parsed.tzinfo is None:
        raise AnalysisInputError("timestamp besitzt keine Zeitzone")
    return parsed


def _load_observation(path: Path) -> Observation:
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AnalysisInputError("Recorderdatei ist kein lesbares JSON-Objekt") from exc
    if not isinstance(document, dict) or document.get("source") != "cloud_mqtt":
        raise AnalysisInputError("Recorderdatei besitzt keine unterstützte Quelle")
    device = document.get("device")
    payload = document.get("payload")
    topic = document.get("topic")
    if not isinstance(device, dict) or not isinstance(topic, str):
        raise AnalysisInputError("Recorderdatei besitzt nicht die erwartete Hülle")
    device_id = device.get("id")
    device_name = device.get("name")
    if not isinstance(device_id, str) or not isinstance(device_name, str):
        raise AnalysisInputError("Gerätemetadaten sind ungültig")
    channel = topic.rstrip("/").rsplit("/", 1)[-1]
    if not isinstance(payload, dict) and not (channel == "location" and isinstance(payload, list)):
        raise AnalysisInputError("Recorderdatei besitzt keine unterstützte Payloadform")
    safe_payload = sanitize_payload(payload)
    if not isinstance(safe_payload, (dict, list)):
        raise AnalysisInputError("Payload ist kein JSON-Objekt oder Location-Array")
    payload_bytes = len(
        json.dumps(safe_payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    )
    return Observation(
        timestamp=_parse_timestamp(document.get("timestamp")),
        device_id=device_id,
        device_name=device_name,
        topic=topic,
        channel=channel,
        payload=safe_payload,
        payload_bytes=payload_bytes,
        path=path,
    )


def load_observations(root: Path) -> list[Observation]:
    """Load all recorder JSON files in deterministic time/path order."""
    observations = [_load_observation(path) for path in sorted(root.rglob("*.json"))]
    observations.sort(key=lambda item: (item.timestamp, str(item.path)))
    return observations


def analyze_directory(root: Path, docs_dir: Path) -> AnalysisResult:
    """Analyze the corpus and atomically regenerate all three Markdown documents."""
    observations = load_observations(root) if root.exists() else []
    docs_dir.mkdir(parents=True, exist_ok=True)
    payload_path = docs_dir / "mqtt-payloads.md"
    timeline_path = docs_dir / "mqtt-event-sequence.md"
    statistics_path = docs_dir / "mqtt-statistics.md"
    _write_atomic(payload_path, render_payload_document(observations))
    _write_atomic(timeline_path, render_timeline_document(observations))
    _write_atomic(statistics_path, render_statistics_document(observations))
    return AnalysisResult(len(observations), payload_path, timeline_path, statistics_path)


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


def _field_data(
    observations: list[Observation], channel: str
) -> tuple[dict[str, FieldStatistics], dict[str, list[list[str]]]]:
    statistics: dict[str, FieldStatistics] = defaultdict(FieldStatistics)
    series: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for observation in observations:
        if observation.channel != channel:
            continue
        for sample in _samples(observation):
            sample = _redact_identifiers(sample)
            values_in_sample: dict[str, list[str]] = defaultdict(list)
            for path, value in _flatten(sample):
                encoded = statistics[path].observe(value)
                values_in_sample[path].append(encoded)
            for path, encoded_values in values_in_sample.items():
                combined = json.dumps(sorted(encoded_values), separators=(",", ":"))
                series[path][observation.device_id].append(combined)
    return dict(statistics), {
        path: list(device_series.values()) for path, device_series in series.items()
    }


def _samples(observation: Observation) -> list[dict[str, Any]]:
    if isinstance(observation.payload, dict):
        return [observation.payload]
    return [item for item in observation.payload if isinstance(item, dict)]


def _change_label(statistics: FieldStatistics, sequences: list[list[str]]) -> str:
    if statistics.seen == 1:
        return "nur einmal beobachtet"
    if len(statistics.distinct) == 1:
        return "nie geändert"
    comparisons = sum(max(0, len(values) - 1) for values in sequences)
    if comparisons == 0:
        return "Änderung nicht bestimmbar"
    transitions = sum(
        previous != current for values in sequences for previous, current in pairwise(values)
    )
    if transitions == 0:
        return "nie geändert (je Gerät)"
    ratio = transitions / comparisons
    return "ändert sich häufig" if ratio >= 0.5 else "ändert sich gelegentlich"


def _format_number(value: float) -> str:
    return str(int(value)) if value.is_integer() else f"{value:g}"


def _observed_text(statistics: FieldStatistics, series: list[list[str]]) -> str:
    parts = [f"{statistics.seen}x", _change_label(statistics, series)]
    if statistics.minimum is not None and statistics.maximum is not None:
        parts.append(
            f"Min/Max {_format_number(statistics.minimum)}..{_format_number(statistics.maximum)}"
        )
    enum_values = [
        value
        for value in statistics.distinct.values()
        if isinstance(value, (str, bool)) or value is None
    ]
    if enum_values and len(enum_values) == len(statistics.distinct) <= 20:
        rendered = ", ".join(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")) for value in enum_values
        )
        parts.append(f"Werte: {rendered}")
    return "; ".join(parts)


def _cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def render_payload_document(observations: list[Observation]) -> str:
    """Render observed examples and a merged flattened field catalog."""
    lines = [
        "# MQTT-Payloads",
        "",
        "> Automatisch aus lokalen Beobachtungen erzeugt. Beschreibungen mit „Unbekannt“",
        "> sind keine Protokollannahmen. Rohdaten können gerätebezogene Informationen enthalten.",
        "",
    ]
    channels = list(_CHANNEL_ORDER)
    channels.extend(
        sorted({item.channel for item in observations if item.channel not in _CHANNEL_ORDER})
    )
    for channel in channels:
        title = _TITLES.get(channel, channel)
        channel_observations = [item for item in observations if item.channel == channel]
        lines.extend((f"# {title}", "", "## Beispielpayload", ""))
        if channel_observations:
            example = json.dumps(
                _redact_identifiers(channel_observations[0].payload),
                ensure_ascii=False,
                indent=2,
            )
            lines.extend(("```json", example, "```", ""))
        else:
            lines.extend(("Noch keine Beobachtung vorhanden.", ""))
        lines.extend(
            (
                "## Felder",
                "",
                "| Feld | Typ | Beobachtet | Beschreibung | Normalisiert |",
                "|---|---|---:|---|---|",
            )
        )
        statistics, series = _field_data(observations, channel)
        if not statistics:
            lines.append("| — | — | 0x | Noch keine Beobachtung. | nein |")
        for path, item in sorted(statistics.items()):
            description, normalized = _KNOWN_FIELDS.get(
                (channel, path), ("⚠ Unbekannt; Bedeutung nicht belegt.", "nein")
            )
            lines.append(
                "| "
                + " | ".join(
                    (
                        _cell(f"`{path}`"),
                        _cell(", ".join(sorted(item.types))),
                        _cell(_observed_text(item, series.get(path, []))),
                        _cell(description),
                        _cell(normalized),
                    )
                )
                + " |"
            )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _raw_state(payload: dict[str, Any]) -> str | None:
    for field_name in ("state", "status", "vehicleState"):
        value = payload.get(field_name)
        if isinstance(value, str):
            return value
    return None


def render_timeline_document(observations: list[Observation]) -> str:
    """Render collapsed per-device state sequences and observed transition counts."""
    sequences: dict[str, list[str]] = defaultdict(list)
    transitions: Counter[tuple[str, str]] = Counter()
    for observation in observations:
        if observation.channel != "state":
            continue
        assert isinstance(observation.payload, dict)
        value = _raw_state(observation.payload)
        if value is None:
            continue
        sequence = sequences[observation.device_id]
        if sequence and sequence[-1] == value:
            continue
        if sequence:
            transitions[(sequence[-1], value)] += 1
        sequence.append(value)
    lines = [
        "# MQTT-Ereignisfolgen",
        "",
        "> Automatisch beobachtete, zeitlich sortierte Zustandsfolgen. Sie belegen keine",
        "> Kausalität oder vollständige Zustandsmaschine.",
        "",
        "## Zustandsfolgen je Gerät",
        "",
    ]
    if not sequences:
        lines.extend(("Noch keine State-Folge vorhanden.", ""))
    for index, (_device_id, sequence) in enumerate(sorted(sequences.items()), start=1):
        shown = sequence[-100:]
        prefix = "… → " if len(sequence) > len(shown) else ""
        lines.extend(
            (
                f"### Gerät {index}",
                "",
                prefix + " → ".join(_cell(value) for value in shown),
                "",
            )
        )
    lines.extend(
        (
            "## Beobachtete Übergänge",
            "",
            "| Von | Nach | Anzahl |",
            "|---|---|---:|",
        )
    )
    if not transitions:
        lines.append("| — | — | 0 |")
    for (before, after), count in transitions.most_common():
        lines.append(f"| {_cell(before)} | {_cell(after)} | {count} |")
    return "\n".join(lines).rstrip() + "\n"


def render_statistics_document(observations: list[Observation]) -> str:
    """Render corpus counts and serialized payload-size statistics."""
    counts = Counter(item.channel for item in observations)
    location_samples = sum(
        len(_samples(item)) for item in observations if item.channel == "location"
    )
    sizes = [item.payload_bytes for item in observations]
    average = sum(sizes) / len(sizes) if sizes else 0.0
    maximum = max(sizes, default=0)
    lines = [
        "# MQTT-Statistik",
        "",
        "> Größen beziehen sich auf die UTF-8-kodierte, kompakte JSON-Payload nach",
        "> Sicherheitsredaktion, nicht auf MQTT-Frame-Overhead.",
        "",
        "## Payload-Anzahl",
        "",
        "| Kanal | Anzahl |",
        "|---|---:|",
    ]
    for channel in _CHANNEL_ORDER:
        lines.append(f"| {_TITLES[channel]} | {counts[channel]} |")
    for channel in sorted(counts.keys() - set(_CHANNEL_ORDER)):
        lines.append(f"| {_cell(channel)} | {counts[channel]} |")
    lines.extend(
        (
            "",
            "## Gesamtwerte",
            "",
            "| Kennzahl | Wert |",
            "|---|---:|",
            f"| Payloads gesamt | {len(observations)} |",
            f"| Location-Payloads | {counts['location']} |",
            f"| Location-Samples | {location_samples} |",
            f"| Durchschnittliche Payloadgröße | {average:.1f} Bytes |",
            f"| Maximale Payloadgröße | {maximum} Bytes |",
            f"| Anzahl Geräte | {len({item.device_id for item in observations})} |",
            f"| Anzahl verschiedener Topics | {len({item.topic for item in observations})} |",
        )
    )
    return "\n".join(lines).rstrip() + "\n"
