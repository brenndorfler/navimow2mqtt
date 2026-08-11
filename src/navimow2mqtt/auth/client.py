"""Experimental Authorization-Code flow and token exchange."""

from __future__ import annotations

import json
import logging
import secrets
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

import aiohttp

from navimow2mqtt.config import Secret

from .callback import CallbackServer
from .models import OAuthToken
from .oauth_config import (
    API_BASE_URL,
    AUTHORIZE_URL,
    CHANNEL,
    CLIENT_ID,
    TOKEN_URL,
    client_secret,
)

_LOGGER = logging.getLogger(__name__)
MAX_TOKEN_RESPONSE_BYTES = 65_536


class TokenEndpointUnavailableError(RuntimeError):
    """The token endpoint could not be reached."""


class TokenRequestRejectedError(RuntimeError):
    """The token endpoint returned a non-success response."""


class UnknownTokenResponseError(RuntimeError):
    """The response is not the currently proven flat token shape."""


class DeviceValidationError(RuntimeError):
    """Read-only device validation failed."""


def build_authorize_url(redirect_uri: str, state: str) -> str:
    """Build the minimal URL evidenced by NavimowHA, with no scope or PKCE."""
    parsed = urlparse(AUTHORIZE_URL)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query.update(
        {
            "client_id": CLIENT_ID,
            "redirect_uri": redirect_uri,
            "state": state,
            "channel": CHANNEL,
        }
    )
    return urlunparse(parsed._replace(query=urlencode(query)))


def parse_token_response(value: Any) -> OAuthToken:
    """Accept only a flat token object until another shape is empirically proven."""
    if not isinstance(value, dict):
        raise UnknownTokenResponseError("Tokenantwort ist kein JSON-Objekt")
    access_token = value.get("access_token")
    if not isinstance(access_token, str) or not access_token:
        raise UnknownTokenResponseError("Tokenantwort enthält kein flaches access_token-Feld")
    refresh = value.get("refresh_token")
    if refresh is not None and not isinstance(refresh, str):
        raise UnknownTokenResponseError("refresh_token besitzt einen unbekannten Typ")
    token_type = value.get("token_type")
    if token_type is not None and not isinstance(token_type, str):
        raise UnknownTokenResponseError("token_type besitzt einen unbekannten Typ")
    expires_in = _optional_number(value, "expires_in")
    expires_at = _optional_number(value, "expires_at")
    known = {"access_token", "refresh_token", "token_type", "expires_in", "expires_at"}
    return OAuthToken(
        access_token=Secret(access_token),
        refresh_token=Secret(refresh) if refresh else None,
        token_type=token_type,
        expires_in=expires_in,
        expires_at=expires_at,
        extra={key: item for key, item in value.items() if key not in known},
    )


def _optional_number(value: dict[str, Any], field: str) -> int | float | None:
    item = value.get(field)
    if item is None:
        return None
    if isinstance(item, bool) or not isinstance(item, (int, float)):
        raise UnknownTokenResponseError(f"{field} besitzt einen unbekannten Typ")
    return item


async def exchange_code(
    session: aiohttp.ClientSession,
    code: str,
    redirect_uri: str,
    *,
    debug: bool,
) -> OAuthToken:
    """Exchange one code using the LocalOAuth2Implementation standard form."""
    form: dict[str, str] = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect_uri,
        "client_id": CLIENT_ID,
        "client_secret": client_secret(),
    }
    return await _request_token(session, form, debug=debug)


async def refresh_access_token(
    session: aiohttp.ClientSession,
    token: OAuthToken,
    *,
    debug: bool = False,
    now: datetime | None = None,
) -> OAuthToken:
    """Refresh using only the form fields evidenced by LocalOAuth2Implementation."""
    if token.refresh_token is None:
        raise TokenRequestRejectedError("Kein Refresh-Token verfügbar")
    form = {
        "grant_type": "refresh_token",
        "refresh_token": token.refresh_token.reveal(),
        "client_id": CLIENT_ID,
        "client_secret": client_secret(),
    }
    refreshed = await _request_token(session, form, debug=debug)
    obtained_at = (now or datetime.now(UTC)).astimezone(UTC)
    return OAuthToken(
        access_token=refreshed.access_token,
        refresh_token=refreshed.refresh_token or token.refresh_token,
        token_type=refreshed.token_type,
        expires_in=refreshed.expires_in,
        expires_at=refreshed.expires_at,
        extra={
            **refreshed.extra,
            "obtained_at": obtained_at.isoformat().replace("+00:00", "Z"),
        },
    )


async def _request_token(
    session: aiohttp.ClientSession,
    form: dict[str, str],
    *,
    debug: bool,
) -> OAuthToken:
    try:
        async with session.post(
            TOKEN_URL,
            data=form,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
            },
        ) as response:
            body = await response.read()
            content_type = response.headers.get("Content-Type", "")
            _LOGGER.info(
                "OAuth-Tokenantwort: HTTP-Status=%d Content-Type=%s",
                response.status,
                content_type.split(";", 1)[0] or "<missing>",
            )
            parsed: Any = None
            if len(body) <= MAX_TOKEN_RESPONSE_BYTES:
                try:
                    parsed = json.loads(body)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    pass
            field_names = sorted(parsed) if isinstance(parsed, dict) else []
            if debug:
                _LOGGER.debug(
                    "OAuth-Tokenmetadaten: Response-Felder=%s Body-Laenge=%d",
                    field_names,
                    len(body),
                )
            if response.status < 200 or response.status >= 300:
                known_errors = [
                    key for key in ("error", "error_description", "code") if key in field_names
                ]
                _LOGGER.error(
                    "Token-Endpunkt lehnte Request ab; bekannte Fehlerfelder=%s (Werte redigiert)",
                    known_errors,
                )
                raise TokenRequestRejectedError(
                    f"Token-Endpunkt lehnte Request ab (HTTP {response.status})"
                )
            if len(body) > MAX_TOKEN_RESPONSE_BYTES:
                raise UnknownTokenResponseError("Tokenantwort überschreitet die Größenbegrenzung")
            return parse_token_response(parsed)
    except (TokenRequestRejectedError, UnknownTokenResponseError):
        raise
    except (aiohttp.ClientError, TimeoutError) as exc:
        raise TokenEndpointUnavailableError("Token-Endpunkt ist nicht erreichbar") from exc


async def validate_devices(session: aiohttp.ClientSession, token: OAuthToken) -> int:
    """Validate only through MowerAPI.async_get_devices()."""
    from mower_sdk.api import MowerAPI

    api = MowerAPI(
        session=session,
        token=token.access_token.reveal(),
        base_url=API_BASE_URL,
    )
    try:
        devices = await api.async_get_devices()
    except Exception as exc:
        raise DeviceValidationError("Gerätevalidierung ist fehlgeschlagen") from exc
    return len(devices)


CallbackFactory = Callable[[str, int, str], CallbackServer]
ExchangeFunction = Callable[[aiohttp.ClientSession, str, str], Awaitable[OAuthToken]]


def new_state() -> str:
    """Create a cryptographically secure OAuth state."""
    return secrets.token_urlsafe(32)
