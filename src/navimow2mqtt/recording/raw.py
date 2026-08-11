"""Safe, optional persistence of observed cloud MQTT JSON payloads."""

from __future__ import annotations

import asyncio
import json
import os
import re
from collections.abc import Awaitable, Callable, Iterable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

from navimow2mqtt.model.snapshot import DeviceInfo

DEFAULT_RAW_MQTT_DIR = Path("data/raw-mqtt")
REDACTED = "<redacted>"
_UNSAFE_FILENAME = re.compile(r"[^A-Za-z0-9._-]+")
_SECRET_KEY_MARKERS = (
    "accesstoken",
    "refreshtoken",
    "token",
    "authorization",
    "clientsecret",
    "password",
    "passwd",
    "pwdinfo",
    "credential",
    "cookie",
    "username",
    "mqttuser",
)


def _safe_filename_part(value: str, fallback: str) -> str:
    result = _UNSAFE_FILENAME.sub("-", value.strip()).strip("-.")
    return (result or fallback)[:80]


def _secret_key(value: object) -> bool:
    normalized = re.sub(r"[^a-z0-9]", "", str(value).lower())
    return any(marker in normalized for marker in _SECRET_KEY_MARKERS)


def _sanitize_text(value: str, secret_values: frozenset[str]) -> str:
    result = value
    for secret in sorted(secret_values, key=len, reverse=True):
        if result == secret:
            return REDACTED
        if len(secret) >= 8:
            result = result.replace(secret, REDACTED)
    return result


def sanitize_payload(value: Any, secret_values: frozenset[str] = frozenset()) -> Any:
    """Recursively redact credential-shaped keys and known secret values."""
    if isinstance(value, Mapping):
        sanitized: dict[str, Any] = {}
        for key, item in value.items():
            original_key = str(key)
            safe_key = _sanitize_text(original_key, secret_values)
            sanitized[safe_key] = (
                REDACTED
                if _secret_key(original_key) or safe_key != original_key
                else sanitize_payload(item, secret_values)
            )
        return sanitized
    if isinstance(value, list):
        return [sanitize_payload(item, secret_values) for item in value]
    if isinstance(value, str):
        return _sanitize_text(value, secret_values)
    return value


class RawMQTTRecorder:
    """Write one private JSON file per accepted cloud MQTT message."""

    def __init__(
        self,
        root: Path = DEFAULT_RAW_MQTT_DIR,
        *,
        run_sync: Callable[..., Awaitable[Any]] = asyncio.to_thread,
    ) -> None:
        self._root = root
        self._run_sync = run_sync
        self._secret_values: frozenset[str] = frozenset()
        self._write_lock = asyncio.Lock()

    def add_secret_values(self, values: Iterable[object]) -> None:
        """Add exact runtime credentials without exposing them in repr or logs."""
        additions = {value for item in values if (value := str(item or ""))}
        self._secret_values = self._secret_values | additions

    def __repr__(self) -> str:
        return f"RawMQTTRecorder(root={self._root!r}, secrets=<redacted>)"

    async def record(
        self,
        device: DeviceInfo,
        topic: str,
        payload: Mapping[str, Any] | list[Any],
        *,
        timestamp: datetime | None = None,
    ) -> Path:
        """Persist a sanitized observation using its UTC reception date for rotation."""
        received = (timestamp or datetime.now(UTC)).astimezone(UTC)
        document = {
            "timestamp": received.isoformat(timespec="milliseconds").replace("+00:00", "Z"),
            "device": {
                "id": _sanitize_text(device.device_id, self._secret_values),
                "name": _sanitize_text(device.name, self._secret_values),
            },
            "topic": _sanitize_text(topic, self._secret_values),
            "source": "cloud_mqtt",
            "payload": sanitize_payload(payload, self._secret_values),
        }
        channel = topic.rstrip("/").rsplit("/", 1)[-1]
        stem = "_".join(
            (
                received.strftime("%H%M%S_%f")[:10],
                _safe_filename_part(_sanitize_text(device.name, self._secret_values), "device"),
                _safe_filename_part(channel, "topic"),
            )
        )
        async with self._write_lock:
            return cast(
                Path,
                await self._run_sync(
                    self._write,
                    received.strftime("%Y-%m-%d"),
                    stem,
                    document,
                ),
            )

    def _write(self, day: str, stem: str, document: dict[str, Any]) -> Path:
        _reject_symlinks(self._root)
        self._root.mkdir(mode=0o700, parents=True, exist_ok=True)
        _reject_symlinks(self._root)
        os.chmod(self._root, 0o700)
        directory = self._root / day
        _reject_symlinks(directory)
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        _reject_symlinks(directory)
        os.chmod(directory, 0o700)
        payload = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
        for collision in range(10_000):
            suffix = "" if collision == 0 else f"_{collision:03d}"
            target = directory / f"{stem}{suffix}.json"
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
            if hasattr(os, "O_NOFOLLOW"):
                flags |= os.O_NOFOLLOW
            try:
                descriptor = os.open(target, flags, 0o600)
            except FileExistsError:
                continue
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(payload)
            return target
        raise RuntimeError("Zu viele RAW-MQTT-Dateinamenskollisionen")


def _reject_symlinks(path: Path) -> None:
    current = path
    while True:
        if current.is_symlink():
            raise RuntimeError("RAW-MQTT-Pfad darf keine Symlinks enthalten")
        if current == current.parent:
            return
        current = current.parent
