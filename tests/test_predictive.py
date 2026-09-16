from datetime import datetime
from pathlib import Path

import pytest

from navimow2mqtt.predictive import StartHistory, build_model


def _stamp(text: str) -> datetime:
    return datetime.fromisoformat(text)


def test_history_roundtrip_and_two_close_samples_enable_model(tmp_path: Path) -> None:
    path = tmp_path / "start-history.json"
    history = StartHistory(path)
    history.add("device", _stamp("2026-08-10T07:00:00+02:00"), "confirmed", True, "test")
    history.add("device", _stamp("2026-08-11T07:02:00+02:00"), "confirmed", True, "test")
    history.save()
    loaded = StartHistory(path)
    loaded.load()
    model = build_model(loaded, "device", _stamp("2026-08-12T06:00:00+02:00"), 56, 7)
    assert model is not None
    assert model.source == "global"
    assert model.expected_start == "07:01:00"


def test_two_far_apart_samples_do_not_enable_model(tmp_path: Path) -> None:
    history = StartHistory(tmp_path / "history.json")
    history.add("device", _stamp("2026-08-10T07:00:00+02:00"), "confirmed", True, "test")
    history.add("device", _stamp("2026-08-11T08:00:00+02:00"), "confirmed", True, "test")
    assert build_model(history, "device", _stamp("2026-08-12T06:00:00+02:00"), 56, 7) is None


def test_incomplete_start_is_not_used_and_corrupt_file_is_preserved(tmp_path: Path) -> None:
    path = tmp_path / "history.json"
    history = StartHistory(path)
    history.add("device", _stamp("2026-08-10T07:00:00+02:00"), "incomplete", False, "gap")
    assert history.usable("device", _stamp("2026-08-12T06:00:00+02:00"), 56) == []
    path.write_text("not-json")
    with pytest.raises(ValueError):
        history.load()
    assert list(tmp_path.glob("history.json.corrupt-*"))
