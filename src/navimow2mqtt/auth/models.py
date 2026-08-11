"""Secret-safe OAuth value models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from navimow2mqtt.config import Secret


@dataclass(frozen=True, repr=False)
class OAuthToken:
    """A validated flat token response whose representation contains no secrets."""

    access_token: Secret
    refresh_token: Secret | None = None
    token_type: str | None = None
    expires_in: int | float | None = None
    expires_at: int | float | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    def __repr__(self) -> str:
        return (
            "OAuthToken(access_token=<redacted>, refresh_token=<redacted>, "
            f"token_type={self.token_type!r}, expires_in={self.expires_in!r}, "
            f"expires_at={self.expires_at!r}, extra_fields={sorted(self.extra)!r})"
        )


@dataclass(frozen=True)
class CallbackResult:
    """The authorization result; code is deliberately excluded from repr."""

    code: str = field(repr=False)
