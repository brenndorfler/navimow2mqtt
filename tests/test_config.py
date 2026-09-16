from __future__ import annotations

from pathlib import Path

import pytest

from navimow2mqtt.cloud.token import ExternalTokenProvider
from navimow2mqtt.config import ConfigurationError, Settings, load_dotenv


def base_env() -> dict[str, str]:
    return {
        "NAVIMOW_FAKE_MODE": "false",
        "NAVIMOW_ACCESS_TOKEN": "top-secret-token",
        "MQTT_HOST": "broker.local",
        "MQTT_PASSWORD": "mqtt-secret",
    }


def test_real_mode_allows_token_resolution_after_configuration() -> None:
    settings = Settings.from_env({"MQTT_HOST": "broker.local"})
    assert settings.access_token is None
    assert settings.token_file is None


def test_defaults_and_secret_redaction() -> None:
    settings = Settings.from_env(base_env())
    rendered = repr(settings)
    assert settings.api_base_url == "https://navimow-fra.ninebot.com"
    assert settings.mqtt_port == 1883
    assert settings.mqtt_qos == 1
    assert not settings.record_raw
    assert not settings.experimental_location_fields
    assert settings.token_refresh_margin_seconds == 300
    assert "top-secret-token" not in rendered
    assert "mqtt-secret" not in rendered
    assert "<redacted>" in rendered
    provider = ExternalTokenProvider(settings.access_token)  # type: ignore[arg-type]
    assert "top-secret-token" not in repr(provider)


def test_raw_recording_flag() -> None:
    assert Settings.from_env(base_env() | {"NAVIMOW_RECORD_RAW": "true"}).record_raw


def test_experimental_location_flag() -> None:
    settings = Settings.from_env(base_env() | {"NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS": "true"})
    assert settings.experimental_location_fields


def test_token_refresh_margin_is_configurable() -> None:
    settings = Settings.from_env(base_env() | {"NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS": "120.5"})
    assert settings.token_refresh_margin_seconds == 120.5
    with pytest.raises(ConfigurationError, match="mindestens"):
        Settings.from_env(base_env() | {"NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS": "-1"})


def test_watchdog_defaults_and_validation() -> None:
    settings = Settings.from_env(base_env())
    assert settings.watchdog_enabled is True
    assert settings.watchdog_active_seconds == 120
    assert settings.watchdog_idle_seconds == 2700
    assert settings.watchdog_check_interval_seconds == 15
    assert settings.watchdog_cooldown_seconds == 300
    disabled = Settings.from_env(base_env() | {"NAVIMOW_WATCHDOG_ENABLED": "false"})
    assert disabled.watchdog_enabled is False
    with pytest.raises(ConfigurationError, match="kleiner"):
        Settings.from_env(base_env() | {"NAVIMOW_WATCHDOG_ACTIVE_SECONDS": "2700"})
    with pytest.raises(ConfigurationError, match="kleiner"):
        Settings.from_env(base_env() | {"NAVIMOW_WATCHDOG_CHECK_INTERVAL_SECONDS": "120"})


def test_api_base_url_is_overridable_but_requires_https() -> None:
    env = base_env() | {"NAVIMOW_API_BASE_URL": "https://regional.example"}
    assert Settings.from_env(env).api_base_url == "https://regional.example"
    with pytest.raises(ConfigurationError, match="HTTPS"):
        Settings.from_env(env | {"NAVIMOW_API_BASE_URL": "http://unsafe.example"})


def test_dotenv_does_not_override_environment(tmp_path: Path) -> None:
    dotenv = tmp_path / ".env"
    dotenv.write_text("MQTT_HOST=file-host\nMQTT_PASSWORD='file secret'\n", encoding="utf-8")
    result = load_dotenv(dotenv, {"MQTT_HOST": "environment-host"})
    assert result["MQTT_HOST"] == "environment-host"
    assert result["MQTT_PASSWORD"] == "file secret"
