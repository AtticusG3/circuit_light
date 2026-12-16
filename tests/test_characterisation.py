"""Characterisation tests: pin what the integration does today, end to end.

These go through the public surface only (the Circuit Light's state attributes and
the service calls it makes), so internal refactors cannot change them without a
test failing. Expected values live in ``golden/*.json`` and were recorded from the
code as it stood before the simplification work. A deliberate behaviour change
updates the golden file in the same commit, so the diff shows exactly what moved.

Regenerate with ``CIRCUIT_LIGHT_REGEN=1 python -m pytest tests/test_characterisation.py``.
"""

from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any

import pytest
from homeassistant.core import HomeAssistant, ServiceRegistry
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.circuit_light.effects import EFFECT_LIST

from .effect_trace import record_effect

GOLDEN = Path(__file__).parent / "golden"
REGEN = os.environ.get("CIRCUIT_LIGHT_REGEN") == "1"

BULB_ATTR_KEYS = (
    "brightness",
    "color_temp_kelvin",
    "color_temp",
    "min_color_temp_kelvin",
    "max_color_temp_kelvin",
    "hs_color",
    "xy_color",
    "rgb_color",
    "supported_color_modes",
    "color_mode",
    "supported_features",
)
LIGHT_ATTR_KEYS = (
    "brightness",
    "color_temp_kelvin",
    "min_color_temp_kelvin",
    "max_color_temp_kelvin",
    "hs_color",
    "xy_color",
    "rgb_color",
    "supported_color_modes",
    "color_mode",
    "supported_features",
    "effect",
)


def _jsonable(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, set):
        return sorted(str(v) for v in value)
    if isinstance(value, float):
        return round(value, 6)
    if hasattr(value, "value"):
        return value.value
    return value


def _check(name: str, actual: Any) -> None:
    path = GOLDEN / f"{name}.json"
    if REGEN:
        GOLDEN.mkdir(exist_ok=True)
        path.write_text(json.dumps(actual, indent=1, sort_keys=True) + "\n")
    expected = json.loads(path.read_text())
    assert actual == expected


def _bulb_cases() -> list[dict[str, Any]]:
    """Fixed, seeded spread of bulb states: on, off, unavailable, odd attributes."""
    rng = random.Random(20261216)
    cases: list[dict[str, Any]] = []
    for _ in range(20):
        case: dict[str, Any] = {"power": rng.choice(["on", "off", "unavailable"]), "bulbs": []}
        for _b in range(2):
            state = rng.choice(["on", "on", "on", "off", "unavailable"])
            attrs: dict[str, Any] = {}
            for key in BULB_ATTR_KEYS:
                if rng.random() < 0.5:
                    continue
                attrs[key] = {
                    "brightness": rng.choice([0, 1, 100, 200, 255, "bad"]),
                    "color_temp_kelvin": rng.choice([2000, 2700, 4000, 6500, 0]),
                    "color_temp": rng.choice([153, 250, 370, 500, 0]),
                    "min_color_temp_kelvin": rng.choice([2000, 2200, 2700]),
                    "max_color_temp_kelvin": rng.choice([6000, 6500]),
                    "hs_color": rng.choice([[10.0, 20.0], [300.5, 99.0], [1, 2, 3]]),
                    "xy_color": rng.choice([[0.1, 0.2], [0.45, 0.41], "x"]),
                    "rgb_color": rng.choice([[255, 0, 0], [1, 2, 3], [1.5, 2, 3]]),
                    "supported_color_modes": rng.choice(
                        [["brightness"], ["color_temp", "hs"], ["rgb"], "onoff"]
                    ),
                    "color_mode": rng.choice(["brightness", "color_temp", "hs", "rgb"]),
                    "supported_features": rng.choice([0, 4, 32, 36, 44]),
                }[key]
            case["bulbs"].append({"state": state, "attrs": attrs})
        cases.append(case)
    return cases


def _parent_entity_id(hass: HomeAssistant, entry: MockConfigEntry) -> str:
    reg = er.async_get(hass)
    return next(
        e.entity_id
        for e in reg.entities.values()
        if e.config_entry_id == entry.entry_id and e.domain == "light"
    )


async def test_state_derivation_matches_golden(
    hass: HomeAssistant, setup_integration: MockConfigEntry
) -> None:
    """20 seeded bulb/relay combinations through the real state machine."""
    parent = _parent_entity_id(hass, setup_integration)
    results: list[dict[str, Any]] = []
    for case in _bulb_cases():
        hass.states.async_set("switch.relay", case["power"])
        for idx, bulb in enumerate(case["bulbs"], start=1):
            hass.states.async_set(f"light.bulb_{idx}", bulb["state"], bulb["attrs"])
        await hass.async_block_till_done()
        state = hass.states.get(parent)
        assert state is not None
        results.append(
            {
                "state": state.state,
                "attrs": {k: _jsonable(state.attributes.get(k)) for k in LIGHT_ATTR_KEYS},
            }
        )
    _check("state_derivation", results)


COMMANDS: list[tuple[str, str, dict[str, Any]]] = [
    ("bare_on", "turn_on", {}),
    ("brightness", "turn_on", {"brightness": 77}),
    ("brightness_pct", "turn_on", {"brightness_pct": 50}),
    ("kelvin", "turn_on", {"color_temp_kelvin": 3000}),
    ("hs", "turn_on", {"hs_color": [120, 50]}),
    ("rgb", "turn_on", {"rgb_color": [1, 2, 3]}),
    ("transition", "turn_on", {"transition": 2}),
    ("effect_off", "turn_on", {"effect": "off"}),
    ("off", "turn_off", {}),
]


@pytest.mark.parametrize(("label", "service", "data"), COMMANDS, ids=[c[0] for c in COMMANDS])
async def test_commands_match_golden(
    hass: HomeAssistant,
    setup_integration: MockConfigEntry,
    monkeypatch: pytest.MonkeyPatch,
    label: str,
    service: str,
    data: dict[str, Any],
) -> None:
    """The exact service calls each Circuit Light command sends out."""
    parent = _parent_entity_id(hass, setup_integration)
    for bulb in ("light.bulb_1", "light.bulb_2"):
        hass.states.async_set(
            bulb,
            "on",
            {
                "brightness": 10,
                "supported_color_modes": ["color_temp", "hs"],
                "color_mode": "hs",
                "supported_features": 44,
            },
        )
    await hass.async_block_till_done()

    calls: list[list[Any]] = []
    orig = ServiceRegistry.async_call

    async def spy(
        self: ServiceRegistry,
        domain: str,
        svc: str,
        service_data: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> Any:
        if not (domain == "light" and (service_data or {}).get("entity_id") == parent):
            sent = {k: _jsonable(v) for k, v in (service_data or {}).items()}
            calls.append([domain, svc, sent, kwargs.get("blocking", False)])
            return None
        return await orig(self, domain, svc, service_data, **kwargs)

    monkeypatch.setattr(ServiceRegistry, "async_call", spy)
    await hass.services.async_call("light", service, {"entity_id": parent, **data}, blocking=True)
    await hass.async_block_till_done()
    _check(f"command_{label}", calls)


@pytest.mark.parametrize("effect_name", EFFECT_LIST)
async def test_effect_traces_match_golden(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch, effect_name: str
) -> None:
    """First 12 ticks of every effect with three bulbs, one of them unavailable."""
    hass.states.async_set("light.b1", "on")
    hass.states.async_set("light.b2", "unavailable")
    hass.states.async_set("light.b3", "on")
    trace = await record_effect(
        hass, monkeypatch, effect_name, ("light.b1", "light.b2", "light.b3")
    )
    _check(f"effect_{effect_name.lower().replace(' ', '_')}", trace)


async def test_effect_with_no_bulbs_available_only_waits(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    hass.states.async_set("light.b1", "unavailable")
    traces = {
        name: await record_effect(hass, monkeypatch, name, ("light.b1",), max_sleeps=3)
        for name in EFFECT_LIST
    }
    _check("effect_no_bulbs", traces)
