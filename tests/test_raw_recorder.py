from __future__ import annotations

import json
import stat
from datetime import UTC, datetime
from pathlib import Path

from navimow2mqtt.model.snapshot import DeviceInfo
from navimow2mqtt.recording.raw import RawMQTTRecorder


async def _run_sync(function: object, *args: object) -> object:
    return function(*args)  # type: ignore[operator]


async def test_recorder_filename_rotation_structure_and_secrets(tmp_path: Path) -> None:
    recorder = RawMQTTRecorder(tmp_path, run_sync=_run_sync)
    recorder.add_secret_values(("oauth-secret", "mqtt-user", "mqtt-password"))
    device = DeviceInfo("device-123", "i210")
    topic = "/downlink/vehicle/device-123/realtimeDate/state"
    first = await recorder.record(
        device,
        topic,
        {
            "state": "isDocked",
            "nested": {"battery": 80, "access_token": "must-not-survive"},
            "echo": "Bearer oauth-secret",
            "oauth-secret": "value-behind-secret-key",
            "userName": "mqtt-user",
            "pwdInfo": "mqtt-password",
            "cookie": "session-secret",
        },
        timestamp=datetime(2026, 8, 7, 20, 45, 22, 183000, tzinfo=UTC),
    )
    second = await recorder.record(
        device,
        topic,
        {"state": "isRunning"},
        timestamp=datetime(2026, 8, 8, 0, 0, 0, 1000, tzinfo=UTC),
    )

    assert first.relative_to(tmp_path).as_posix() == "2026-08-07/204522_183_i210_state.json"
    assert second.relative_to(tmp_path).as_posix() == "2026-08-08/000000_001_i210_state.json"
    document = json.loads(first.read_text(encoding="utf-8"))
    assert document == {
        "timestamp": "2026-08-07T20:45:22.183Z",
        "device": {"id": "device-123", "name": "i210"},
        "topic": topic,
        "source": "cloud_mqtt",
        "payload": {
            "state": "isDocked",
            "nested": {"battery": 80, "access_token": "<redacted>"},
            "echo": "Bearer <redacted>",
            "<redacted>": "<redacted>",
            "userName": "<redacted>",
            "pwdInfo": "<redacted>",
            "cookie": "<redacted>",
        },
    }
    rendered = first.read_text(encoding="utf-8")
    for secret in (
        "must-not-survive",
        "oauth-secret",
        "value-behind-secret-key",
        "mqtt-user",
        "mqtt-password",
        "session-secret",
    ):
        assert secret not in rendered
    assert stat.S_IMODE(first.stat().st_mode) == 0o600
    assert stat.S_IMODE(first.parent.stat().st_mode) == 0o700


async def test_recorder_does_not_overwrite_same_millisecond(tmp_path: Path) -> None:
    recorder = RawMQTTRecorder(tmp_path, run_sync=_run_sync)
    timestamp = datetime(2026, 8, 7, 20, 45, 22, 183000, tzinfo=UTC)
    device = DeviceInfo("same", "Mower / Garden")
    topic = "/downlink/vehicle/same/realtimeDate/event"
    first = await recorder.record(device, topic, {"event": 1}, timestamp=timestamp)
    second = await recorder.record(device, topic, {"event": 2}, timestamp=timestamp)
    assert first.name == "204522_183_Mower-Garden_event.json"
    assert second.name == "204522_183_Mower-Garden_event_001.json"
    assert json.loads(first.read_text(encoding="utf-8"))["payload"] == {"event": 1}
    assert json.loads(second.read_text(encoding="utf-8"))["payload"] == {"event": 2}
