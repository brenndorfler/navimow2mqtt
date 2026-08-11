from __future__ import annotations

import logging
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest

from navimow2mqtt.auth.client import (
    UnknownTokenResponseError,
    build_authorize_url,
    exchange_code,
    parse_token_response,
)


def test_authorize_url_has_only_proven_parameters() -> None:
    url = build_authorize_url("http://127.0.0.1:8765/oauth/callback", "secure-state")
    query = parse_qs(urlparse(url).query)
    assert query == {
        "channel": ["homeassistant"],
        "client_id": ["homeassistant"],
        "redirect_uri": ["http://127.0.0.1:8765/oauth/callback"],
        "state": ["secure-state"],
    }
    assert "scope" not in query
    assert "code_challenge" not in query
    assert "code_challenge_method" not in query


def test_flat_token_response_and_secret_repr() -> None:
    token = parse_token_response(
        {
            "access_token": "access-secret",
            "refresh_token": "refresh-secret",
            "token_type": "Bearer",
            "expires_in": 3600,
            "vendor": "kept",
        }
    )
    assert token.access_token.reveal() == "access-secret"
    assert token.refresh_token is not None
    assert token.refresh_token.reveal() == "refresh-secret"
    assert token.extra == {"vendor": "kept"}
    assert "access-secret" not in repr(token)
    assert "refresh-secret" not in repr(token)


@pytest.mark.parametrize("body", [{"data": {"access_token": "nested"}}, [], None])
def test_unknown_token_response_is_rejected(body: Any) -> None:
    with pytest.raises(UnknownTokenResponseError):
        parse_token_response(body)


class _Response:
    def __init__(self, body: bytes) -> None:
        self._body = body
        self.status = 200
        self.headers = {"Content-Type": "application/json; charset=utf-8"}

    async def __aenter__(self) -> _Response:
        return self

    async def __aexit__(self, *args: object) -> None:
        return None

    async def read(self) -> bytes:
        return self._body


class _Session:
    def __init__(self) -> None:
        self.data: dict[str, str] | None = None
        self.headers: dict[str, str] | None = None

    def post(self, url: str, *, data: dict[str, str], headers: dict[str, str]) -> _Response:
        assert url.startswith("https://")
        self.data = data
        self.headers = headers
        return _Response(b'{"access_token":"returned-secret","refresh_token":"refresh-secret"}')


async def test_token_request_uses_form_data_and_never_logs_secrets(
    caplog: pytest.LogCaptureFixture,
) -> None:
    session = _Session()
    caplog.set_level(logging.DEBUG)
    token = await exchange_code(  # type: ignore[arg-type]
        session, "authorization-secret", "http://127.0.0.1/callback", debug=True
    )
    assert session.data == {
        "grant_type": "authorization_code",
        "code": "authorization-secret",
        "redirect_uri": "http://127.0.0.1/callback",
        "client_id": "homeassistant",
        "client_secret": session.data["client_secret"],
    }
    assert session.headers == {
        "Accept": "application/json",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    assert token.access_token.reveal() == "returned-secret"
    combined = caplog.text
    for secret in (
        "authorization-secret",
        "returned-secret",
        "refresh-secret",
        session.data["client_secret"],
    ):
        assert secret not in combined
