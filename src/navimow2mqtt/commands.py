"""Strict local mower-command parsing and state preconditions.

This module deliberately contains no MQTT or cloud code.  It defines the
small, allow-listed control surface exposed by the bridge.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from navimow2mqtt.model.snapshot import State

COMMAND_TOPIC_SUFFIX = ("set", "command")


class MowerCommand(StrEnum):
    """Commands intentionally supported by the local MQTT interface."""

    START = "start"
    PAUSE = "pause"
    RESUME = "resume"
    DOCK = "dock"
    STOP = "stop"


_ALLOWED_STATES: dict[MowerCommand, frozenset[State]] = {
    MowerCommand.START: frozenset({State.DOCKED, State.IDLE}),
    MowerCommand.PAUSE: frozenset({State.MOWING}),
    MowerCommand.RESUME: frozenset({State.PAUSED}),
    MowerCommand.DOCK: frozenset({State.MOWING, State.PAUSED, State.IDLE}),
    # STOP maps to the upstream SDK's semantically unresolved StartStop(false).
    # Keep it conservative until https://github.com/segwaynavimow/navimow-sdk/issues/22
    # documents consistent mower/firmware behaviour.
    MowerCommand.STOP: frozenset({State.MOWING, State.PAUSED}),
}


@dataclass(frozen=True)
class ParsedCommand:
    """A safely decoded command payload, accepted or rejected by the allow-list."""

    value: MowerCommand | None
    text: str


def parse_command_payload(payload: bytes) -> ParsedCommand:
    """Decode an MQTT payload as one normalized, allow-listed command."""
    if len(payload) > 64:
        return ParsedCommand(None, "<too_long>")
    try:
        text = payload.decode("utf-8").strip().lower()
    except UnicodeDecodeError:
        return ParsedCommand(None, "<invalid_utf8>")
    try:
        return ParsedCommand(MowerCommand(text), text)
    except ValueError:
        return ParsedCommand(None, text)


def parse_command_topic(value: str, base_topic: str) -> str | None:
    """Return a device topic key only for the configured command topic shape."""
    parts = value.split("/")
    if (
        len(parts) != 4
        or parts[0] != base_topic.strip("/")
        or tuple(parts[2:]) != COMMAND_TOPIC_SUFFIX
        or not parts[1]
        or any(character in parts[1] for character in "/+#\0")
    ):
        return None
    return parts[1]


def command_allowed_in_state(command: MowerCommand, state: State) -> bool:
    """Return whether a conservative state precondition permits this write."""
    return state in _ALLOWED_STATES[command]
