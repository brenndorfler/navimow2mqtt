"""Thin read-only facade over the upstream MowerAPI."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any, Protocol, TypeVar

T = TypeVar("T")
_LOGGER = logging.getLogger(__name__)


class MowerAPIProtocol(Protocol):
    async def async_get_devices(self) -> list[Any]: ...
    async def async_get_mqtt_user_info(self) -> dict[str, Any]: ...
    async def async_get_device_status(self, device_id: str) -> Any: ...
    def set_token(self, token: str) -> None: ...


class CloudAuthenticationError(RuntimeError):
    """The externally supplied token was rejected or is unavailable."""


class RestAdapter:
    """Expose only upstream-backed read operations."""

    def __init__(self, api: MowerAPIProtocol, token_provider: Any | None = None) -> None:
        self._api = api
        self._token_provider = token_provider

    async def discover_devices(self) -> list[Any]:
        return await self._call(self._api.async_get_devices)

    async def mqtt_user_info(self) -> dict[str, Any]:
        return await self._call(self._api.async_get_mqtt_user_info)

    async def device_status(self, device_id: str) -> Any:
        return await self._call(lambda: self._api.async_get_device_status(device_id))

    def update_token(self, token: str) -> None:
        self._api.set_token(token)

    async def _call(self, operation: Callable[[], Awaitable[T]]) -> T:
        request_token = (
            self._token_provider.token.reveal() if self._token_provider is not None else None
        )
        try:
            return await operation()
        except Exception as exc:
            if not _is_auth_failure(exc):
                raise
        if self._token_provider is None:
            _LOGGER.error("auth_required")
            raise CloudAuthenticationError("Access-Token wurde abgelehnt") from None
        try:
            token = await self._token_provider.force_refresh(request_token)
            self._api.set_token(token)
        except Exception:
            raise CloudAuthenticationError("Access-Token konnte nicht erneuert werden") from None
        try:
            return await operation()
        except Exception as exc:
            if _is_auth_failure(exc):
                _LOGGER.error("auth_required")
                raise CloudAuthenticationError("Access-Token wurde erneut abgelehnt") from None
            raise


def _is_auth_failure(exc: Exception) -> bool:
    return (
        getattr(exc, "status_code", None) == 401
        or getattr(exc, "error_code", None) == "TOKEN_EXPIRED"
    )
