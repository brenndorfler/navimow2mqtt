import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

from _pytest.logging import LogCaptureFixture

from navimow2mqtt.cloud.real import RealCloudAdapter
from navimow2mqtt.model.snapshot import DeviceInfo
from navimow2mqtt.predictive import StartHistory


def test_predictive_model_startup_log_formats_all_values(
    tmp_path: Path, caplog: LogCaptureFixture
) -> None:
    history = StartHistory(tmp_path / "start-history.json")
    now = datetime.now(UTC)
    for days in (3, 2, 1):
        history.add("device-1234", now - timedelta(days=days), "confirmed", True, "test")
    adapter = RealCloudAdapter.__new__(RealCloudAdapter)
    adapter._devices = {"device-1234": DeviceInfo("device-1234", "test")}
    adapter._start_history = history
    adapter._predictive_guard_history_days = 56
    adapter._predictive_guard_recent_starts = 7
    adapter._predictive_guard_precheck_minutes = 5
    with caplog.at_level(logging.INFO):
        adapter._log_predictive_startup()
    assert "Predictive start model loaded:" in caplog.text
    assert "confidence=" in caplog.text
    assert "drift_minutes_per_day=" in caplog.text
