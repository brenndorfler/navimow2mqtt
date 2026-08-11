from __future__ import annotations

import csv
import json
from datetime import UTC, datetime
from pathlib import Path

from navimow2mqtt.export.cli import main
from navimow2mqtt.export.core import CSV_COLUMNS, ExportOptions, export_location_csv


def _write(
    root: Path,
    name: str,
    *,
    timestamp: str,
    device_id: str = "device-1",
    device_name: str = "Mäher Süd",
    payload: object,
) -> None:
    target = root / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(
            {
                "timestamp": timestamp,
                "device": {"id": device_id, "name": device_name},
                "topic": f"/downlink/vehicle/{device_id}/realtimeDate/location",
                "source": "cloud_mqtt",
                "payload": payload,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def _rows(path: Path, delimiter: str = ";") -> list[list[str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle, delimiter=delimiter))


def test_exports_single_object_header_semicolon_utf8_and_all_fields(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "location.csv"
    _write(
        raw,
        "one.json",
        timestamp="2026-08-07T12:00:00.123Z",
        payload={
            "time": 1786108300460,
            "postureX": "0.504",
            "postureY": "-1.151",
            "postureTheta": "-1.678",
            "vehicleState": 4,
            "type": 1,
            "currentMowBoundary": 14,
            "currentMowProgress": 5321,
            "action": -1,
            "subAction": 6,
            "mowingPercentage": 42,
            "subtotalArea": "56.70",
            "mowingWeekArea": 123.4,
        },
    )
    result = export_location_csv(ExportOptions(raw, output))
    rows = _rows(output)

    assert result.files == result.samples == result.devices == 1
    assert rows[0] == list(CSV_COLUMNS)
    assert rows[1][0] == "2026-08-07T12:00:00.123000Z"
    assert rows[1][1]
    assert rows[1][3] == "Mäher Süd"
    assert rows[1][4:7] == ["0.504", "-1.151", "-1.678"]
    assert rows[1][7:] == ["4", "1", "14", "5321", "-1", "6", "42", "56.70", "123.4"]
    assert ";" in output.read_text(encoding="utf-8-sig").splitlines()[0]


def test_location_array_preserves_order_and_include_raw(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "location.csv"
    _write(
        raw,
        "array.json",
        timestamp="2026-08-07T12:00:00Z",
        payload=[{"postureX": 2}, "invalid", {"postureX": 1, "label": "a;b"}],
    )
    result = export_location_csv(ExportOptions(raw, output, include_raw=True))
    rows = _rows(output)

    assert result.samples == 2
    assert rows[0][-1] == "raw_json"
    assert [row[4] for row in rows[1:]] == ["2", "1"]
    assert json.loads(rows[2][-1]) == {"postureX": 1, "label": "a;b"}


def test_filters_sorting_multiple_devices_and_decimal_point(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "location.csv"
    _write(
        raw,
        "late.json",
        timestamp="2026-08-07T12:00:02Z",
        device_id="two",
        device_name="Nord",
        payload={"postureX": 2.5},
    )
    _write(
        raw,
        "early.json",
        timestamp="2026-08-07T12:00:01Z",
        device_id="one",
        device_name="Süd",
        payload={"postureX": 1.5},
    )
    all_result = export_location_csv(ExportOptions(raw, output, delimiter=",", decimal_point=","))
    assert all_result.devices == 2
    assert [row[2] for row in _rows(output, ",")[1:]] == ["one", "two"]
    assert [row[4] for row in _rows(output, ",")[1:]] == ["1,5", "2,5"]

    filtered = export_location_csv(
        ExportOptions(
            raw,
            output,
            device="Nord",
            since=datetime(2026, 8, 7, 12, 0, 2, tzinfo=UTC),
            until=datetime(2026, 8, 7, 12, 0, 2, tzinfo=UTC),
        )
    )
    assert filtered.samples == filtered.devices == 1
    assert _rows(output)[1][2] == "two"


def test_invalid_and_empty_files_are_skipped(tmp_path: Path) -> None:
    raw, output = tmp_path / "raw", tmp_path / "location.csv"
    raw.mkdir()
    (raw / "empty.json").write_text("", encoding="utf-8")
    (raw / "broken.json").write_text("{", encoding="utf-8")
    _write(raw, "empty-array.json", timestamp="2026-08-07T12:00:00Z", payload=[])
    _write(
        raw,
        "non-objects.json",
        timestamp="2026-08-07T12:00:01Z",
        payload=[None, 1, "x"],
    )
    result = export_location_csv(ExportOptions(raw, output))
    assert result.files == result.samples == result.devices == 0
    assert _rows(output) == [list(CSV_COLUMNS)]


def test_cli_summary_and_no_network(monkeypatch: object, tmp_path: Path, capsys: object) -> None:
    raw, output = tmp_path / "raw", tmp_path / "out.csv"
    _write(raw, "one.json", timestamp="2026-08-07T12:00:00Z", payload={"postureX": 1})

    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("Netzwerkzugriff ist im Exporter verboten")

    import socket
    import sys

    monkeypatch.setattr(socket, "socket", forbidden)  # type: ignore[attr-defined]
    monkeypatch.setattr(
        sys,
        "argv",
        ["navimow-export", "--input", str(raw), "--output", str(output)],
    )  # type: ignore[attr-defined]
    main()
    rendered = capsys.readouterr().out  # type: ignore[attr-defined]
    assert "CSV exportiert\nDateien: 1\nSamples: 1\nGeräte: 1" in rendered
    assert f"Ausgabedatei: {output}" in rendered
