"""Regression tests for the PR #7 review findings."""

from __future__ import annotations

import asyncio

import pytest
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.circuit_light.light import CircuitLight


async def test_cancelling_the_caller_is_not_swallowed(
    hass: HomeAssistant, setup_integration: MockConfigEntry
) -> None:
    """Finding 1: a cancel aimed at the service call must reach the service call.

    The effect task takes a moment to stop. If the caller (a service handler or
    entity removal) is cancelled while it waits, that cancellation must propagate,
    not be eaten as if it were the effect's own.
    """
    entry = setup_integration
    ent = CircuitLight(entry, entry.runtime_data)
    ent.hass = hass
    stopping = asyncio.Event()

    async def slow_to_stop() -> None:
        try:
            await asyncio.sleep(999)
        except asyncio.CancelledError:
            stopping.set()
            await asyncio.sleep(0.2)  # cleanup still running when the caller is cancelled
            raise

    task = hass.async_create_task(slow_to_stop())
    ent._effect_task = task
    ent._attr_effect = "Strobe"
    ent.async_write_ha_state = lambda: None  # type: ignore[method-assign]

    caller = hass.async_create_task(ent._async_cancel_effect_task())
    await stopping.wait()
    caller.cancel()
    with pytest.raises(asyncio.CancelledError):
        await caller
    await asyncio.wait({task})  # let the effect finish stopping before teardown


async def test_unload_stops_listening_and_shuts_the_coordinator_down(
    hass: HomeAssistant, setup_integration: MockConfigEntry
) -> None:
    """Finding 2: unload runs the base coordinator shutdown and drops the listener."""
    entry = setup_integration
    coordinator = entry.runtime_data
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()

    assert coordinator._shutdown_requested is True
    before = coordinator.data
    hass.states.async_set("light.bulb_1", "off")
    await hass.async_block_till_done()
    assert coordinator.data is before, "coordinator still tracks state after unload"
