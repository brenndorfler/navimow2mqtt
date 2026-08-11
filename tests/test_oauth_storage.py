from __future__ import annotations

import json
import stat
from pathlib import Path

import pytest

from navimow2mqtt.auth.client import parse_token_response
from navimow2mqtt.auth.storage import TokenAlreadyExistsError, save_token


def test_token_storage_is_atomic_private_and_requires_force(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    token = parse_token_response({"access_token": "secret", "refresh_token": "refresh"})
    target = tmp_path / "private" / "token.json"
    replace_calls: list[tuple[Path, Path]] = []
    original_replace = __import__("os").replace

    def tracked_replace(source: Path, destination: Path) -> None:
        replace_calls.append((source, destination))
        original_replace(source, destination)

    monkeypatch.setattr("navimow2mqtt.auth.storage.os.replace", tracked_replace)
    save_token(target, token, "http://127.0.0.1/callback", force=False)

    assert replace_calls and replace_calls[0][1] == target
    assert stat.S_IMODE(target.parent.stat().st_mode) == 0o700
    assert stat.S_IMODE(target.stat().st_mode) == 0o600
    document = json.loads(target.read_text(encoding="utf-8"))
    assert document["source"] == "oauth_browser"
    assert document["access_token"] == "secret"
    assert document["obtained_at"].endswith("Z")
    with pytest.raises(TokenAlreadyExistsError):
        save_token(target, token, "http://127.0.0.1/callback", force=False)
