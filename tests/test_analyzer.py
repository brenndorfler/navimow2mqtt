from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

from navimow2mqtt.analysis.analyzer import analyze_directory
from navimow2mqtt.model.snapshot import DeviceInfo
from navimow2mqtt.recording.raw import RawMQTTRecorder


async def _run_sync(function: object, *args: object) -> object:
    return function(*args)  # type: ignore[operator]


async def test_analyzer_nested_enums_changes_timeline_and_statistics(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    docs = tmp_path / "docs"
    recorder = RawMQTTRecorder(raw, run_sync=_run_sync)
    device = DeviceInfo("abc", "i210")
    start = datetime(2026, 8, 7, 12, 0, tzinfo=UTC)
    state_topic = "/downlink/vehicle/abc/realtimeDate/state"
    for index, (state, battery) in enumerate(
        (("isDocked", 80), ("isRunning", 79), ("isPaused", 78), ("isRunning", 77))
    ):
        await recorder.record(
            device,
            state_topic,
            {
                "state": state,
                "battery": battery,
                "firmware": "1.2.3",
                "position": {"x": index, "quality": "good"},
            },
            timestamp=start + timedelta(seconds=index),
        )
    await recorder.record(
        device,
        "/downlink/vehicle/abc/realtimeDate/attributes",
        {"workArea": {"id": 7, "enabled": True}},
        timestamp=start + timedelta(seconds=4),
    )
    await recorder.record(
        device,
        "/downlink/vehicle/abc/realtimeDate/event",
        {"kind": "notice"},
        timestamp=start + timedelta(seconds=5),
    )
    await recorder.record(
        device,
        "/downlink/vehicle/abc/realtimeDate/location",
        [
            {
                "postureX": 12.5,
                "postureY": -3,
                "postureTheta": 1.25,
                "mowingPercentage": 40,
                "vehicleState": 2,
            },
            "invalid-sample",
            {"postureX": 13.5, "mowingPercentage": 42, "vehicleState": 3},
        ],
        timestamp=start + timedelta(seconds=6),
    )

    result = analyze_directory(raw, docs)
    payloads = result.payload_document.read_text(encoding="utf-8")
    timeline = result.timeline_document.read_text(encoding="utf-8")
    statistics = result.statistics_document.read_text(encoding="utf-8")

    assert result.files == 7
    assert "`position` | object" in payloads
    assert "`position.x` | integer" in payloads
    assert "Min/Max 0..3" in payloads
    assert 'Werte: "isDocked", "isRunning", "isPaused"' in payloads
    assert "battery` | integer | 4x; ändert sich häufig; Min/Max 77..80" in payloads
    assert "firmware` | string | 4x; nie geändert" in payloads
    assert "workArea` | object | 1x; nur einmal beobachtet" in payloads
    assert "⚠ Unbekannt; Bedeutung nicht belegt." in payloads
    assert "isDocked → isRunning → isPaused → isRunning" in timeline
    assert "| isRunning | isPaused | 1 |" in timeline
    assert "| State | 4 |" in statistics
    assert "| Attributes | 1 |" in statistics
    assert "| Event | 1 |" in statistics
    assert "# Location" in payloads
    assert "`postureX` | number" in payloads
    assert "Min/Max 12.5..13.5" in payloads
    assert "location.vehicle_state_raw" in payloads
    assert "| Location | 1 |" in statistics
    assert "| Location-Payloads | 1 |" in statistics
    assert "| Location-Samples | 2 |" in statistics
    assert "12.5" not in timeline
    assert "| Anzahl Geräte | 1 |" in statistics
    assert "| Anzahl verschiedener Topics | 4 |" in statistics
    assert "| Durchschnittliche Payloadgröße |" in statistics
    assert "| Maximale Payloadgröße |" in statistics


async def test_analyzer_never_copies_secret_values_to_docs(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    docs = tmp_path / "docs"
    recorder = RawMQTTRecorder(raw, run_sync=_run_sync)
    await recorder.record(
        DeviceInfo("abc", "Mower"),
        "/downlink/vehicle/abc/realtimeDate/event",
        {
            "access_token": "access-secret",
            "cookie": "cookie-secret",
            "mqttCredentials": {"password": "mqtt-secret"},
        },
        timestamp=datetime(2026, 8, 7, tzinfo=UTC),
    )
    analyze_directory(raw, docs)
    rendered = "".join(path.read_text(encoding="utf-8") for path in docs.glob("mqtt-*.md"))
    for secret in ("access-secret", "cookie-secret", "mqtt-secret"):
        assert secret not in rendered


async def test_analyzer_redacts_device_identifiers_from_docs(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    docs = tmp_path / "docs"
    recorder = RawMQTTRecorder(raw, run_sync=_run_sync)
    await recorder.record(
        DeviceInfo("private-device-id", "Private mower name"),
        "/downlink/vehicle/private-device-id/realtimeDate/state",
        {
            "device_id": "payload-device-id",
            "serialNumber": "private-serial",
            "state": "isDocked",
        },
        timestamp=datetime(2026, 8, 7, tzinfo=UTC),
    )

    analyze_directory(raw, docs)
    rendered = "".join(path.read_text(encoding="utf-8") for path in docs.glob("mqtt-*.md"))

    for identifier in (
        "private-device-id",
        "Private mower name",
        "payload-device-id",
        "private-serial",
    ):
        assert identifier not in rendered
    assert "<identifier-redacted>" in rendered
    assert "### Gerät 1" in rendered
