from __future__ import annotations

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from navimow2mqtt.discovery import cli
from navimow2mqtt.discovery.core import DiscoveryOptions, discover

START = datetime(2026, 8, 7, 12, tzinfo=UTC)
DEVICE = "SERIAL-DEVICE-1234"


def _record(
    root: Path,
    index: int,
    channel: str,
    payload: Any,
    *,
    seconds: float,
    device_id: str = DEVICE,
    device_name: str = "i210",
    topic: str | None = None,
) -> None:
    path = root / "2026-08-07" / f"{index:03d}_{channel}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    document = {
        "timestamp": (START + timedelta(seconds=seconds)).isoformat().replace("+00:00", "Z"),
        "device": {"id": device_id, "name": device_name},
        "topic": topic or f"/downlink/vehicle/{device_id}/realtimeDate/{channel}",
        "source": "cloud_mqtt",
        "payload": payload,
    }
    path.write_text(json.dumps(document), encoding="utf-8")


def _corpus(root: Path) -> None:
    _record(root, 1, "state", {"state": "isDocked", "battery": 80}, seconds=0)
    _record(
        root,
        2,
        "attributes",
        {"firmware": {"version": "1.2.3"}, "serialNumber": "private-serial"},
        seconds=2,
    )
    _record(root, 3, "state", {"state": "isRunning", "battery": 79}, seconds=10)
    _record(
        root,
        4,
        "event",
        {"eventType": "alarm", "error": {"code": 7}, "password": "secret-password"},
        seconds=11,
    )
    for index, (seconds, vehicle_state, x) in enumerate(
        ((13, 4, "0.1"), (14, 4, "0.2"), (15, 6, "0.3")), 5
    ):
        _record(
            root,
            index,
            "location",
            {"vehicleState": vehicle_state, "type": 1, "postureX": x},
            seconds=seconds,
        )
    _record(root, 8, "state", {"state": "isDocked", "battery": 78}, seconds=20)
    _record(
        root,
        9,
        "future",
        {"mystery": {"mode": "new"}, "device_id": DEVICE},
        seconds=30,
        topic=f"/downlink/vehicle/{DEVICE}/realtimeDate/future",
    )
    _record(
        root,
        10,
        "location",
        {"vehicleState": 9, "type": 2, "postureX": "0.4"},
        seconds=40,
    )


def _run(tmp_path: Path, **overrides: Any) -> tuple[Path, Any]:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    _corpus(raw)
    options = DiscoveryOptions(input_dir=raw, output_dir=output, **overrides)
    return output, discover(options)


def test_inventory_nested_fields_redaction_and_masked_devices(tmp_path: Path) -> None:
    output, result = _run(tmp_path)
    inventory = (output / "discovery-field-inventory.md").read_text(encoding="utf-8")
    assert result.files == 10
    assert "`attributes.firmware.version`" in inventory
    assert "`event.error.code`" in inventory
    assert "Vorkommen" in inventory and "Fehlend" in inventory
    assert "private-serial" not in inventory
    assert DEVICE not in "".join(path.read_text(encoding="utf-8") for path in result.reports)
    assert "device-" in (output / "discovery-enums.md").read_text(encoding="utf-8")


def test_enum_detection_excludes_continuous_measurements(tmp_path: Path) -> None:
    output, result = _run(tmp_path)
    enums = (output / "discovery-enums.md").read_text(encoding="utf-8")
    assert result.enum_candidates >= 2
    assert "`location.vehicleState`" in enums
    assert "`location.type`" in enums
    assert "`location.postureX`" not in enums
    assert "`state.state`" in enums


def test_new_field_classification_and_dynamics(tmp_path: Path) -> None:
    output, _ = _run(tmp_path)
    fields = (output / "discovery-new-fields.md").read_text(encoding="utf-8")
    dynamics = (output / "discovery-dynamics.md").read_text(encoding="utf-8")
    assert "`location.vehicleState` | bereits normalisiert" in fields
    assert "`future.mystery.mode` | neu/unbekannt" in fields
    assert "`attributes.firmware.version` | neu/unbekannt" in fields
    assert "Änderungsrate" in dynamics
    assert "`location.postureX` | kontinuierlich" in dynamics
    assert "`location.type` | selten geändert" in dynamics


def test_correlation_window_includes_near_and_excludes_far_values(tmp_path: Path) -> None:
    output, _ = _run(tmp_path, correlation_window_seconds=5)
    correlations = (output / "discovery-correlations.md").read_text(encoding="utf-8")
    assert "`location.vehicleState`" in correlations
    assert "`4`" in correlations
    assert "`9`" not in correlations


def test_event_and_attributes_reports_are_observational(tmp_path: Path) -> None:
    output, _ = _run(tmp_path)
    events = (output / "discovery-events.md").read_text(encoding="utf-8")
    attributes = (output / "discovery-attributes.md").read_text(encoding="utf-8")
    assert "event.error.code" not in events  # Event table uses relative field paths.
    assert "`error.code`" in events
    assert "vor: `isRunning`" in events
    assert "secret-password" not in events
    assert "`attributes.firmware.version`" in attributes
    assert "Bedeutung unbestätigt" in attributes


def test_unknown_topic_report_masks_topic_and_lists_fields(tmp_path: Path) -> None:
    output, result = _run(tmp_path)
    topics = (output / "discovery-topics.md").read_text(encoding="utf-8")
    assert result.unknown_topics == 1
    assert "/realtimeDate/future" in topics
    assert "`mystery.mode`" in topics
    assert DEVICE not in topics


def test_unknown_topic_redacts_credential_query_values(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    _record(
        raw,
        1,
        "future",
        {"value": 1},
        seconds=0,
        topic=f"/custom/{DEVICE}/future?access_token=topic-secret&mode=one",
    )
    discover(DiscoveryOptions(input_dir=raw, output_dir=output))
    report = (output / "discovery-topics.md").read_text(encoding="utf-8")
    assert "topic-secret" not in report
    assert "<redacted>" in report


def test_time_and_device_filters(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    _corpus(raw)
    _record(
        raw,
        20,
        "state",
        {"state": "isDocked"},
        seconds=12,
        device_id="other-device",
        device_name="other",
    )
    filtered = discover(
        DiscoveryOptions(
            input_dir=raw,
            output_dir=output,
            device="i210",
            since=START + timedelta(seconds=10),
            until=START + timedelta(seconds=15),
        )
    )
    assert filtered.files == 5
    assert "other-device" not in "".join(
        path.read_text(encoding="utf-8") for path in filtered.reports
    )


def test_deterministic_sorting_and_output(tmp_path: Path) -> None:
    output, _ = _run(tmp_path)
    first = {path.name: path.read_bytes() for path in output.glob("discovery-*.md")}
    discover(DiscoveryOptions(input_dir=tmp_path / "raw", output_dir=output))
    second = {path.name: path.read_bytes() for path in output.glob("discovery-*.md")}
    assert first == second
    inventory = first["discovery-field-inventory.md"].decode()
    assert inventory.index("## attributes") < inventory.index("## event")


def test_summary_cli_is_offline(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    _corpus(raw)
    monkeypatch.setattr(
        "socket.socket", lambda *args, **kwargs: pytest.fail("network access attempted")
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "navimow-discover",
            "--input",
            str(raw),
            "--output",
            str(output),
            "--summary",
        ],
    )
    cli.main()
    summary = capsys.readouterr().out
    assert "Dateien: 10" in summary
    assert "state=3" in summary
    assert "unknown=1" in summary
    assert "Enum-Kandidaten:" in summary


def test_include_device_ids_marks_local_reports(tmp_path: Path) -> None:
    output, _ = _run(tmp_path, include_device_ids=True)
    topics = (output / "discovery-topics.md").read_text(encoding="utf-8")
    assert DEVICE in topics
    assert "include_device_ids=true" in topics
    assert "nicht zur" in topics and "Veröffentlichung geeignet" in topics


def test_sequence_counts_probabilities_and_time_differences(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    for index, (seconds, state) in enumerate(
        ((0, "isDocked"), (2, "isDocked"), (5, "isRunning"), (9, "isDocking")), 1
    ):
        _record(raw, index, "state", {"state": state}, seconds=seconds)
    discover(DiscoveryOptions(input_dir=raw, output_dir=output))
    report = (output / "discovery-sequences.md").read_text(encoding="utf-8")
    assert '| `"isDocked"` | `"isDocked"` | 1 | 0.500 | 2.000 s |' in report
    assert '`"isDocked" → "isRunning" → "isDocking"` | 1' in report


def test_sequence_analysis_keeps_devices_separate(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    _record(raw, 1, "state", {"state": "A"}, seconds=0, device_id="first")
    _record(raw, 2, "state", {"state": "B"}, seconds=1, device_id="first")
    _record(raw, 3, "state", {"state": "C"}, seconds=2, device_id="second")
    _record(raw, 4, "state", {"state": "D"}, seconds=3, device_id="second")
    discover(DiscoveryOptions(input_dir=raw, output_dir=output))
    report = (output / "discovery-transition-summary.md").read_text(encoding="utf-8")
    sequences = (output / "discovery-sequences.md").read_text(encoding="utf-8")
    assert '| `"A"` | `"B"` | 1 |' in sequences
    assert '| `"C"` | `"D"` | 1 |' in sequences
    assert '| `"B"` | `"C"` |' not in sequences
    assert "Geräte: 2" in report


def test_boundary_changes_include_nearby_field_changes(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    _record(
        raw,
        1,
        "location",
        {
            "currentMowBoundary": 14,
            "currentMowProgress": 100,
            "mowingPercentage": 50,
            "action": 5,
            "subtotalArea": "10.0",
        },
        seconds=0,
    )
    _record(
        raw,
        2,
        "location",
        {
            "currentMowBoundary": 17,
            "currentMowProgress": 5,
            "mowingPercentage": 2,
            "action": -1,
            "subtotalArea": "0.5",
        },
        seconds=2,
    )
    discover(DiscoveryOptions(input_dir=raw, output_dir=output))
    report = (output / "discovery-sequences.md").read_text(encoding="utf-8")
    assert "`14`→`17`" in report
    assert "`location.action` 5→-1" in report
    assert "`location.currentMowProgress` 100→5" in report
    assert "`location.mowingPercentage` 50→2" in report
    assert '`location.subtotalArea` "10.0"→"0.5"' in report


def test_map_work_position_byte_analysis(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "docs"
    first = bytearray(64)
    second = bytearray(first)
    second[5] = 255
    _record(raw, 1, "location", {"mapWorkPosition": first.hex()}, seconds=0)
    _record(raw, 2, "location", {"mapWorkPosition": second.hex()}, seconds=1)
    discover(DiscoveryOptions(input_dir=raw, output_dir=output))
    report = (output / "discovery-sequences.md").read_text(encoding="utf-8")
    assert "Gültige 128-Hexzeichen-Werte: 2/2" in report
    assert "| 0 | 1 | 0 | 0.000 | konstant |" in report
    assert "| 5 | 1 | 1 | 1.000 | häufig geändert |" in report


def test_sequence_reports_are_deterministic(tmp_path: Path) -> None:
    output, _ = _run(tmp_path)
    names = (
        "discovery-sequences.md",
        "discovery-anomalies.md",
        "discovery-transition-summary.md",
    )
    first = {name: (output / name).read_bytes() for name in names}
    discover(DiscoveryOptions(input_dir=tmp_path / "raw", output_dir=output))
    assert first == {name: (output / name).read_bytes() for name in names}
