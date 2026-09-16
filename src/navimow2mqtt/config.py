"""Environment-only application configuration."""

from __future__ import annotations

import math
import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_API_BASE_URL = "https://navimow-fra.ninebot.com"
_TOPIC_SEGMENT = re.compile(r"^[A-Za-z0-9._-]+$")


class ConfigurationError(ValueError):
    """Raised when application configuration is invalid."""


@dataclass(frozen=True, repr=False)
class Secret:
    """A secret value whose repr never reveals its contents."""

    _value: str

    def reveal(self) -> str:
        """Return the value for an authenticated protocol adapter."""
        return self._value

    def __repr__(self) -> str:
        return "Secret(<redacted>)"

    def __str__(self) -> str:
        return "<redacted>"


def _bool(value: str, name: str) -> bool:
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ConfigurationError(f"{name} muss true oder false sein")


def _int(value: str, name: str, *, minimum: int, maximum: int) -> int:
    try:
        result = int(value)
    except ValueError as exc:
        raise ConfigurationError(f"{name} muss eine Ganzzahl sein") from exc
    if not minimum <= result <= maximum:
        raise ConfigurationError(f"{name} muss zwischen {minimum} und {maximum} liegen")
    return result


def _float(value: str, name: str, *, minimum: float) -> float:
    try:
        result = float(value)
    except ValueError as exc:
        raise ConfigurationError(f"{name} muss eine Zahl sein") from exc
    if not math.isfinite(result) or result < minimum:
        raise ConfigurationError(f"{name} muss mindestens {minimum} sein")
    return result


def load_dotenv(path: Path, environ: Mapping[str, str] | None = None) -> dict[str, str]:
    """Load a conservative KEY=VALUE file without shell expansion."""
    values = dict(environ or os.environ)
    if not path.exists():
        return values
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigurationError(f"Ungültige .env-Zeile {line_number}")
        key, value = line.split("=", 1)
        key = key.strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", key):
            raise ConfigurationError(f"Ungültiger .env-Schlüssel in Zeile {line_number}")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        values.setdefault(key, value)
    return values


@dataclass(frozen=True, repr=False)
class Settings:
    """Validated runtime settings."""

    fake_mode: bool
    access_token: Secret | None
    token_file: Path | None
    api_base_url: str
    device_alias: str | None
    mqtt_host: str
    mqtt_port: int
    mqtt_username: str | None
    mqtt_password: Secret | None
    mqtt_tls: bool
    mqtt_base_topic: str
    mqtt_client_id: str
    mqtt_qos: int
    initial_wait_seconds: float
    state_stale_seconds: float
    http_fallback_min_interval_seconds: float
    record_raw: bool
    experimental_location_fields: bool
    commands_enabled: bool
    token_refresh_margin_seconds: float
    watchdog_enabled: bool
    watchdog_active_seconds: int
    watchdog_idle_seconds: int
    watchdog_check_interval_seconds: int
    watchdog_cooldown_seconds: int
    predictive_guard_enabled: bool
    predictive_guard_stale_seconds: int
    predictive_guard_precheck_minutes: int
    predictive_guard_history_days: int
    predictive_guard_recent_starts: int
    predictive_guard_max_start_gap_seconds: int
    log_level: str
    max_cloud_payload_bytes: int = field(default=262_144)
    http_timeout_seconds: float = field(default=30.0)

    def __repr__(self) -> str:
        return (
            "Settings("
            f"fake_mode={self.fake_mode!r}, access_token=<redacted>, "
            f"token_file={str(self.token_file)!r}, "
            f"api_base_url={self.api_base_url!r}, device_alias={self.device_alias!r}, "
            f"mqtt_host={self.mqtt_host!r}, mqtt_port={self.mqtt_port!r}, "
            f"mqtt_username=<redacted>, mqtt_password=<redacted>, mqtt_tls={self.mqtt_tls!r}, "
            f"mqtt_base_topic={self.mqtt_base_topic!r}, mqtt_client_id={self.mqtt_client_id!r}, "
            f"mqtt_qos={self.mqtt_qos!r}, initial_wait_seconds={self.initial_wait_seconds!r}, "
            f"state_stale_seconds={self.state_stale_seconds!r}, "
            "http_fallback_min_interval_seconds="
            f"{self.http_fallback_min_interval_seconds!r}, record_raw={self.record_raw!r}, "
            f"experimental_location_fields={self.experimental_location_fields!r}, "
            f"commands_enabled={self.commands_enabled!r}, "
            f"token_refresh_margin_seconds={self.token_refresh_margin_seconds!r}, "
            f"watchdog_enabled={self.watchdog_enabled!r}, "
            f"watchdog_active_seconds={self.watchdog_active_seconds!r}, "
            f"watchdog_idle_seconds={self.watchdog_idle_seconds!r}, "
            f"watchdog_check_interval_seconds={self.watchdog_check_interval_seconds!r}, "
            f"watchdog_cooldown_seconds={self.watchdog_cooldown_seconds!r}, "
            f"log_level={self.log_level!r})"
        )

    @classmethod
    def from_env(cls, environ: Mapping[str, str] | None = None) -> Settings:
        """Parse and validate environment variables."""
        env = dict(environ or os.environ)
        fake_mode = _bool(env.get("NAVIMOW_FAKE_MODE", "false"), "NAVIMOW_FAKE_MODE")
        token_value = env.get("NAVIMOW_ACCESS_TOKEN", "").strip()
        token_file_value = env.get("NAVIMOW_TOKEN_FILE", "").strip()
        api_base_url = env.get("NAVIMOW_API_BASE_URL", DEFAULT_API_BASE_URL).rstrip("/")
        if not api_base_url.startswith("https://"):
            raise ConfigurationError("NAVIMOW_API_BASE_URL muss eine HTTPS-URL sein")
        base_topic = env.get("MQTT_BASE_TOPIC", "navimow2mqtt").strip("/")
        if not base_topic or any(not _TOPIC_SEGMENT.fullmatch(p) for p in base_topic.split("/")):
            raise ConfigurationError("MQTT_BASE_TOPIC enthält ungültige Topicsegmente")
        alias = env.get("NAVIMOW_DEVICE_ALIAS", "").strip() or None
        if alias and not _TOPIC_SEGMENT.fullmatch(alias):
            raise ConfigurationError("NAVIMOW_DEVICE_ALIAS ist kein sicheres Topicsegment")
        log_level = env.get("LOG_LEVEL", "INFO").upper()
        if log_level not in {"ERROR", "WARNING", "INFO", "DEBUG"}:
            raise ConfigurationError("LOG_LEVEL ist ungültig")
        host = env.get("MQTT_HOST", "").strip()
        if not fake_mode and not host:
            raise ConfigurationError("MQTT_HOST ist im echten Modus erforderlich")
        mqtt_client_id = env.get("MQTT_CLIENT_ID", "navimow2mqtt").strip()
        if (
            not mqtt_client_id
            or len(mqtt_client_id) > 128
            or any(ord(char) < 32 for char in mqtt_client_id)
        ):
            raise ConfigurationError("MQTT_CLIENT_ID ist ungültig")
        watchdog_active_seconds = _int(
            env.get("NAVIMOW_WATCHDOG_ACTIVE_SECONDS", "120"),
            "NAVIMOW_WATCHDOG_ACTIVE_SECONDS",
            minimum=1,
            maximum=86_400,
        )
        watchdog_idle_seconds = _int(
            env.get("NAVIMOW_WATCHDOG_IDLE_SECONDS", "2700"),
            "NAVIMOW_WATCHDOG_IDLE_SECONDS",
            minimum=1,
            maximum=604_800,
        )
        watchdog_check_interval_seconds = _int(
            env.get("NAVIMOW_WATCHDOG_CHECK_INTERVAL_SECONDS", "15"),
            "NAVIMOW_WATCHDOG_CHECK_INTERVAL_SECONDS",
            minimum=1,
            maximum=86_400,
        )
        if watchdog_active_seconds >= watchdog_idle_seconds:
            raise ConfigurationError(
                "NAVIMOW_WATCHDOG_ACTIVE_SECONDS muss kleiner als "
                "NAVIMOW_WATCHDOG_IDLE_SECONDS sein"
            )
        if watchdog_check_interval_seconds >= watchdog_active_seconds:
            raise ConfigurationError(
                "NAVIMOW_WATCHDOG_CHECK_INTERVAL_SECONDS muss kleiner als "
                "NAVIMOW_WATCHDOG_ACTIVE_SECONDS sein"
            )
        return cls(
            fake_mode=fake_mode,
            access_token=Secret(token_value) if token_value else None,
            token_file=Path(token_file_value).expanduser() if token_file_value else None,
            api_base_url=api_base_url,
            device_alias=alias,
            mqtt_host=host,
            mqtt_port=_int(env.get("MQTT_PORT", "1883"), "MQTT_PORT", minimum=1, maximum=65535),
            mqtt_username=env.get("MQTT_USERNAME") or None,
            mqtt_password=Secret(env["MQTT_PASSWORD"]) if env.get("MQTT_PASSWORD") else None,
            mqtt_tls=_bool(env.get("MQTT_TLS", "false"), "MQTT_TLS"),
            mqtt_base_topic=base_topic,
            mqtt_client_id=mqtt_client_id,
            mqtt_qos=_int(env.get("MQTT_QOS", "1"), "MQTT_QOS", minimum=0, maximum=2),
            initial_wait_seconds=_float(
                env.get("NAVIMOW_MQTT_INITIAL_WAIT_SECONDS", "5"),
                "NAVIMOW_MQTT_INITIAL_WAIT_SECONDS",
                minimum=0,
            ),
            state_stale_seconds=_float(
                env.get("NAVIMOW_STATE_STALE_SECONDS", "300"),
                "NAVIMOW_STATE_STALE_SECONDS",
                minimum=1,
            ),
            http_fallback_min_interval_seconds=_float(
                env.get("NAVIMOW_HTTP_FALLBACK_MIN_INTERVAL_SECONDS", "3600"),
                "NAVIMOW_HTTP_FALLBACK_MIN_INTERVAL_SECONDS",
                minimum=0,
            ),
            record_raw=_bool(env.get("NAVIMOW_RECORD_RAW", "false"), "NAVIMOW_RECORD_RAW"),
            experimental_location_fields=_bool(
                env.get("NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS", "false"),
                "NAVIMOW_EXPERIMENTAL_LOCATION_FIELDS",
            ),
            commands_enabled=_bool(
                env.get("NAVIMOW_COMMANDS_ENABLED", "false"),
                "NAVIMOW_COMMANDS_ENABLED",
            ),
            token_refresh_margin_seconds=_float(
                env.get("NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS", "300"),
                "NAVIMOW_TOKEN_REFRESH_MARGIN_SECONDS",
                minimum=0,
            ),
            watchdog_enabled=_bool(
                env.get("NAVIMOW_WATCHDOG_ENABLED", "true"), "NAVIMOW_WATCHDOG_ENABLED"
            ),
            watchdog_active_seconds=watchdog_active_seconds,
            watchdog_idle_seconds=watchdog_idle_seconds,
            watchdog_check_interval_seconds=watchdog_check_interval_seconds,
            watchdog_cooldown_seconds=_int(
                env.get("NAVIMOW_WATCHDOG_COOLDOWN_SECONDS", "300"),
                "NAVIMOW_WATCHDOG_COOLDOWN_SECONDS",
                minimum=1,
                maximum=604_800,
            ),
            predictive_guard_enabled=_bool(
                env.get("NAVIMOW_PREDICTIVE_GUARD_ENABLED", "true"),
                "NAVIMOW_PREDICTIVE_GUARD_ENABLED",
            ),
            predictive_guard_stale_seconds=_int(
                env.get("NAVIMOW_PREDICTIVE_GUARD_STALE_SECONDS", "300"),
                "NAVIMOW_PREDICTIVE_GUARD_STALE_SECONDS",
                minimum=1,
                maximum=86_400,
            ),
            predictive_guard_precheck_minutes=_int(
                env.get("NAVIMOW_PREDICTIVE_GUARD_PRECHECK_MINUTES", "5"),
                "NAVIMOW_PREDICTIVE_GUARD_PRECHECK_MINUTES",
                minimum=1,
                maximum=120,
            ),
            predictive_guard_history_days=_int(
                env.get("NAVIMOW_PREDICTIVE_GUARD_HISTORY_DAYS", "56"),
                "NAVIMOW_PREDICTIVE_GUARD_HISTORY_DAYS",
                minimum=1,
                maximum=3650,
            ),
            predictive_guard_recent_starts=_int(
                env.get("NAVIMOW_PREDICTIVE_GUARD_RECENT_STARTS", "7"),
                "NAVIMOW_PREDICTIVE_GUARD_RECENT_STARTS",
                minimum=2,
                maximum=100,
            ),
            predictive_guard_max_start_gap_seconds=_int(
                env.get("NAVIMOW_PREDICTIVE_GUARD_MAX_START_GAP_SECONDS", "120"),
                "NAVIMOW_PREDICTIVE_GUARD_MAX_START_GAP_SECONDS",
                minimum=1,
                maximum=3600,
            ),
            log_level=log_level,
            max_cloud_payload_bytes=_int(
                env.get("NAVIMOW_MAX_CLOUD_PAYLOAD_BYTES", "262144"),
                "NAVIMOW_MAX_CLOUD_PAYLOAD_BYTES",
                minimum=1024,
                maximum=10_485_760,
            ),
            http_timeout_seconds=_float(
                env.get("NAVIMOW_HTTP_TIMEOUT_SECONDS", "30"),
                "NAVIMOW_HTTP_TIMEOUT_SECONDS",
                minimum=1,
            ),
        )
