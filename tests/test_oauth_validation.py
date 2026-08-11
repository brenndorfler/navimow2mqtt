from __future__ import annotations

from typing import Any

import pytest

from navimow2mqtt.auth.client import parse_token_response, validate_devices


async def test_online_validation_uses_only_async_get_devices(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []

    class FakeAPI:
        def __init__(self, **kwargs: Any) -> None:
            assert kwargs["base_url"].startswith("https://navimow-fra")
            assert kwargs["token"] == "secret"

        async def async_get_devices(self) -> list[object]:
            calls.append("async_get_devices")
            return [object(), object(), object()]

    monkeypatch.setattr("mower_sdk.api.MowerAPI", FakeAPI)
    token = parse_token_response({"access_token": "secret"})
    assert await validate_devices(object(), token) == 3  # type: ignore[arg-type]
    assert calls == ["async_get_devices"]
