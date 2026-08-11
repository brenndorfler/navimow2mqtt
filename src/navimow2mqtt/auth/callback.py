"""One-shot localhost OAuth callback server."""

from __future__ import annotations

import asyncio
import hmac
import logging
from dataclasses import dataclass

from aiohttp import web

from .models import CallbackResult

_LOGGER = logging.getLogger(__name__)
CALLBACK_PATH = "/oauth/callback"


class CallbackError(RuntimeError):
    """Base class for safe callback failures."""


class CallbackTimeoutError(CallbackError):
    """No callback arrived within the configured flow timeout."""


class StateMismatchError(CallbackError):
    """The callback state did not exactly match."""


class AuthorizationRejectedError(CallbackError):
    """The authorization server returned an OAuth error."""


class MissingAuthorizationCodeError(CallbackError):
    """The callback contained no authorization code."""


@dataclass
class CallbackServer:
    """Accept exactly one terminal callback and then shut down."""

    host: str
    port: int
    expected_state: str

    def __post_init__(self) -> None:
        self._runner: web.AppRunner | None = None
        self._future: asyncio.Future[CallbackResult] | None = None

    async def start(self) -> None:
        loop = asyncio.get_running_loop()
        self._future = loop.create_future()
        app = web.Application()
        app.router.add_get(CALLBACK_PATH, self._handle)
        self._runner = web.AppRunner(app, access_log=None)
        await self._runner.setup()
        site = web.TCPSite(self._runner, self.host, self.port)
        await site.start()

    async def wait(self, wait_seconds: float) -> CallbackResult:
        if self._future is None:
            raise RuntimeError("Callbackserver wurde nicht gestartet")
        try:
            return await asyncio.wait_for(asyncio.shield(self._future), wait_seconds)
        except TimeoutError as exc:
            raise CallbackTimeoutError("OAuth-Callback hat das Zeitlimit überschritten") from exc

    async def close(self) -> None:
        if self._runner is not None:
            await self._runner.cleanup()
            self._runner = None

    async def _handle(self, request: web.Request) -> web.Response:
        if self._future is None or self._future.done():
            return web.Response(status=409, text="Dieser OAuth-Callback wurde bereits verarbeitet.")
        _LOGGER.debug("OAuth-Callback empfangen; Queryfelder=%s", sorted(request.query.keys()))
        state = request.query.get("state", "")
        if not hmac.compare_digest(state, self.expected_state):
            self._future.set_exception(StateMismatchError("OAuth-State stimmt nicht überein"))
            return web.Response(status=400, text="Ungültiger OAuth-State.")
        if "error" in request.query:
            self._future.set_exception(
                AuthorizationRejectedError("Autorisierung wurde vom Anbieter abgelehnt")
            )
            return web.Response(status=400, text="Autorisierung fehlgeschlagen.")
        code = request.query.get("code", "")
        if not code:
            self._future.set_exception(
                MissingAuthorizationCodeError("Callback enthält keinen Authorization Code")
            )
            return web.Response(status=400, text="Authorization Code fehlt.")
        self._future.set_result(CallbackResult(code=code))
        return web.Response(text="Anmeldung empfangen. Dieses Fenster kann geschlossen werden.")
