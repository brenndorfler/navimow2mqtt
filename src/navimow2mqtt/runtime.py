"""Safe build identity used exclusively for startup diagnostics."""

from __future__ import annotations

import os
from importlib.metadata import PackageNotFoundError, version


def build_identity() -> tuple[str, str, str]:
    """Return package version and Docker-provided build metadata with safe fallbacks."""
    try:
        package_version = version("navimow2mqtt")
    except PackageNotFoundError:
        package_version = "unknown"
    return (
        package_version,
        os.environ.get("NAVIMOW_BUILD_DATE", "unknown") or "unknown",
        os.environ.get("NAVIMOW_GIT_COMMIT", "unknown") or "unknown",
    )
