"""Local MQTT publisher with retained contract and explicit Last Will."""

from __future__ import annotations

import asyncio
import json
import logging
import socket
from collections.abc import Awaitable, Callable
from typing import Any, Protocol, cast

from paho.mqtt import MQTTException

from navimow2mqtt.config import Settings
from navimow2mqtt.model.snapshot import (
    BoundaryTransition,
    ExperimentalLocationFields,
    NormalizedLocation,
    Snapshot,
)

from .topics import topic

_LOGGER = logging.getLogger(__name__)


class LocalMQTTConnectionError(RuntimeError):
    """An expected local broker connection failure with safe endpoint metadata."""

    def __init__(self, host: str, port: int) -> None:
        super().__init__("Lokaler MQTT-Broker nicht erreichbar")
        self.host = host
        self.port = port


class PublishResult(Protocol):
    rc: int

    def wait_for_publish(self, timeout: float | None = None) -> None: ...
    def is_published(self) -> bool: ...


class MQTTClient(Protocol):
    def username_pw_set(self, username: str, password: str | None = None) -> None: ...
    def tls_set(self) -> None: ...
    def will_set(self, topic: str, payload: str, qos: int, retain: bool) -> None: ...
    def connect(self, host: str, port: int, keepalive: int) -> int: ...
    def loop_start(self) -> None: ...
    def loop_stop(self) -> None: ...
    def disconnect(self) -> int: ...
    def publish(
        self, topic: str, payload: str | bytes, qos: int, retain: bool
    ) -> PublishResult: ...


class LocalMQTTPublisher:
    """Own a local MQTT client; never subscribes to command topics."""

    def __init__(
        self,
        settings: Settings,
        client_factory: Callable[[str], MQTTClient] | None = None,
        run_sync: Callable[..., Awaitable[Any]] = asyncio.to_thread,
    ) -> None:
        self._settings = settings
        self._client_factory = client_factory
        self._run_sync = run_sync
        self._client: MQTTClient | None = None
        self._connected = False

    @property
    def bridge_topic(self) -> str:
        return topic(self._settings.mqtt_base_topic, "bridge", "status")

    def _make_client(self) -> MQTTClient:
        if self._client_factory is not None:
            return self._client_factory(self._settings.mqtt_client_id)
        from paho.mqtt.client import Client

        return cast(MQTTClient, Client(client_id=self._settings.mqtt_client_id))

    async def connect(self) -> None:
        client = self._make_client()
        try:
            if self._settings.mqtt_username:
                password = (
                    self._settings.mqtt_password.reveal() if self._settings.mqtt_password else None
                )
                client.username_pw_set(self._settings.mqtt_username, password)
            if self._settings.mqtt_tls:
                client.tls_set()
            client.will_set(
                self.bridge_topic,
                payload="offline",
                qos=self._settings.mqtt_qos,
                retain=True,
            )
            result = await asyncio.wait_for(
                self._run_sync(
                    client.connect,
                    self._settings.mqtt_host,
                    self._settings.mqtt_port,
                    60,
                ),
                timeout=self._settings.http_timeout_seconds,
            )
            if result != 0:
                raise MQTTException(f"connect returned rc={result}")
            client.loop_start()
        except (
            ConnectionRefusedError,
            TimeoutError,
            socket.gaierror,
            OSError,
            MQTTException,
        ) as exc:
            raise LocalMQTTConnectionError(
                self._settings.mqtt_host, self._settings.mqtt_port
            ) from exc
        self._client = client
        self._connected = True

    async def publish_bridge_status(self, status: str) -> None:
        if status not in {"starting", "online", "degraded", "auth_required", "offline"}:
            raise ValueError("Ungültiger Bridge-Status")
        await self._publish(self.bridge_topic, status)

    async def publish_snapshot(self, device_key: str, snapshot: Snapshot) -> None:
        base = self._settings.mqtt_base_topic
        await self._publish(topic(base, device_key, "availability"), snapshot.availability.value)
        await self._publish(topic(base, device_key, "state"), snapshot.state.value)
        battery_topic = topic(base, device_key, "battery")
        if snapshot.battery is None:
            # Zero-byte retained publish clears a previously retained percentage.
            await self._publish(battery_topic, b"")
        else:
            await self._publish(battery_topic, str(snapshot.battery))
        payload = json.dumps(snapshot.to_payload(), ensure_ascii=False, separators=(",", ":"))
        await self._publish(topic(base, device_key, "status"), payload)

    async def publish_location(
        self,
        device_key: str,
        snapshot: NormalizedLocation,
        updated_fields: frozenset[str] | None = None,
    ) -> None:
        """Publish retained Location values without manufacturing missing scalars."""
        base = self._settings.mqtt_base_topic
        values: tuple[tuple[str, object | None], ...] = (
            ("x", snapshot.x),
            ("y", snapshot.y),
            ("theta", snapshot.theta),
            ("mowing_percentage", snapshot.mowing_percentage),
            ("vehicle_state_raw", snapshot.vehicle_state_raw),
        )
        for name, value in values:
            if value is not None:
                await self._publish(topic(base, device_key, "location", name), str(value))
        stable_values: tuple[tuple[str, object | None], ...] = (
            ("current_mow_boundary", snapshot.current_mow_boundary),
            ("current_mow_progress", snapshot.current_mow_progress),
            ("action_raw", snapshot.action_raw),
            ("type_raw", snapshot.type_raw),
            ("mowing_week_area", snapshot.mowing_week_area),
            ("subtotal_area", snapshot.subtotal_area),
        )
        for name, value in stable_values:
            if value is not None and (updated_fields is None or name in updated_fields):
                await self._publish(topic(base, device_key, "location", name), str(value))
        if snapshot.partition_ids is not None and (
            updated_fields is None or "partition_ids" in updated_fields
        ):
            partitions = json.dumps(snapshot.partition_ids, separators=(",", ":"))
            await self._publish(topic(base, device_key, "location", "partition_ids"), partitions)
        payload = json.dumps(snapshot.to_payload(), ensure_ascii=False, separators=(",", ":"))
        await self._publish(topic(base, device_key, "location", "status"), payload)

    async def publish_boundary_transition(
        self, device_key: str, transition: BoundaryTransition
    ) -> None:
        """Publish a non-retained local event for an observed Boundary value change."""
        payload = json.dumps(transition.to_payload(), ensure_ascii=False, separators=(",", ":"))
        await self._publish(
            topic(self._settings.mqtt_base_topic, device_key, "location", "boundary_transition"),
            payload,
            retain=False,
        )

    async def publish_experimental_location(
        self, device_key: str, snapshot: ExperimentalLocationFields
    ) -> None:
        """Publish the retained, opt-in experimental Location contract."""
        base = self._settings.mqtt_base_topic
        values: tuple[tuple[str, object | None], ...] = (
            ("type_raw", snapshot.type_raw),
            ("current_mow_boundary", snapshot.current_mow_boundary),
            ("current_mow_progress", snapshot.current_mow_progress),
            ("action_raw", snapshot.action_raw),
            ("sub_action_raw", snapshot.sub_action_raw),
            ("mowing_week_area", snapshot.mowing_week_area),
            ("subtotal_area", snapshot.subtotal_area),
        )
        prefix = (base, device_key, "experimental", "location")
        for name, value in values:
            if value is not None:
                await self._publish(topic(*prefix, name), str(value))
        if snapshot.partition_ids is not None:
            partitions = json.dumps(snapshot.partition_ids, separators=(",", ":"))
            await self._publish(topic(*prefix, "partition_ids"), partitions)
        payload = json.dumps(snapshot.to_payload(), ensure_ascii=False, separators=(",", ":"))
        await self._publish(topic(*prefix, "status"), payload)

    async def _publish(self, target: str, payload: str | bytes, *, retain: bool = True) -> None:
        if self._client is None or not self._connected:
            raise RuntimeError("Lokaler MQTT-Client ist nicht verbunden")
        result = self._client.publish(
            target,
            payload,
            qos=self._settings.mqtt_qos,
            retain=retain,
        )
        if result.rc != 0:
            raise RuntimeError(f"Lokale MQTT-Veröffentlichung fehlgeschlagen: rc={result.rc}")
        await self._run_sync(result.wait_for_publish, self._settings.http_timeout_seconds)
        if not result.is_published():
            raise TimeoutError("Lokale MQTT-Veröffentlichung wurde nicht bestätigt")

    async def disconnect(self) -> None:
        if self._client is None:
            return
        if self._connected:
            try:
                await self.publish_bridge_status("offline")
            except Exception as exc:
                _LOGGER.warning(
                    "Offline-Status konnte nicht veröffentlicht werden: error=%s",
                    type(exc).__name__,
                )
        self._client.loop_stop()
        await self._run_sync(self._client.disconnect)
        self._connected = False
        self._client = None
