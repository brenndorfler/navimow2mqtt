"""Command-line interface for experimental browser OAuth."""

from __future__ import annotations

import argparse
import asyncio
import logging
import math
import os
import sys
import webbrowser
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

import aiohttp

from navimow2mqtt.cloud.token import (
    TokenExpiredError,
    resolve_token_provider,
    token_expiry,
    token_remaining_seconds,
)
from navimow2mqtt.config import ConfigurationError, load_dotenv

from .callback import CALLBACK_PATH, CallbackServer
from .client import build_authorize_url, exchange_code, new_state, validate_devices
from .storage import TokenAlreadyExistsError, default_token_path, load_token, save_token

_LOGGER = logging.getLogger(__name__)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="navimow-auth")
    commands = root.add_subparsers(dest="command", required=True)
    login = commands.add_parser("login", help="experimentellen Browser-Login starten")
    login.add_argument("--no-browser", action="store_true")
    login.add_argument("--force", action="store_true")
    login.add_argument("--debug-oauth", action="store_true")
    login.add_argument("--allow-unsafe-bind", action="store_true")
    validation = login.add_mutually_exclusive_group()
    validation.add_argument("--validate", dest="validate", action="store_true", default=True)
    validation.add_argument("--no-validate", dest="validate", action="store_false")
    commands.add_parser("show", help="sichere Tokenmetadaten anzeigen")
    validate = commands.add_parser("validate", help="Tokendatei validieren")
    validation_mode = validate.add_mutually_exclusive_group(required=True)
    validation_mode.add_argument("--offline", action="store_true")
    validation_mode.add_argument("--online", action="store_true")
    commands.add_parser("refresh", help="Refresh-Token explizit verwenden")
    return root


def _auth_settings(env: Mapping[str, str], allow_unsafe: bool) -> tuple[str, int, float, Path]:
    host = env.get("NAVIMOW_AUTH_HOST", "127.0.0.1").strip()
    if host == "0.0.0.0" and not allow_unsafe:
        raise ConfigurationError("NAVIMOW_AUTH_HOST=0.0.0.0 erfordert --allow-unsafe-bind")
    if not host:
        raise ConfigurationError("NAVIMOW_AUTH_HOST darf nicht leer sein")
    try:
        port = int(env.get("NAVIMOW_AUTH_PORT", "8765"))
        timeout = float(env.get("NAVIMOW_AUTH_TIMEOUT_SECONDS", "300"))
    except ValueError as exc:
        raise ConfigurationError("OAuth-Port und Timeout müssen numerisch sein") from exc
    if not 1 <= port <= 65535:
        raise ConfigurationError("NAVIMOW_AUTH_PORT muss zwischen 1 und 65535 liegen")
    if timeout <= 0:
        raise ConfigurationError("NAVIMOW_AUTH_TIMEOUT_SECONDS muss positiv sein")
    return host, port, timeout, _token_path(env)


def _token_path(env: Mapping[str, str]) -> Path:
    configured_path = env.get("NAVIMOW_TOKEN_FILE", "").strip()
    return Path(configured_path).expanduser() if configured_path else default_token_path()


def _refresh_margin(env: Mapping[str, str]) -> float:
    try:
        margin = float(env.get("NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS", "300"))
    except ValueError as exc:
        raise ConfigurationError(
            "NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS muss numerisch sein"
        ) from exc
    if not math.isfinite(margin) or margin < 0:
        raise ConfigurationError("NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS darf nicht negativ sein")
    return margin


async def login(args: argparse.Namespace, env: Mapping[str, str]) -> int:
    """Run one complete flow; persist only after all requested checks pass."""
    host, port, timeout, token_path = _auth_settings(env, args.allow_unsafe_bind)
    if token_path.exists() and not args.force:
        raise TokenAlreadyExistsError("Tokendatei ist bereits vorhanden; --force erforderlich")
    redirect_uri = f"http://{host}:{port}{CALLBACK_PATH}"
    state = new_state()
    authorize_url = build_authorize_url(redirect_uri, state)
    callback = CallbackServer(host, port, state)
    await callback.start()
    try:
        if args.debug_oauth:
            _LOGGER.debug("Authorize-URL=%s", authorize_url)
            _LOGGER.debug("Redirect-URI=%s", redirect_uri)
        if args.no_browser:
            print(authorize_url)
        else:
            try:
                opened = webbrowser.open(authorize_url)
            except Exception as exc:
                raise RuntimeError("Browser konnte nicht geöffnet werden") from exc
            if not opened:
                raise RuntimeError("Browser konnte nicht geöffnet werden")
        result = await callback.wait(timeout)
    finally:
        await callback.close()

    client_timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(timeout=client_timeout) as session:
        token = await exchange_code(
            session,
            result.code,
            redirect_uri,
            debug=args.debug_oauth,
        )
        device_count: int | None = None
        if args.validate:
            device_count = await validate_devices(session, token)
    save_token(token_path, token, redirect_uri, force=args.force)
    if device_count is not None:
        print(f"Anmeldung erfolgreich; {device_count} Gerät(e) gefunden.")
    else:
        print("Anmeldung erfolgreich.")
    return 0


def show_token(env: Mapping[str, str], *, now: datetime | None = None) -> int:
    """Print lifecycle metadata but never token values."""
    token = load_token(_token_path(env))
    current = (now or datetime.now(UTC)).astimezone(UTC)
    obtained_at = token.extra.get("obtained_at")
    expiry = token_expiry(token)
    remaining = token_remaining_seconds(token, now=current)
    print(f"obtained_at: {obtained_at if isinstance(obtained_at, str) else 'unbekannt'}")
    print(f"expires_in: {token.expires_in if token.expires_in is not None else 'unbekannt'}")
    print(
        "expires_at: "
        + (expiry.isoformat().replace("+00:00", "Z") if expiry is not None else "unbekannt")
    )
    print("remaining_seconds: " + (str(int(remaining)) if remaining is not None else "unbekannt"))
    print(f"refresh_token_present: {'ja' if token.refresh_token is not None else 'nein'}")
    return 0


async def validate_token(args: argparse.Namespace, env: Mapping[str, str]) -> int:
    """Validate file structure offline or perform the one proven online read call."""
    path = _token_path(env)
    token = load_token(path)
    if args.offline:
        remaining = token_remaining_seconds(token)
        if remaining is not None and remaining <= 0:
            raise TokenExpiredError("Access-Token ist lokal abgelaufen")
        print("Offline-Validierung erfolgreich.")
        return 0
    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        provider = resolve_token_provider(
            None,
            path,
            session=session,
            refresh_margin_seconds=_refresh_margin(env),
        )
        await provider.access_token()
        current = load_token(path)
        count = await validate_devices(session, current)
    print(f"Online-Validierung erfolgreich; {count} Gerät(e) gefunden.")
    return 0


async def refresh_token_file(env: Mapping[str, str]) -> int:
    """Force one serialized refresh and persist it in the selected token file."""
    path = _token_path(env)
    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        provider = resolve_token_provider(
            None,
            path,
            session=session,
            refresh_margin_seconds=_refresh_margin(env),
        )
        await provider.force_refresh()
    print("Token erfolgreich erneuert.")
    return 0


async def _run(argv: list[str], environ: Mapping[str, str] | None = None) -> int:
    args = parser().parse_args(argv)
    env = dict(environ or load_dotenv(Path(".env"), os.environ))
    logging.basicConfig(
        level=logging.DEBUG if getattr(args, "debug_oauth", False) else logging.INFO,
        format="%(levelname)s %(name)s %(message)s",
    )
    if args.command == "login":
        return await login(args, env)
    if args.command == "show":
        return show_token(env)
    if args.command == "validate":
        return await validate_token(args, env)
    if args.command == "refresh":
        return await refresh_token_file(env)
    raise AssertionError("unbekannter Befehl")


def main() -> None:
    try:
        raise SystemExit(asyncio.run(_run(sys.argv[1:])))
    except (ConfigurationError, RuntimeError, OSError) as exc:
        raise SystemExit(f"navimow-auth: {exc}") from None
