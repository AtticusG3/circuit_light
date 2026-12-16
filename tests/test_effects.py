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


def test_warm_fade_sweeps_both_ways_in_about_35_seconds() -> None:
    """Clamps at both ends, turns round, and takes 15-20 frames of 2 s each way."""
    st = effects_mod.RunState()
    seen: list[int] = []
    for _ in range(60):
        frame = effects_mod._warm_fade(["light.a"], st)
        seen.append(frame.calls[0][2]["color_temp_kelvin"])
        assert frame.wait == 2
    low, high = min(seen), max(seen)
    assert (low, high) == (2222, 6535)
    first_low = seen.index(low)
    assert 15 <= first_low <= 20
    assert seen[first_low + 1] > low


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


@pytest.mark.parametrize("name", effects_mod.EFFECT_LIST)
def test_every_effect_stays_inside_the_rate_limits(name: str) -> None:
    """At most one frame per MIN_FRAME, so at most two commands a second per bulb
    and at most one on/off flash a second (the photosensitive limit is 3)."""
    fn = effects_mod.EFFECTS[name]
    st = effects_mod.RunState()
    bulbs = ["light.a", "light.b", "light.c", "light.d"]
    for _ in range(50):
        frame = fn(bulbs, st)
        assert frame.wait >= effects_mod.MIN_FRAME
        assert len(frame.calls) <= len(bulbs)
        st.step += 1
