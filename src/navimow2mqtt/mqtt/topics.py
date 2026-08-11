"""Safe local MQTT topic construction."""

from __future__ import annotations

import re
from hashlib import sha256

_SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def normalize_topic_segment(value: str) -> str:
    """Normalize untrusted device text and remove MQTT wildcards/separators."""
    normalized = _SAFE.sub("-", value.strip()).strip("-.")
    if not normalized:
        raise ValueError("Gerätewert ergibt kein gültiges Topicsegment")
    return normalized[:128]


def device_topic_key(device_id: str, alias: str | None, *, multiple: bool) -> str:
    """Build a stable key; suffix aliases when multiple devices exist."""
    safe_id = normalize_topic_segment(device_id)
    if not multiple:
        if alias:
            return normalize_topic_segment(alias)
        return safe_id
    digest = sha256(device_id.encode("utf-8")).hexdigest()[:10]
    prefix = normalize_topic_segment(alias) if alias else safe_id
    prefix = prefix[: 128 - len(digest) - 1]
    return f"{prefix}-{digest}"


def topic(base: str, *segments: str) -> str:
    return "/".join((base.strip("/"), *(normalize_topic_segment(item) for item in segments)))
