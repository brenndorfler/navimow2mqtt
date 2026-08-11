from __future__ import annotations

from pathlib import Path


def test_analyzed_sdk_version_is_pinned() -> None:
    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
    assert '"navimow-sdk==0.1.2"' in pyproject


def test_auth_cli_is_packaged() -> None:
    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
    assert 'navimow-auth = "navimow2mqtt.auth.cli:main"' in pyproject


def test_analyzer_cli_is_packaged() -> None:
    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
    assert 'navimow-analyze = "navimow2mqtt.analysis.cli:main"' in pyproject


def test_export_cli_is_packaged() -> None:
    pyproject = Path("pyproject.toml").read_text(encoding="utf-8")
    assert 'navimow-export = "navimow2mqtt.export.cli:main"' in pyproject
