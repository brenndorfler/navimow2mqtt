from __future__ import annotations

import logging
import socket
import sys
from typing import Any, NoReturn

import pytest

from navimow2mqtt import __main__ as command
from navimow2mqtt.mqtt.publisher import LocalMQTTConnectionError


def _raise_connection_error(error: BaseException) -> NoReturn:
    try:
        raise error
    except BaseException as cause:
        raise LocalMQTTConnectionError("192.0.2.10", 1883) from cause


def _failed_asyncio_run(coroutine: Any, error: BaseException) -> NoReturn:
    coroutine.close()
    _raise_connection_error(error)


@pytest.mark.parametrize(
    "error",
    [
        ConnectionRefusedError("refused-detail"),
        TimeoutError("timeout-detail"),
        socket.gaierror(-2, "dns-detail"),
        OSError("os-detail"),
    ],
)
def test_cli_reports_expected_local_mqtt_errors_without_traceback(
    error: BaseException,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level(logging.INFO, logger="navimow2mqtt.mqtt")
    monkeypatch.setattr(sys, "argv", ["navimow2mqtt"])
    monkeypatch.setattr(
        command.asyncio, "run", lambda coroutine: _failed_asyncio_run(coroutine, error)
    )

    with pytest.raises(SystemExit) as stopped:
        command.main()

    assert stopped.value.code != 0
    assert "Lokaler MQTT-Broker nicht erreichbar." in caplog.text
    assert "Host: 192.0.2.10" in caplog.text
    assert "Port: 1883" in caplog.text
    assert "MQTT_HOST" in caplog.text
    assert "Docker-Netzwerk" in caplog.text
    assert "Traceback" not in caplog.text
    assert str(error) not in caplog.text


def test_debug_logging_includes_original_exception_details(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    error = ConnectionRefusedError("debug-refused")
    caplog.set_level(logging.DEBUG, logger="navimow2mqtt.mqtt")
    monkeypatch.setattr(sys, "argv", ["navimow2mqtt"])
    monkeypatch.setattr(
        command.asyncio, "run", lambda coroutine: _failed_asyncio_run(coroutine, error)
    )

    with pytest.raises(SystemExit):
        command.main()

    assert "type=ConnectionRefusedError" in caplog.text
    assert "message=debug-refused" in caplog.text
