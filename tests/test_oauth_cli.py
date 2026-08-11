from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest

from navimow2mqtt.auth import cli
from navimow2mqtt.auth.client import DeviceValidationError, parse_token_response
from navimow2mqtt.auth.models import CallbackResult
from navimow2mqtt.auth.storage import TokenAlreadyExistsError, load_token, save_token
from navimow2mqtt.config import ConfigurationError


def _args(**overrides: Any) -> argparse.Namespace:
    values = {
        "command": "login",
        "no_browser": True,
        "force": False,
        "debug_oauth": False,
        "allow_unsafe_bind": False,
        "validate": True,
    }
    values.update(overrides)
    return argparse.Namespace(**values)


def test_default_callback_bind_is_localhost() -> None:
    host, port, _, path = cli._auth_settings({"NAVIMOW_TOKEN_FILE": ""}, False)
    assert host == "127.0.0.1"
    assert port == 8765
    assert path == cli.default_token_path()


def test_wildcard_bind_requires_explicit_unsafe_switch() -> None:
    with pytest.raises(ConfigurationError):
        cli._auth_settings({"NAVIMOW_AUTH_HOST": "0.0.0.0"}, False)
    assert cli._auth_settings({"NAVIMOW_AUTH_HOST": "0.0.0.0"}, True)[0] == "0.0.0.0"


async def test_no_browser_flow_validates_then_saves(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    events: list[str] = []

    class FakeCallback:
        def __init__(self, host: str, port: int, state: str) -> None:
            assert host == "127.0.0.1"
            assert port == 8765
            assert state

        async def start(self) -> None:
            events.append("start")

        async def wait(self, wait_seconds: float) -> CallbackResult:
            assert wait_seconds == 300
            return CallbackResult("code-secret")

        async def close(self) -> None:
            events.append("close")

    class FakeSession:
        async def __aenter__(self) -> FakeSession:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

    async def fake_exchange(*args: Any, **kwargs: Any) -> Any:
        events.append("exchange")
        return token

    async def fake_validate(*args: Any, **kwargs: Any) -> int:
        events.append("validate")
        return 2

    token = parse_token_response({"access_token": "secret"})
    monkeypatch.setattr(cli, "CallbackServer", FakeCallback)
    monkeypatch.setattr(cli.aiohttp, "ClientSession", lambda **kwargs: FakeSession())
    monkeypatch.setattr(cli, "exchange_code", fake_exchange)
    monkeypatch.setattr(cli, "validate_devices", fake_validate)
    monkeypatch.setattr(
        cli,
        "save_token",
        lambda *args, **kwargs: events.append("save"),
    )
    monkeypatch.setattr(cli.webbrowser, "open", lambda url: pytest.fail("browser opened"))

    result = await cli.login(_args(), {"NAVIMOW_TOKEN_FILE": str(tmp_path / "token.json")})
    output = capsys.readouterr().out
    assert result == 0
    assert "https://" in output
    assert "Anmeldung erfolgreich; 2 Gerät(e) gefunden." in output
    assert "code-secret" not in output
    assert events == ["start", "close", "exchange", "validate", "save"]


async def test_failed_flow_does_not_create_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "token.json"

    class FailingCallback:
        def __init__(self, *args: object) -> None:
            pass

        async def start(self) -> None:
            pass

        async def wait(self, wait_seconds: float) -> CallbackResult:
            raise RuntimeError("flow failed")

        async def close(self) -> None:
            pass

    monkeypatch.setattr(cli, "CallbackServer", FailingCallback)
    with pytest.raises(RuntimeError, match="flow failed"):
        await cli.login(_args(), {"NAVIMOW_TOKEN_FILE": str(target)})
    assert not target.exists()


async def test_existing_file_fails_before_callback(tmp_path: Path) -> None:
    target = tmp_path / "token.json"
    target.write_text("existing", encoding="utf-8")
    with pytest.raises(TokenAlreadyExistsError):
        await cli.login(_args(), {"NAVIMOW_TOKEN_FILE": str(target)})


async def test_validation_failure_does_not_create_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = tmp_path / "token.json"

    class FakeCallback:
        def __init__(self, *args: object) -> None:
            pass

        async def start(self) -> None:
            pass

        async def wait(self, wait_seconds: float) -> CallbackResult:
            return CallbackResult("code-secret")

        async def close(self) -> None:
            pass

    class FakeSession:
        async def __aenter__(self) -> FakeSession:
            return self

        async def __aexit__(self, *args: object) -> None:
            pass

    async def fake_exchange(*args: Any, **kwargs: Any) -> Any:
        return parse_token_response({"access_token": "secret"})

    async def failed_validation(*args: Any, **kwargs: Any) -> int:
        raise DeviceValidationError("validation failed")

    monkeypatch.setattr(cli, "CallbackServer", FakeCallback)
    monkeypatch.setattr(cli.aiohttp, "ClientSession", lambda **kwargs: FakeSession())
    monkeypatch.setattr(cli, "exchange_code", fake_exchange)
    monkeypatch.setattr(cli, "validate_devices", failed_validation)
    with pytest.raises(DeviceValidationError):
        await cli.login(_args(), {"NAVIMOW_TOKEN_FILE": str(target)})
    assert not target.exists()


def test_show_prints_only_safe_lifecycle_metadata(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "private" / "token.json"
    obtained = datetime(2026, 8, 7, 10, 0, tzinfo=UTC)
    save_token(
        path,
        parse_token_response(
            {
                "access_token": "access-secret",
                "refresh_token": "refresh-secret",
                "expires_in": 3600,
            }
        ),
        "http://127.0.0.1/callback",
        force=False,
        obtained_at=obtained,
    )
    assert (
        cli.show_token(
            {"NAVIMOW_TOKEN_FILE": str(path)},
            now=obtained + timedelta(minutes=30),
        )
        == 0
    )
    output = capsys.readouterr().out
    assert "obtained_at: 2026-08-07T10:00:00Z" in output
    assert "expires_in: 3600" in output
    assert "expires_at: 2026-08-07T11:00:00Z" in output
    assert "remaining_seconds: 1800" in output
    assert "refresh_token_present: ja" in output
    assert "access-secret" not in output
    assert "refresh-secret" not in output


async def test_refresh_command_rotates_file_without_printing_secrets(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    path = tmp_path / "private" / "token.json"
    save_token(
        path,
        parse_token_response(
            {"access_token": "old-access", "refresh_token": "old-refresh", "expires_in": 3600}
        ),
        "http://127.0.0.1/callback",
        force=False,
        obtained_at=datetime(2026, 8, 7, 10, 0, tzinfo=UTC),
    )

    class Response:
        def __init__(self) -> None:
            self.status = 200
            self.headers = {"Content-Type": "application/json"}

        async def __aenter__(self) -> Response:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        async def read(self) -> bytes:
            return json.dumps(
                {
                    "access_token": "new-access",
                    "refresh_token": "new-refresh",
                    "expires_in": 3600,
                }
            ).encode()

    class Session:
        async def __aenter__(self) -> Session:
            return self

        async def __aexit__(self, *args: object) -> None:
            return None

        def post(self, *args: object, **kwargs: object) -> Response:
            return Response()

    monkeypatch.setattr(cli.aiohttp, "ClientSession", lambda **kwargs: Session())
    assert await cli.refresh_token_file({"NAVIMOW_TOKEN_FILE": str(path)}) == 0
    output = capsys.readouterr().out
    assert output == "Token erfolgreich erneuert.\n"
    assert "new-access" not in output
    assert "new-refresh" not in output
    stored = load_token(path)
    assert stored.access_token.reveal() == "new-access"
    assert stored.refresh_token is not None
    assert stored.refresh_token.reveal() == "new-refresh"
