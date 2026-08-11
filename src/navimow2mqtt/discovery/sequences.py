"""Deterministic transition and sequence reports for offline discovery."""

from __future__ import annotations

import json
import re
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import pairwise

from .core import DiscoveryData, _cell, _encode, _finish, _metadata, _safe_value, _time

SEQUENCE_REPORT = "discovery-sequences.md"
ANOMALY_REPORT = "discovery-anomalies.md"
SUMMARY_REPORT = "discovery-transition-summary.md"
SEQUENCE_FIELDS = (
    "state.state",
    "location.vehicleState",
    "location.type",
    "location.action",
    "location.subAction",
    "location.currentMowBoundary",
    "location.partitionIds",
)
COCHANGE_FIELDS = (
    "location.vehicleState",
    "location.type",
    "location.action",
    "location.subAction",
    "location.currentMowProgress",
    "location.mowingPercentage",
    "location.subtotalArea",
)
_HEX_128 = re.compile(r"^[0-9A-Fa-f]{128}$")


@dataclass(frozen=True)
class Point:
    timestamp: datetime
    device_id: str
    value: str


@dataclass(frozen=True)
class Transition:
    timestamp: datetime
    device_id: str
    before: str
    after: str
    seconds: float


def render_sequence_reports(data: DiscoveryData) -> dict[str, str]:
    """Render the three sequence reports without network or mutable bridge state."""
    series = {path: _series(data, path) for path in SEQUENCE_FIELDS}
    transitions = {path: _transitions(items) for path, items in series.items()}
    return {
        SEQUENCE_REPORT: _render_sequences(data, series, transitions),
        ANOMALY_REPORT: _render_anomalies(data, series, transitions),
        SUMMARY_REPORT: _render_summary(data, transitions),
    }


def _series(data: DiscoveryData, path: str) -> dict[str, list[Point]]:
    channel, field = path.split(".", 1)
    result: dict[str, list[Point]] = defaultdict(list)
    for record in data.records:
        if record.channel != channel:
            continue
        for sample in record.samples:
            if field in sample:
                result[record.device_id].append(
                    Point(record.timestamp, record.device_id, _encode(sample[field]))
                )
    return {device: points for device, points in sorted(result.items())}


def _transitions(series: dict[str, list[Point]]) -> list[Transition]:
    result: list[Transition] = []
    for device_id, points in series.items():
        for before, after in pairwise(points):
            result.append(
                Transition(
                    after.timestamp,
                    device_id,
                    before.value,
                    after.value,
                    (after.timestamp - before.timestamp).total_seconds(),
                )
            )
    return result


def _compressed(series: dict[str, list[Point]]) -> dict[str, list[Point]]:
    result: dict[str, list[Point]] = {}
    for device_id, points in series.items():
        kept: list[Point] = []
        for point in points:
            if not kept or kept[-1].value != point.value:
                kept.append(point)
        result[device_id] = kept
    return result


def _sequence_counts(series: dict[str, list[Point]], length: int) -> Counter[tuple[str, ...]]:
    counts: Counter[tuple[str, ...]] = Counter()
    for points in _compressed(series).values():
        values = [point.value for point in points]
        counts.update(
            tuple(values[index : index + length]) for index in range(len(values) - length + 1)
        )
    return counts


def _render_sequences(
    data: DiscoveryData,
    series: dict[str, dict[str, list[Point]]],
    transitions: dict[str, list[Transition]],
) -> str:
    lines = ["# Discovery: Sequenzen", "", *_metadata(data)]
    lines.extend(
        (
            "Übergangsmatrizen enthalten alle aufeinanderfolgenden Beobachtungen einschließlich",
            "Wiederholungen. Sequenzen der Länge 2-4 werden pro Gerät nach dem Entfernen nur",
            "unmittelbar gleicher Nachbarwerte gebildet. Es werden keine Zustände interpretiert.",
            "",
        )
    )
    for path in SEQUENCE_FIELDS:
        lines.extend((f"## `{path}`", "", "### Übergangsmatrix", ""))
        lines.extend(
            (
                "| Von | Nach | Häufigkeit | Wahrscheinlichkeit | Mittlere Zeit |",
                "|---|---|---:|---:|---:|",
            )
        )
        grouped: dict[tuple[str, str], list[float]] = defaultdict(list)
        outgoing: Counter[str] = Counter()
        for item in transitions[path]:
            grouped[(item.before, item.after)].append(item.seconds)
            outgoing[item.before] += 1
        for (before, after), durations in sorted(grouped.items()):
            probability = len(durations) / outgoing[before]
            lines.append(
                f"| {_shown(path, before)} | {_shown(path, after)} | {len(durations)} | "
                f"{probability:.3f} | {statistics.fmean(durations):.3f} s |"
            )
        if not grouped:
            lines.append("| — | — | 0 | 0 | — |")
        for length in (2, 3, 4):
            lines.extend(("", f"### Häufige Sequenzen - Länge {length}", ""))
            lines.extend(("| Folge | Häufigkeit |", "|---|---:|"))
            counts = _sequence_counts(series[path], length)
            ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:20]
            for values, count in ranked:
                rendered = " → ".join(_shown_text(path, value) for value in values)
                lines.append(f"| `{_cell(rendered)}` | {count} |")
            if not ranked:
                lines.append("| — | 0 |")
        lines.append("")
    lines.extend(_render_cochanges(data, transitions))
    lines.extend(_render_drives(data, series["state.state"]))
    lines.extend(_render_boundaries(data, series))
    lines.extend(_render_actions(series, transitions["location.currentMowBoundary"]))
    lines.extend(_render_map_bytes(data))
    return _finish(lines)


def _render_cochanges(data: DiscoveryData, transitions: dict[str, list[Transition]]) -> list[str]:
    boundary = [
        item for item in transitions["location.currentMowBoundary"] if item.before != item.after
    ]
    other = {
        path: [item for item in _transitions(_series(data, path)) if item.before != item.after]
        for path in COCHANGE_FIELDS
    }
    lines = [
        "## Gleichzeitige Änderungen bei Boundarywechseln",
        "",
        "Fenster: ±3 Sekunden; die Tabelle zeigt zeitliche Nähe, keine Ursache.",
        "",
        "| Zeitpunkt | Boundary | Weitere beobachtete Wechsel |",
        "|---|---|---|",
    ]
    for item in boundary:
        matches: list[str] = []
        for path, candidates in other.items():
            for candidate in candidates:
                if (
                    candidate.device_id == item.device_id
                    and abs((candidate.timestamp - item.timestamp).total_seconds()) <= 3
                ):
                    matches.append(
                        f"`{path}` {_shown_text(path, candidate.before)}→"
                        f"{_shown_text(path, candidate.after)}"
                    )
        lines.append(
            f"| {_time(item.timestamp)} | {_shown('location.currentMowBoundary', item.before)}→"
            f"{_shown('location.currentMowBoundary', item.after)} | "
            f"{'; '.join(sorted(matches)) or '—'} |"
        )
    if not boundary:
        lines.append("| — | — | — |")
    lines.append("")
    return lines


def _render_drives(data: DiscoveryData, state_series: dict[str, list[Point]]) -> list[str]:
    docked = _encode("isDocked")
    paths: Counter[tuple[str, ...]] = Counter()
    observed = {point.value for points in state_series.values() for point in points}
    for points in _compressed(state_series).values():
        start: int | None = None
        for index, point in enumerate(points):
            if point.value != docked:
                continue
            if start is not None and index > start:
                paths[tuple(item.value for item in points[start : index + 1])] += 1
            start = index
    lines = [
        "## Fahrtfolgen zwischen zwei `isDocked`-Beobachtungen",
        "",
        "Eine Fahrtfolge ist hier rein formal eine komprimierte Folge von `isDocked` bis zum",
        "nächsten `isDocked`. Unvollständige Folgen am Rand des Datenbestands fehlen.",
        "",
        "| Folge | Häufigkeit |",
        "|---|---:|",
    ]
    for values, count in sorted(paths.items(), key=lambda item: (-item[1], item[0])):
        lines.append(
            f"| `{' → '.join(_shown_text('state.state', value) for value in values)}` | {count} |"
        )
    if not paths:
        lines.append("| — | 0 |")
    intermediates = [set(path[1:-1]) for path in paths.elements()]
    always = set.intersection(*intermediates) if intermediates else set()
    all_intermediates: set[str] = set().union(*intermediates)
    sometimes = all_intermediates - always
    never = observed - {docked} - all_intermediates
    lines.extend(
        (
            "",
            f"- Immer als Zwischenzustand: {_value_list('state.state', always)}",
            f"- Manchmal als Zwischenzustand: {_value_list('state.state', sometimes)}",
            "- Nie als Zwischenzustand in vollständigen Folgen: "
            f"{_value_list('state.state', never)}",
            "",
        )
    )
    return lines


def _render_boundaries(data: DiscoveryData, series: dict[str, dict[str, list[Point]]]) -> list[str]:
    progress = _series(data, "location.currentMowProgress")
    aggregates: dict[str, list[tuple[float, float | None, str]]] = defaultdict(list)
    incomplete: Counter[str] = Counter()
    for device_id, points in _compressed(series["location.currentMowBoundary"]).items():
        progress_points = progress.get(device_id, [])
        for index, point in enumerate(points):
            if index + 1 >= len(points):
                incomplete[point.value] += 1
                continue
            following = points[index + 1]
            values = [
                _numeric(item.value)
                for item in progress_points
                if point.timestamp <= item.timestamp <= following.timestamp
            ]
            valid = [value for value in values if value is not None]
            delta = valid[-1] - valid[0] if len(valid) >= 2 else None
            aggregates[point.value].append(
                (
                    (following.timestamp - point.timestamp).total_seconds(),
                    delta,
                    following.value,
                )
            )
    lines = [
        "## Boundary-Aufenthalte",
        "",
        "Dauer und Progressdifferenz reichen von der ersten Beobachtung einer Boundary bis zum",
        "nächsten beobachteten Boundarywechsel. Einheiten werden nicht angenommen.",
        "",
        "| Boundary | Aufenthalte | Median Dauer | Median Progress-Δ | Ende | Unvollständig |",
        "|---|---:|---:|---:|---|---:|",
    ]
    for value in sorted(set(aggregates) | set(incomplete)):
        runs = aggregates.get(value, [])
        durations = [item[0] for item in runs]
        deltas = [item[1] for item in runs if item[1] is not None]
        ends = Counter(item[2] for item in runs)
        end_text = ", ".join(
            f"{_shown_text('location.currentMowBoundary', target)} ({count})"
            for target, count in sorted(ends.items(), key=lambda item: (-item[1], item[0]))
        )
        lines.append(
            f"| {_shown('location.currentMowBoundary', value)} | {len(runs)} | "
            f"{_median(durations, ' s')} | {_median(deltas)} | {end_text or '—'} | "
            f"{incomplete[value]} |"
        )
    if not aggregates and not incomplete:
        lines.append("| — | 0 | — | — | — | 0 |")
    lines.append("")
    return lines


def _render_actions(
    series: dict[str, dict[str, list[Point]]], boundary_transitions: list[Transition]
) -> list[str]:
    actions = series["location.action"]
    lines = [
        "## Actions vor und nach Boundarywechseln",
        "",
        "Berücksichtigt wird die zeitlich nächste Action-Beobachtung innerhalb von drei Sekunden;",
        "ein Wert mit exakt gleichem Recorderzeitpunkt gilt als gleichzeitig.",
        "",
        "| Boundarywechsel | Davor | Gleichzeitig | Danach | Häufigkeit |",
        "|---|---|---|---|---:|",
    ]
    groups: Counter[tuple[str, str, str, str]] = Counter()
    for item in boundary_transitions:
        if item.before == item.after:
            continue
        candidates = actions.get(item.device_id, [])
        preceding = [
            point
            for point in candidates
            if 0 < (item.timestamp - point.timestamp).total_seconds() <= 3
        ]
        simultaneous = [point for point in candidates if point.timestamp == item.timestamp]
        following = [
            point
            for point in candidates
            if 0 < (point.timestamp - item.timestamp).total_seconds() <= 3
        ]
        before_value = (
            max(preceding, key=lambda point: point.timestamp).value if preceding else "<missing>"
        )
        after_value = (
            min(following, key=lambda point: point.timestamp).value if following else "<missing>"
        )
        simultaneous_value = simultaneous[-1].value if simultaneous else "<missing>"
        groups[(f"{item.before}→{item.after}", before_value, simultaneous_value, after_value)] += 1
    for (change, action_before, action_same, action_after), count in sorted(groups.items()):
        left, right = change.split("→", 1)
        lines.append(
            f"| {_shown('location.currentMowBoundary', left)}→"
            f"{_shown('location.currentMowBoundary', right)} | "
            f"{_optional_action(action_before)} | {_optional_action(action_same)} | "
            f"{_optional_action(action_after)} | {count} |"
        )
    if not groups:
        lines.append("| — | — | — | — | 0 |")
    lines.append("")
    return lines


def _render_map_bytes(data: DiscoveryData) -> list[str]:
    per_device: dict[str, list[bytes]] = defaultdict(list)
    total = valid = 0
    for record in data.records:
        if record.channel != "location":
            continue
        for sample in record.samples:
            if "mapWorkPosition" not in sample:
                continue
            total += 1
            value = sample["mapWorkPosition"]
            if isinstance(value, str) and _HEX_128.fullmatch(value):
                valid += 1
                per_device[record.device_id].append(bytes.fromhex(value))
    lines = [
        "## Byteanalyse `mapWorkPosition`",
        "",
        f"Gültige 128-Hexzeichen-Werte: {valid}/{total}. Bytepositionen sind nullbasiert. Die",
        "Analyse beschreibt nur Änderungen; sie interpretiert das Format nicht. Eine Position",
        "ist konstant bei 0 Wechseln, selten geändert bei einer Rate unter 0,1, sonst häufig.",
        "",
        "| Byte | Vergleiche | Änderungen | Änderungsrate | Einordnung |",
        "|---:|---:|---:|---:|---|",
    ]
    for position in range(64):
        comparisons = changes = 0
        for values in per_device.values():
            for before, after in pairwise(values):
                comparisons += 1
                changes += before[position] != after[position]
        rate = changes / comparisons if comparisons else 0.0
        if changes == 0:
            label = "konstant"
        else:
            label = "selten geändert" if rate < 0.1 else "häufig geändert"
        lines.append(f"| {position} | {comparisons} | {changes} | {rate:.3f} | {label} |")
    lines.append("")
    return lines


def _render_anomalies(
    data: DiscoveryData,
    series: dict[str, dict[str, list[Point]]],
    transitions: dict[str, list[Transition]],
) -> str:
    lines = ["# Discovery: Sequenzauffälligkeiten", "", *_metadata(data)]
    lines.extend(
        (
            "Auffälligkeiten sind reproduzierbare Seltenheitsheuristiken, keine Fehlerdiagnose und",
            "keine Protokollinterpretation.",
            "",
            "## Sehr seltene Zustände",
            "",
            "Werte mit höchstens drei Beobachtungen:",
            "",
            "| Feld | Wert | Beobachtungen |",
            "|---|---|---:|",
        )
    )
    rare_rows = 0
    for path in SEQUENCE_FIELDS:
        value_counts = Counter(point.value for points in series[path].values() for point in points)
        for value, count in sorted(value_counts.items()):
            if count <= 3:
                lines.append(f"| `{path}` | {_shown(path, value)} | {count} |")
                rare_rows += 1
    if not rare_rows:
        lines.append("| — | — | 0 |")
    lines.extend(("", "## Einmalige Zustandswechsel", "", "| Feld | Übergang |", "|---|---|"))
    unique_rows = 0
    for path in SEQUENCE_FIELDS:
        transition_counts = Counter(
            (item.before, item.after) for item in transitions[path] if item.before != item.after
        )
        for (before, after), count in sorted(transition_counts.items()):
            if count == 1:
                lines.append(f"| `{path}` | {_shown(path, before)}→{_shown(path, after)} |")
                unique_rows += 1
    if not unique_rows:
        lines.append("| — | — |")
    lines.extend(
        (
            "",
            "## Semantisch unbekannte Übergänge",
            "",
            "Für die numerischen Location-Felder ist keine Zustandsbedeutung belegt. Daher bleiben",
            "sämtliche unterschiedlichen Kanten semantisch unbekannt; die vollständigen realen",
            "Kanten und Häufigkeiten stehen in `discovery-sequences.md`.",
            "",
            "| Feld | Verschiedene beobachtete Wechselkanten |",
            "|---|---:|",
        )
    )
    for path in SEQUENCE_FIELDS[1:]:
        edges = {
            (item.before, item.after) for item in transitions[path] if item.before != item.after
        }
        lines.append(f"| `{path}` | {len(edges)} |")
    lines.extend(
        (
            "",
            "## Einmalige Sequenzen",
            "",
            "Maximal 50 komprimierte Folgen je Länge und Feld werden gezeigt.",
            "",
            "| Feld | Länge | Folge |",
            "|---|---:|---|",
        )
    )
    sequence_rows = 0
    for path in SEQUENCE_FIELDS:
        for length in (3, 4):
            sequence_counts = _sequence_counts(series[path], length)
            unique_sequences = sorted(
                sequence for sequence, count in sequence_counts.items() if count == 1
            )[:50]
            for sequence in unique_sequences:
                rendered = "→".join(_shown_text(path, item) for item in sequence)
                lines.append(f"| `{path}` | {length} | `{_cell(rendered)}` |")
                sequence_rows += 1
    if not sequence_rows:
        lines.append("| — | — | — |")
    lines.extend(
        (
            "",
            "## Möglicherweise inkonsistente Rücksprung-Kandidaten",
            "",
            "Folgen `A→B→A` sind nicht automatisch inkonsistent; sie werden nur als auffällige",
            "kurze Rücksprünge inventarisiert.",
            "",
            "| Feld | Folge | Häufigkeit |",
            "|---|---|---:|",
        )
    )
    bounce_rows = 0
    for path in SEQUENCE_FIELDS:
        for sequence, count in sorted(_sequence_counts(series[path], 3).items()):
            if sequence[0] == sequence[2]:
                rendered = "→".join(_shown_text(path, item) for item in sequence)
                lines.append(f"| `{path}` | `{_cell(rendered)}` | {count} |")
                bounce_rows += 1
    if not bounce_rows:
        lines.append("| — | — | 0 |")
    return _finish(lines)


def _render_summary(data: DiscoveryData, transitions: dict[str, list[Transition]]) -> str:
    lines = ["# Discovery: Übergangszusammenfassung", "", *_metadata(data)]
    lines.extend(
        (
            "Toplisten enthalten nur echte Wertwechsel; Wiederholungen bleiben in den",
            "vollständigen",
            "Übergangsmatrizen des Sequenzberichts sichtbar.",
            "",
        )
    )
    for title, path in (
        ("vehicleState", "location.vehicleState"),
        ("type", "location.type"),
        ("Boundary", "location.currentMowBoundary"),
        ("Action", "location.action"),
    ):
        lines.extend(
            (f"## Top 20 {title}-Übergänge", "", "| Übergang | Häufigkeit |", "|---|---:|")
        )
        counts = Counter(
            (item.before, item.after) for item in transitions[path] if item.before != item.after
        )
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:20]
        for (before, after), count in ranked:
            lines.append(f"| {_shown(path, before)}→{_shown(path, after)} | {count} |")
        if not counts:
            lines.append("| — | 0 |")
        lines.append("")
    return _finish(lines)


def _shown(path: str, encoded: str) -> str:
    try:
        value = json.loads(encoded)
    except json.JSONDecodeError:
        value = encoded
    return _safe_value(path, value)


def _shown_text(path: str, encoded: str) -> str:
    return _shown(path, encoded).strip("`")


def _value_list(path: str, values: set[str]) -> str:
    return ", ".join(_shown(path, value) for value in sorted(values)) or "—"


def _numeric(encoded: str) -> float | None:
    try:
        value = json.loads(encoded)
        number = float(value)
    except (TypeError, ValueError, json.JSONDecodeError):
        return None
    return number


def _median(values: list[float], suffix: str = "") -> str:
    return f"{statistics.median(values):.3f}{suffix}" if values else "—"


def _optional_action(value: str) -> str:
    return "—" if value == "<missing>" else _shown("location.action", value)
