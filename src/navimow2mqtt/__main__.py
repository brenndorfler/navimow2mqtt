"""CLI entry point and signal-aware lifecycle."""

from __future__ import annotations

import argparse
import asyncio
import logging
import signal
from pathlib import Path

from .app import run_application
from .cloud.token import TokenUnavailableError, resolve_token_provider
from .config import ConfigurationError, Settings, load_dotenv
from .mqtt.publisher import LocalMQTTConnectionError
from .runtime import build_identity

_LOCAL_MQTT_LOGGER = logging.getLogger("navimow2mqtt.mqtt")


class CloudCheckError(RuntimeError):
    """A cloud diagnostic failed without exposing its original exception text."""


async def check_cloud(settings: Settings) -> int:
    """Run the two read-only REST checks without either MQTT client."""
    if settings.fake_mode:
        raise CloudCheckError("FakeModeError; status=not_run")
    import aiohttp
    from mower_sdk.api import MowerAPI

    timeout = aiohttp.ClientTimeout(total=settings.http_timeout_seconds)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        try:
            provider = resolve_token_provider(
                settings.access_token,
                settings.token_file,
                session=session,
                refresh_margin_seconds=settings.token_refresh_margin_seconds,
            )
            token = await provider.access_token()
        except TokenUnavailableError:
            raise
        except Exception as exc:
            raise CloudCheckError(f"{type(exc).__name__}; status=not_run") from None
        api = MowerAPI(
            session=session,
            token=token,
            base_url=settings.api_base_url,
        )
        try:
            devices = await api.async_get_devices()
            await api.async_get_mqtt_user_info()
        except Exception as exc:
            status = getattr(exc, "status_code", None)
            safe_status = status if isinstance(status, int) else "unknown"
            raise CloudCheckError(f"{type(exc).__name__}; status={safe_status}") from None
    print(
        f"Cloudprüfung erfolgreich; {len(devices)} Gerät(e) gefunden; "
        "MQTT-Verbindungsdaten erhalten."
    )
    return 0


async def _main(*, cloud_check: bool = False) -> None:
    settings = Settings.from_env(load_dotenv(Path(".env")))
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    package_version, build_date, git_commit = build_identity()
    logging.getLogger("navimow2mqtt").info(
        "navimow2mqtt starting: version=%s build_date=%s git_commit=%s",
        package_version,
        build_date,
        git_commit[:12] if git_commit != "unknown" else git_commit,
    )
    if cloud_check:
        await check_cloud(settings)
        return
    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass
    await run_application(settings, stop_event)


def main() -> None:
    parser = argparse.ArgumentParser(prog="navimow2mqtt")
    parser.add_argument(
        "--check-cloud",
        action="store_true",
        help="nur Geräte- und MQTT-Credential-REST-Aufrufe prüfen",
    )
    args = parser.parse_args()
    try:
        asyncio.run(_main(cloud_check=args.check_cloud))
    except TokenUnavailableError as exc:
        raise SystemExit(f"Cloudprüfung fehlgeschlagen: {type(exc).__name__}") from None
    except CloudCheckError as exc:
        raise SystemExit(f"Cloudprüfung fehlgeschlagen: {exc}") from None
    except ConfigurationError as exc:
        raise SystemExit(f"Konfigurationsfehler: {exc}") from None
    except LocalMQTTConnectionError as exc:
        _LOCAL_MQTT_LOGGER.error(
            "Lokaler MQTT-Broker nicht erreichbar.\n\n"
            "Host: %s\nPort: %d\n\n"
            "Bitte prüfen:\n\n"
            "- MQTT_HOST\n"
            "- MQTT_PORT\n"
            "- Broker läuft\n"
            "- Firewall\n"
            "- Docker-Netzwerk",
            exc.host,
            exc.port,
        )
        cause = exc.__cause__
        if cause is not None:
            _LOCAL_MQTT_LOGGER.debug(
                "Lokaler MQTT-Verbindungsfehler: type=%s message=%s",
                type(cause).__name__,
                str(cause),
            )
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
