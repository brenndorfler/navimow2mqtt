from __future__ import annotations

from typing import Any

import pytest

from navimow2mqtt import __main__ as command
from navimow2mqtt.config import Settings


async def test_check_cloud_uses_only_two_rest_calls(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[str] = []

    class FakeSession:
        async def __aenter__(self) -> FakeSession:
            return self

        async def __aexit__(self, *args: object) -> None:
            calls.append("session_closed")

    class FakeAPI:
        def __init__(self, **kwargs: Any) -> None:
            assert kwargs["token"] == "secret"

        async def async_get_devices(self) -> list[object]:
            calls.append("devices")
            return [object(), object()]

        async def async_get_mqtt_user_info(self) -> dict[str, str]:
            calls.append("mqtt_info")
            return {"mqttHost": "not-printed"}

    monkeypatch.setattr("aiohttp.ClientSession", lambda **kwargs: FakeSession())
    monkeypatch.setattr("mower_sdk.api.MowerAPI", FakeAPI)
    monkeypatch.setattr(
        "navimow2mqtt.mqtt.publisher.LocalMQTTPublisher.connect",
        lambda self: pytest.fail("local MQTT started"),
    )
    monkeypatch.setattr(
        "navimow2mqtt.cloud.real.RealCloudAdapter.connect",
        lambda self: pytest.fail("cloud MQTT started"),
    )
    settings = Settings.from_env({"NAVIMOW_ACCESS_TOKEN": "secret", "MQTT_HOST": "unused"})
    assert await command.check_cloud(settings) == 0
    output = capsys.readouterr().out
    assert output == (
        "Cloudprüfung erfolgreich; 2 Gerät(e) gefunden; MQTT-Verbindungsdaten erhalten.\n"
    )
    assert "not-printed" not in output
    assert calls == ["devices", "mqtt_info", "session_closed"]
