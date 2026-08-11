"""Private, atomic OAuth token-file storage."""

from __future__ import annotations

import json
import os
import secrets
import stat
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .models import OAuthToken

MAX_TOKEN_FILE_BYTES = 65_536


class TokenAlreadyExistsError(FileExistsError):
    """Raised when overwrite was not explicitly authorized."""


class UnsafeTokenPathError(RuntimeError):
    """Raised for symlinks or unsafe storage directories."""


class TokenFileFormatError(RuntimeError):
    """Raised when a token file does not contain a supported document."""


def _reject_symlink_components(path: Path) -> None:
    current = path
    while True:
        if current.is_symlink():
            raise UnsafeTokenPathError("Tokenpfad darf keine Symlinks enthalten")
        if current == current.parent:
            return
        current = current.parent


def default_token_path() -> Path:
    """Return the per-user default without creating anything."""
    return Path.home() / ".config" / "navimow2mqtt" / "token.json"


def token_document(
    token: OAuthToken,
    redirect_uri: str | None,
    *,
    obtained_at: datetime | None = None,
) -> dict[str, Any]:
    """Create the on-disk document. Callers must treat the result as secret."""
    document: dict[str, Any] = {
        "access_token": token.access_token.reveal(),
        "source": "oauth_browser",
        "obtained_at": (obtained_at or datetime.now(UTC))
        .astimezone(UTC)
        .isoformat()
        .replace("+00:00", "Z"),
    }
    if redirect_uri:
        document["redirect_uri"] = redirect_uri
    if token.refresh_token is not None:
        document["refresh_token"] = token.refresh_token.reveal()
    if token.token_type is not None:
        document["token_type"] = token.token_type
    if token.expires_in is not None:
        document["expires_in"] = token.expires_in
    if token.expires_at is not None:
        document["expires_at"] = token.expires_at
    extra = {
        key: value
        for key, value in token.extra.items()
        if key not in {"source", "obtained_at", "redirect_uri", "extra"}
    }
    if extra:
        document["extra"] = extra
    return document


def save_token(
    path: Path,
    token: OAuthToken,
    redirect_uri: str | None,
    *,
    force: bool,
    obtained_at: datetime | None = None,
) -> None:
    """Atomically store a token using directory 0700 and file 0600."""
    parent = path.parent
    _reject_symlink_components(path)
    parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    _reject_symlink_components(path)
    os.chmod(parent, 0o700)
    if path.is_symlink():
        raise UnsafeTokenPathError("Tokendatei darf kein Symlink sein")
    if path.exists() and not force:
        raise TokenAlreadyExistsError("Tokendatei ist bereits vorhanden; --force erforderlich")

    payload = json.dumps(
        token_document(token, redirect_uri, obtained_at=obtained_at),
        ensure_ascii=False,
        indent=2,
    )
    temporary = parent / f".{path.name}.{secrets.token_hex(12)}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    descriptor = os.open(temporary, flags, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(payload)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, 0o600)
        if path.is_symlink() or (path.exists() and not force):
            raise UnsafeTokenPathError("Zielpfad änderte sich während des Schreibens")
        os.replace(temporary, path)
        directory_fd = os.open(parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def load_token(path: Path) -> OAuthToken:
    """Read a private regular file without following symbolic links."""
    _reject_symlink_components(path)
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except FileNotFoundError:
        raise
    except OSError as exc:
        raise UnsafeTokenPathError("Tokendatei konnte nicht sicher geöffnet werden") from exc
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise UnsafeTokenPathError("Tokenquelle ist keine reguläre Datei")
        if stat.S_IMODE(metadata.st_mode) & 0o077:
            raise UnsafeTokenPathError("Tokendatei ist für Gruppe oder Andere zugänglich")
        if hasattr(os, "getuid") and metadata.st_uid != os.getuid():
            raise UnsafeTokenPathError("Tokendatei gehört einem anderen Benutzer")
        payload = os.read(descriptor, MAX_TOKEN_FILE_BYTES + 1)
        if len(payload) > MAX_TOKEN_FILE_BYTES:
            raise TokenFileFormatError("Tokendatei überschreitet die Größenbegrenzung")
    finally:
        os.close(descriptor)
    try:
        document = json.loads(payload.decode("utf-8"))
        from .client import parse_token_response

        return parse_token_response(document)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TokenFileFormatError("Tokendatei enthält kein gültiges JSON") from exc
