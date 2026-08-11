from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any

import pytest

from navimow2mqtt.auth.callback import (
    AuthorizationRejectedError,
    CallbackServer,
    CallbackTimeoutError,
    MissingAuthorizationCodeError,
    StateMismatchError,
)


async def _server() -> CallbackServer:
    server = CallbackServer("127.0.0.1", 8765, "expected")
    server._future = asyncio.get_running_loop().create_future()
    return server


async def _request(server: CallbackServer, query: dict[str, str]) -> Any:
    return await server._handle(SimpleNamespace(query=query))  # type: ignore[arg-type]


async def test_callback_accepts_matching_state_and_code() -> None:
    server = await _server()
    response = await _request(server, {"state": "expected", "code": "secret-code"})
    result = await server.wait(0.1)
    assert response.status == 200
    assert result.code == "secret-code"
    assert "secret-code" not in repr(result)


async def test_callback_rejects_wrong_state() -> None:
    server = await _server()
    response = await _request(server, {"state": "wrong", "code": "secret-code"})
    with pytest.raises(StateMismatchError):
        await server.wait(0.1)
    assert response.status == 400


async def test_callback_reports_provider_error() -> None:
    server = await _server()
    await _request(server, {"state": "expected", "error": "access_denied"})
    with pytest.raises(AuthorizationRejectedError):
        await server.wait(0.1)


async def test_callback_without_code_is_rejected() -> None:
    server = await _server()
    await _request(server, {"state": "expected"})
    with pytest.raises(MissingAuthorizationCodeError):
        await server.wait(0.1)


async def test_callback_timeout() -> None:
    server = await _server()
    with pytest.raises(CallbackTimeoutError):
        await server.wait(0.001)
