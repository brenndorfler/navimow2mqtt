"""Prioritized, refresh-capable and secret-safe token provision."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Protocol

from navimow2mqtt.auth.client import refresh_access_token
from navimow2mqtt.auth.models import OAuthToken
from navimow2mqtt.auth.storage import default_token_path, load_token, save_token
from navimow2mqtt.config import Secret

_LOGGER = logging.getLogger(__name__)


class TokenUnavailableError(RuntimeError):
    """No usable local token source exists."""


class TokenExpiredError(TokenUnavailableError):
    """The stored token is locally and unambiguously expired."""


class TokenRefreshError(TokenUnavailableError):
    """A required refresh failed without exposing secret details."""


class TokenProvider(Protocol):
    """Minimal token lifecycle used by REST and Cloud MQTT adapters."""

    @property
    def token(self) -> Secret: ...

    async def access_token(self) -> str: ...

    async def force_refresh(self, rejected_token: str | None = None) -> str: ...


@dataclass(frozen=True, repr=False)
class ExternalTokenProvider:
    """Provide an environment token without ever persisting it."""

    token: Secret
    refresh_token: Secret | None = None
    source: str = "environment"

    async def access_token(self) -> str:
        _LOGGER.info("token valid")
        return self.token.reveal()

    async def force_refresh(self, rejected_token: str | None = None) -> str:
        _LOGGER.warning("token refresh failed")
        _LOGGER.error("auth_required")
        raise TokenRefreshError("Env-Token kann nicht automatisch erneuert werden")

    def __repr__(self) -> str:
        return (
            "ExternalTokenProvider(token=<redacted>, refresh_token=<redacted>, "
            f"source={self.source!r})"
        )


class FileTokenProvider:
    """Serialize refreshes and atomically replace one private token file."""

    def __init__(
        self,
        path: Path,
        token: OAuthToken,
        session: Any,
        *,
        refresh_margin_seconds: float,
        now: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self._path = path
        self._token = token
        self._session = session
        self._refresh_margin_seconds = refresh_margin_seconds
        self._now = now
        self._lock = asyncio.Lock()

    @property
    def token(self) -> Secret:
        return self._token.access_token

    @property
    def refresh_token(self) -> Secret | None:
        return self._token.refresh_token

    async def access_token(self) -> str:
        async with self._lock:
            self._token = load_token(self._path)
            if token_needs_refresh(
                self._token,
                self._refresh_margin_seconds,
                now=self._now(),
            ):
                return await self._refresh_locked()
            _LOGGER.info("token valid")
            return self._token.access_token.reveal()

    async def force_refresh(self, rejected_token: str | None = None) -> str:
        async with self._lock:
            self._token = load_token(self._path)
            current = self._token.access_token.reveal()
            if rejected_token is not None and current != rejected_token:
                _LOGGER.info("token valid")
                return current
            return await self._refresh_locked()

    async def _refresh_locked(self) -> str:
        _LOGGER.info("token refresh required")
        if self._token.refresh_token is None or self._session is None:
            _LOGGER.warning("token refresh failed")
            _LOGGER.error("auth_required")
            raise TokenRefreshError("Kein verwendbarer Refresh-Token verfügbar")
        current_time = self._now().astimezone(UTC)
        try:
            refreshed = await refresh_access_token(
                self._session,
                self._token,
                now=current_time,
            )
            redirect_uri = self._token.extra.get("redirect_uri")
            save_token(
                self._path,
                refreshed,
                redirect_uri if isinstance(redirect_uri, str) else None,
                force=True,
                obtained_at=current_time,
            )
        except Exception as exc:
            _LOGGER.warning("token refresh failed: error=%s", type(exc).__name__)
            _LOGGER.error("auth_required")
            raise TokenRefreshError("Token konnte nicht erneuert werden") from None
        self._token = refreshed
        _LOGGER.info("token refresh successful")
        return refreshed.access_token.reveal()

    def __repr__(self) -> str:
        return f"FileTokenProvider(path={self._path!r}, token=<redacted>, refresh_token=<redacted>)"


def resolve_token_provider(
    access_token: Secret | None,
    configured_path: Path | None,
    *,
    session: Any = None,
    refresh_margin_seconds: float = 300.0,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> TokenProvider:
    """Resolve environment, explicit file, then the standard file in that order."""
    if access_token is not None:
        return ExternalTokenProvider(access_token)
    path = configured_path if configured_path is not None else default_token_path()
    try:
        token = load_token(path)
    except FileNotFoundError as exc:
        raise TokenUnavailableError("Kein Access-Token verfügbar") from exc
    return FileTokenProvider(
        path,
        token,
        session,
        refresh_margin_seconds=refresh_margin_seconds,
        now=now,
    )


def token_expiry(token: OAuthToken) -> datetime | None:
    """Calculate absolute expiry, preferring expires_at when present."""
    if token.expires_at is not None:
        try:
            return datetime.fromtimestamp(float(token.expires_at), tz=UTC)
        except (OSError, OverflowError, ValueError):
            return None
    if token.expires_in is None:
        return None
    obtained_at = token.extra.get("obtained_at")
    if not isinstance(obtained_at, str):
        return None
    try:
        obtained = datetime.fromisoformat(obtained_at.replace("Z", "+00:00"))
    except ValueError:
        return None
    if obtained.tzinfo is None:
        return None
    try:
        return obtained.astimezone(UTC) + timedelta(seconds=float(token.expires_in))
    except (OverflowError, ValueError):
        return None


def token_remaining_seconds(token: OAuthToken, *, now: datetime | None = None) -> float | None:
    """Return signed remaining lifetime when the file contains sufficient metadata."""
    expiry = token_expiry(token)
    if expiry is None:
        return None
    current = (now or datetime.now(UTC)).astimezone(UTC)
    return (expiry - current).total_seconds()


def token_needs_refresh(token: OAuthToken, margin_seconds: float, *, now: datetime) -> bool:
    """Return true when known remaining lifetime is at or below the safety margin."""
    remaining = token_remaining_seconds(token, now=now)
    return remaining is not None and remaining <= margin_seconds


def _is_expired(token: OAuthToken, *, now: datetime | None = None) -> bool:
    """Backward-compatible exact-expiry check used by existing callers/tests."""
    return token_needs_refresh(token, 0, now=now or datetime.now(UTC))
