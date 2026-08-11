from __future__ import annotations

import asyncio
from typing import Any

import pytest

from navimow2mqtt import app
from navimow2mqtt.config import Settings


class FailingService:
    async def run(self, stop_event: asyncio.Event) -> None:
        return

    async def stop(self) -> None:
        raise RuntimeError("stop failed")


class Session:
    def __init__(self) -> None:
        self.closed = False

    async def close(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_http_session_closes_even_if_service_shutdown_fails(monkeypatch: Any) -> None:
    session = Session()

    async def build(_settings: Settings) -> tuple[FailingService, Session]:
        return FailingService(), session

    monkeypatch.setattr(app, "build_service", build)
    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "MQTT_HOST": "unused"})
    with pytest.raises(RuntimeError, match="stop failed"):
        await app.run_application(settings, asyncio.Event())
    assert session.closed


async def test_fake_mode_never_constructs_raw_recorder(monkeypatch: Any) -> None:
    monkeypatch.setattr(
        app,
        "RawMQTTRecorder",
        lambda: pytest.fail("RAW recorder constructed in fake mode"),
    )
    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true", "NAVIMOW_RECORD_RAW": "true"})
    service, session = await app.build_service(settings)
    assert service.settings.fake_mode
    assert session is None
