from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from navimow2mqtt import app
from navimow2mqtt.auth.client import parse_token_response
from navimow2mqtt.auth.storage import UnsafeTokenPathError, save_token
from navimow2mqtt.cloud.token import (
    TokenRefreshError,
    TokenUnavailableError,
    resolve_token_provider,
)
from navimow2mqtt.config import Secret, Settings


class _Publisher:
    def __init__(self) -> None:
        self.statuses: list[str] = []

    async def connect(self) -> None:
        return

    async def publish_bridge_status(self, status: str) -> None:
        self.statuses.append(status)

    async def disconnect(self) -> None:
        return


def _save(path: Path, value: str, **fields: object) -> None:
    save_token(
        path,
        parse_token_response({"access_token": value, **fields}),
        "http://127.0.0.1:8765/oauth/callback",
        force=False,
    )


async def test_environment_token_has_priority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configured = tmp_path / "must-not-be-read.json"
    monkeypatch.setattr(
        "navimow2mqtt.cloud.token.load_token",
        lambda path: pytest.fail("token file was read"),
    )
    provider = resolve_token_provider(Secret("environment-secret"), configured)
    assert await provider.access_token() == "environment-secret"


async def test_configured_file_has_priority_over_default(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    configured = tmp_path / "configured" / "token.json"
    default = tmp_path / "default" / "token.json"
    _save(configured, "configured-secret")
    _save(default, "default-secret")
    monkeypatch.setattr("navimow2mqtt.cloud.token.default_token_path", lambda: default)
    provider = resolve_token_provider(None, configured)
    assert await provider.access_token() == "configured-secret"


async def test_standard_token_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    standard = tmp_path / ".config" / "navimow2mqtt" / "token.json"
    _save(standard, "standard-secret")
    monkeypatch.setattr("navimow2mqtt.cloud.token.default_token_path", lambda: standard)
    provider = resolve_token_provider(None, None)
    assert await provider.access_token() == "standard-secret"


async def test_fake_mode_does_not_read_any_token_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    settings = Settings.from_env({"NAVIMOW_FAKE_MODE": "true"})
    monkeypatch.setattr(
        app,
        "resolve_token_provider",
        lambda *args: pytest.fail("token resolution was called"),
    )
    service, session = await app.build_service(settings)
    assert service.settings.fake_mode
    assert session is None


def test_insecure_file_permissions_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "token.json"
    path.write_text('{"access_token":"secret"}', encoding="utf-8")
    path.chmod(0o644)
    with pytest.raises(UnsafeTokenPathError):
        resolve_token_provider(None, path)


def test_symbolic_link_is_rejected(tmp_path: Path) -> None:
    actual = tmp_path / "actual.json"
    actual.write_text('{"access_token":"secret"}', encoding="utf-8")
    actual.chmod(0o600)
    linked = tmp_path / "linked.json"
    linked.symlink_to(actual)
    with pytest.raises(UnsafeTokenPathError):
        resolve_token_provider(None, linked)


def test_missing_token_is_auth_required(tmp_path: Path) -> None:
    with pytest.raises(TokenUnavailableError) as caught:
        resolve_token_provider(None, tmp_path / "missing.json")
    assert "secret" not in str(caught.value)


async def test_locally_expired_token_without_refresh_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "private" / "token.json"
    expired = (datetime.now(UTC) - timedelta(minutes=1)).timestamp()
    _save(path, "expired-secret", expires_at=expired)
    provider = resolve_token_provider(None, path)
    with pytest.raises(TokenRefreshError) as caught:
        await provider.access_token()
    assert "expired-secret" not in str(caught.value)


@pytest.mark.parametrize("expired", [False, True])
async def test_missing_or_expired_token_publishes_auth_required(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, expired: bool
) -> None:
    path = tmp_path / "private" / "token.json"
    if expired:
        _save(
            path,
            "expired-secret",
            expires_at=(datetime.now(UTC) - timedelta(minutes=1)).timestamp(),
        )
    publisher = _Publisher()
    monkeypatch.setattr(app, "LocalMQTTPublisher", lambda settings: publisher)
    settings = Settings.from_env(
        {
            "MQTT_HOST": "unused",
            "NAVIMOW_TOKEN_FILE": str(path),
            "NAVIMOW_MQTT_INITIAL_WAIT_SECONDS": "0",
        }
    )
    service, session = await app.build_service(settings)
    assert session is None
    await service.start()
    assert publisher.statuses == ["starting", "auth_required"]


async def test_refresh_token_is_preserved_but_not_used(tmp_path: Path) -> None:
    path = tmp_path / "private" / "token.json"
    _save(path, "access-secret", refresh_token="refresh-secret")
    provider = resolve_token_provider(None, path)
    assert provider.refresh_token is not None
    assert provider.refresh_token.reveal() == "refresh-secret"
    assert await provider.access_token() == "access-secret"


def test_token_secrets_never_enter_logs_or_repr(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    path = tmp_path / "private" / "token.json"
    _save(path, "access-secret", refresh_token="refresh-secret")
    caplog.set_level(logging.DEBUG)
    provider = resolve_token_provider(None, path)
    logging.getLogger("test").debug("provider=%r", provider)
    rendered = caplog.text + repr(provider)
    assert "access-secret" not in rendered
    assert "refresh-secret" not in rendered
