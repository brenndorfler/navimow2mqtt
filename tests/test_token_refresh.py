from __future__ import annotations

import asyncio
import json
import logging
import stat
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from mower_sdk.models import MowerCommand

from navimow2mqtt.auth.client import parse_token_response, refresh_access_token
from navimow2mqtt.auth.storage import load_token, save_token
from navimow2mqtt.cloud.rest import CloudAuthenticationError, RestAdapter
from navimow2mqtt.cloud.token import (
    FileTokenProvider,
    token_expiry,
    token_needs_refresh,
)
from navimow2mqtt.config import Secret

NOW = datetime(2026, 8, 7, 12, 0, tzinfo=UTC)


class Response:
    def __init__(self, body: dict[str, Any]) -> None:
        self.body = body
        self.status = 200
        self.headers = {"Content-Type": "application/json"}

    async def __aenter__(self) -> Response:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def read(self) -> bytes:
        await asyncio.sleep(0)
        return json.dumps(self.body).encode()


class Session:
    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self.responses = list(responses)
        self.forms: list[dict[str, str]] = []
        self.headers: list[dict[str, str]] = []

    def post(
        self,
        url: str,
        *,
        data: dict[str, str],
        headers: dict[str, str],
    ) -> Response:
        assert url.startswith("https://")
        self.forms.append(data)
        self.headers.append(headers)
        return Response(self.responses.pop(0))


def token_file(
    path: Path,
    *,
    access: str = "old-access",
    refresh: str | None = "old-refresh",
    obtained_at: datetime = NOW - timedelta(hours=2),
    expires_in: int = 3600,
) -> None:
    document: dict[str, Any] = {
        "access_token": access,
        "expires_in": expires_in,
    }
    if refresh is not None:
        document["refresh_token"] = refresh
    save_token(
        path,
        parse_token_response(document),
        "http://127.0.0.1:8765/oauth/callback",
        force=False,
        obtained_at=obtained_at,
    )


def test_expiry_uses_obtained_at_plus_expires_in_and_prefers_expires_at() -> None:
    calculated = parse_token_response(
        {
            "access_token": "secret",
            "expires_in": 3600,
            "obtained_at": "2026-08-07T10:00:00Z",
        }
    )
    assert token_expiry(calculated) == datetime(2026, 8, 7, 11, 0, tzinfo=UTC)
    preferred = parse_token_response(
        {
            "access_token": "secret",
            "expires_in": 3600,
            "expires_at": NOW.timestamp(),
            "obtained_at": "2020-01-01T00:00:00Z",
        }
    )
    assert token_expiry(preferred) == NOW


def test_refresh_margin_boundary() -> None:
    token = parse_token_response(
        {
            "access_token": "secret",
            "expires_in": 3600,
            "obtained_at": "2026-08-07T11:00:00Z",
        }
    )
    assert token_needs_refresh(token, 300, now=NOW - timedelta(seconds=300))
    assert not token_needs_refresh(token, 299, now=NOW - timedelta(seconds=300))


async def test_valid_token_does_not_refresh(tmp_path: Path) -> None:
    path = tmp_path / "private" / "token.json"
    token_file(path, obtained_at=NOW - timedelta(minutes=10))
    session = Session([])
    provider = FileTokenProvider(
        path,
        load_token(path),
        session,
        refresh_margin_seconds=300,
        now=lambda: NOW,
    )
    assert await provider.access_token() == "old-access"
    assert session.forms == []


async def test_expired_token_refreshes_with_exact_form_and_private_file(tmp_path: Path) -> None:
    path = tmp_path / "private" / "token.json"
    token_file(path)
    session = Session(
        [{"access_token": "new-access", "refresh_token": "new-refresh", "expires_in": 3600}]
    )
    provider = FileTokenProvider(
        path,
        load_token(path),
        session,
        refresh_margin_seconds=300,
        now=lambda: NOW,
    )
    assert await provider.access_token() == "new-access"
    assert session.forms[0] == {
        "grant_type": "refresh_token",
        "refresh_token": "old-refresh",
        "client_id": "homeassistant",
        "client_secret": session.forms[0]["client_secret"],
    }
    assert session.headers == [
        {
            "Accept": "application/json",
            "Content-Type": "application/x-www-form-urlencoded",
        }
    ]
    stored = json.loads(path.read_text(encoding="utf-8"))
    assert stored["access_token"] == "new-access"
    assert stored["refresh_token"] == "new-refresh"
    assert stored["obtained_at"] == "2026-08-07T12:00:00Z"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert stat.S_IMODE(path.parent.stat().st_mode) == 0o700


@pytest.mark.parametrize(
    ("response", "expected_refresh"),
    [
        ({"access_token": "new-access", "expires_in": 3600}, "old-refresh"),
        (
            {
                "access_token": "new-access",
                "refresh_token": "rotated-refresh",
                "expires_in": 3600,
            },
            "rotated-refresh",
        ),
    ],
)
async def test_refresh_token_is_preserved_or_rotated(
    response: dict[str, Any], expected_refresh: str
) -> None:
    session = Session([response])
    old = parse_token_response(
        {"access_token": "old-access", "refresh_token": "old-refresh", "expires_in": 3600}
    )
    refreshed = await refresh_access_token(  # type: ignore[arg-type]
        session, old, now=NOW
    )
    assert refreshed.refresh_token is not None
    assert refreshed.refresh_token.reveal() == expected_refresh
    assert refreshed.extra["obtained_at"] == "2026-08-07T12:00:00Z"


async def test_parallel_refreshes_are_serialized(tmp_path: Path) -> None:
    path = tmp_path / "private" / "token.json"
    token_file(path)
    session = Session([{"access_token": "new-access", "expires_in": 3600}])
    provider = FileTokenProvider(
        path,
        load_token(path),
        session,
        refresh_margin_seconds=300,
        now=lambda: NOW,
    )
    first, second = await asyncio.gather(provider.access_token(), provider.access_token())
    assert first == second == "new-access"
    assert len(session.forms) == 1


async def test_storage_failure_keeps_old_token_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "private" / "token.json"
    token_file(path)
    original = path.read_bytes()
    session = Session([{"access_token": "new-access", "expires_in": 3600}])
    provider = FileTokenProvider(
        path,
        load_token(path),
        session,
        refresh_margin_seconds=300,
        now=lambda: NOW,
    )
    monkeypatch.setattr(
        "navimow2mqtt.auth.storage.os.replace",
        lambda source, target: (_ for _ in ()).throw(OSError("storage failed")),
    )
    with pytest.raises(RuntimeError, match="Token konnte nicht erneuert werden"):
        await provider.access_token()
    assert path.read_bytes() == original


async def test_refresh_logs_never_contain_secrets(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    path = tmp_path / "private" / "token.json"
    token_file(path)
    session = Session(
        [{"access_token": "new-access-secret", "refresh_token": "new-refresh-secret"}]
    )
    provider = FileTokenProvider(
        path,
        load_token(path),
        session,
        refresh_margin_seconds=300,
        now=lambda: NOW,
    )
    caplog.set_level(logging.DEBUG)
    await provider.access_token()
    rendered = caplog.text + repr(provider)
    for secret in (
        "old-access",
        "old-refresh",
        "new-access-secret",
        "new-refresh-secret",
        session.forms[0]["client_secret"],
    ):
        assert secret not in rendered
    assert "token refresh required" in rendered
    assert "token refresh successful" in rendered


class API:
    def __init__(self, failures: int) -> None:
        self.failures = failures
        self.calls = 0
        self.tokens: list[str] = []

    async def async_get_devices(self) -> list[object]:
        self.calls += 1
        if self.calls <= self.failures:
            error = RuntimeError("secret response")
            error.status_code = 401  # type: ignore[attr-defined]
            raise error
        return []

    async def async_get_mqtt_user_info(self) -> dict[str, Any]:
        return {}

    async def async_get_device_status(self, device_id: str) -> Any:
        return None

    async def async_send_command(self, device_id: str, command: MowerCommand) -> dict[str, Any]:
        self.calls += 1
        error = RuntimeError("command response")
        error.status_code = 401  # type: ignore[attr-defined]
        raise error

    def set_token(self, token: str) -> None:
        self.tokens.append(token)


class Provider:
    def __init__(self) -> None:
        self.token = Secret("rejected-access")
        self.refreshes = 0

    async def force_refresh(self, rejected_token: str | None = None) -> str:
        assert rejected_token == "rejected-access"
        self.refreshes += 1
        self.token = Secret("new-access")
        return "new-access"

    async def access_token(self) -> str:
        return self.token.reveal()


async def test_http_401_refreshes_and_retries_exactly_once() -> None:
    api = API(failures=1)
    provider = Provider()
    result = await RestAdapter(api, provider).discover_devices()
    assert result == []
    assert api.calls == 2
    assert api.tokens == ["new-access"]
    assert provider.refreshes == 1


async def test_second_http_401_becomes_auth_required() -> None:
    api = API(failures=2)
    provider = Provider()
    with pytest.raises(CloudAuthenticationError):
        await RestAdapter(api, provider).discover_devices()
    assert api.calls == 2
    assert provider.refreshes == 1


async def test_command_401_is_not_retried_after_preflight_token_check() -> None:
    api = API(failures=0)
    provider = Provider()
    with pytest.raises(RuntimeError):
        await RestAdapter(api, provider).send_command("mower", MowerCommand.PAUSE)
    assert api.calls == 1
    assert api.tokens == ["rejected-access"]
    assert provider.refreshes == 0


async def test_command_sdk_failure_logs_sanitized_traceback_and_propagates_type(
    caplog: pytest.LogCaptureFixture,
) -> None:
    class AttributeFailureAPI(API):
        async def async_send_command(
            self, device_id: str, command: MowerCommand
        ) -> dict[str, Any]:
            self.calls += 1
            self.error_text = "response-secret"
            raise AttributeError(self.error_text)

    api = AttributeFailureAPI(failures=0)
    provider = Provider()
    caplog.set_level("ERROR", logger="navimow2mqtt.cloud.rest")
    with pytest.raises(RuntimeError, match=r"^AttributeError$"):
        await RestAdapter(api, provider).send_command("TEST_DEVICE_001", MowerCommand.START)
    assert api.calls == 1
    assert provider.refreshes == 0
    assert "operation=send_command" in caplog.text
    assert "command=start" in caplog.text
    assert "error_type=AttributeError" in caplog.text
    assert "Traceback" in caplog.text
    assert "response-secret" not in caplog.text
