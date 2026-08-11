from __future__ import annotations

import pytest

from navimow2mqtt.model.normalize import STATE_ALIASES, normalize_battery, normalize_state
from navimow2mqtt.model.snapshot import State


@pytest.mark.parametrize(("raw", "expected"), list(STATE_ALIASES.items()))
def test_all_upstream_state_aliases(raw: str, expected: State) -> None:
    state, raw_state = normalize_state(raw)
    assert state is expected
    assert raw_state == raw


def test_canonical_and_unknown_state() -> None:
    assert normalize_state("charging") == (State.CHARGING, None)
    assert normalize_state("future-cloud-state") == (State.UNKNOWN, "future-cloud-state")
    assert normalize_state(12) == (State.UNKNOWN, None)


def test_direct_battery() -> None:
    assert normalize_battery({"battery": 84}) == 84
    assert normalize_battery({"battery": "44"}) == 44


def test_capacity_remaining_battery() -> None:
    payload = {"capacityRemaining": [{"unit": "PERCENTAGE", "rawValue": "73"}]}
    assert normalize_battery(payload) == 73
    assert normalize_battery({"capacityRemaining": [{"rawValue": 61}]}) == 61


@pytest.mark.parametrize("value", [None, True, False, "abc", -1, 101, 1.2])
def test_invalid_battery_is_none(value: object) -> None:
    assert normalize_battery({"battery": value}) is None


def test_missing_battery_is_none() -> None:
    assert normalize_battery({}) is None
