"""Application composition root."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from navimow2mqtt.cloud.auth_required import AuthenticationRequiredCloudAdapter
from navimow2mqtt.cloud.fake import FakeCloudAdapter
from navimow2mqtt.cloud.real import RealCloudAdapter
from navimow2mqtt.cloud.rest import RestAdapter
from navimow2mqtt.cloud.token import TokenUnavailableError, resolve_token_provider
from navimow2mqtt.config import Settings
from navimow2mqtt.mqtt.publisher import LocalMQTTPublisher
from navimow2mqtt.recording.raw import RawMQTTRecorder
from navimow2mqtt.service import BridgeService

_LOGGER = logging.getLogger(__name__)


async def build_service(settings: Settings) -> tuple[BridgeService, Any | None]:
    """Build adapters; return the owned HTTP session for explicit shutdown."""
    publisher = LocalMQTTPublisher(settings)
    if settings.fake_mode:
        return BridgeService(settings, FakeCloudAdapter(), publisher), None
    import aiohttp
    from mower_sdk.api import MowerAPI

    timeout = aiohttp.ClientTimeout(total=settings.http_timeout_seconds)
    session = aiohttp.ClientSession(timeout=timeout)
    try:
        token_provider = resolve_token_provider(
            settings.access_token,
            settings.token_file,
            session=session,
            refresh_margin_seconds=settings.token_refresh_margin_seconds,
        )
        token = await token_provider.access_token()
        api = MowerAPI(
            session=session,
            token=token,
            base_url=settings.api_base_url,
        )
        cloud = RealCloudAdapter(
            RestAdapter(api, token_provider),
            token_provider,
            asyncio.get_running_loop(),
            max_payload_bytes=settings.max_cloud_payload_bytes,
            connect_timeout_seconds=settings.http_timeout_seconds,
            recorder=RawMQTTRecorder() if settings.record_raw else None,
            watchdog_enabled=settings.watchdog_enabled,
            watchdog_active_seconds=settings.watchdog_active_seconds,
            watchdog_idle_seconds=settings.watchdog_idle_seconds,
            watchdog_check_interval_seconds=settings.watchdog_check_interval_seconds,
            watchdog_cooldown_seconds=settings.watchdog_cooldown_seconds,
            predictive_guard_enabled=settings.predictive_guard_enabled,
            predictive_guard_stale_seconds=settings.predictive_guard_stale_seconds,
            predictive_guard_precheck_minutes=settings.predictive_guard_precheck_minutes,
            predictive_guard_history_days=settings.predictive_guard_history_days,
            predictive_guard_recent_starts=settings.predictive_guard_recent_starts,
            predictive_guard_max_start_gap_seconds=settings.predictive_guard_max_start_gap_seconds,
        )
        return BridgeService(settings, cloud, publisher), session
    except TokenUnavailableError:
        await session.close()
        return BridgeService(settings, AuthenticationRequiredCloudAdapter(), publisher), None
    except BaseException:
        await session.close()
        raise


async def run_application(settings: Settings, stop_event: asyncio.Event) -> None:
    service: BridgeService | None = None
    session: Any | None = None
    try:
        service, session = await build_service(settings)
        await service.run(stop_event)
    finally:
        try:
            if service is not None:
                await service.stop()
        finally:
            if session is not None:
                await session.close()
                _LOGGER.debug("HTTP-Session geschlossen")
