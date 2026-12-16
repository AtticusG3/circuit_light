"""Effect runner edges not covered by the golden traces in test_characterisation.py."""

from __future__ import annotations

import pytest
from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant

from custom_components.circuit_light import effects as effects_mod


async def test_available_bulbs_filters_missing_and_unavailable(hass: HomeAssistant) -> None:
    hass.states.async_set("light.a", "on")
    hass.states.async_set("light.b", STATE_UNAVAILABLE)
    assert effects_mod._available_bulbs(hass, ("light.a", "light.b", "light.c")) == ["light.a"]


async def test_unknown_effect_returns_without_calls(hass: HomeAssistant) -> None:
    await effects_mod.async_run_effect(
        hass, effect_name="Not a real effect", bulb_entity_ids=("light.b1",)
    )


def test_effect_list_matches_effect_table() -> None:
    assert list(effects_mod.EFFECTS) == effects_mod.EFFECT_LIST
    assert len(effects_mod.EFFECT_LIST) == 8


def test_warm_fade_turns_round_at_both_ends() -> None:
    st = effects_mod.RunState(extra={"kelvin": 2250, "rising": False})
    effects_mod._warm_fade(["light.a"], st)
    assert st.extra == {"kelvin": 2200, "rising": True}
    st = effects_mod.RunState(extra={"kelvin": 6500, "rising": True})
    effects_mod._warm_fade(["light.a"], st)
    assert st.extra == {"kelvin": 6550, "rising": False}


async def test_slow_frame_times_out_and_failed_calls_are_logged(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """One slow or broken bulb cannot stall an effect."""
    import asyncio
    import logging

    from homeassistant.core import ServiceCall

    async def hang(_call: ServiceCall) -> None:
        await asyncio.sleep(60)

    async def boom(_call: ServiceCall) -> None:
        raise RuntimeError("bulb offline")

    hass.services.async_register("light", "turn_on", hang)
    hass.services.async_register("light", "turn_off", boom)
    monkeypatch.setattr(effects_mod, "CALL_TIMEOUT", 0.05)
    caplog.set_level(logging.DEBUG, logger=effects_mod.__name__)

    await effects_mod._send_frame(hass, [("turn_on", "light.a", {})])
    await effects_mod._send_frame(hass, [("turn_off", "light.a", {})])
    await effects_mod._send_frame(hass, [])

    assert "took longer than" in caplog.text
    assert "bulb offline" in caplog.text
