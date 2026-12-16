"""Regression tests for the PR #7 review findings."""

from __future__ import annotations

import asyncio

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.circuit_light.const import (
    CONF_BULB_ENTITIES,
    CONF_NAME,
    CONF_POWER_ENTITY,
    DOMAIN,
)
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


async def _two_children(hass: HomeAssistant, hidden_by: er.RegistryEntryHider | None):
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, "homeassistant", {})
    reg = er.async_get(hass)
    for ent_id in ("switch.relay", "light.bulb_1"):
        domain, object_id = ent_id.split(".", 1)
        reg.async_get_or_create(
            domain,
            "test",
            unique_id=ent_id,
            suggested_object_id=object_id,
            hidden_by=hidden_by if ent_id == "light.bulb_1" else None,
        )
        hass.states.async_set(ent_id, "on")
    return reg


def _entry(options: dict | None = None, *, minor_version: int = 2) -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title="Circuit Light",
        unique_id="switch.relay",
        minor_version=minor_version,
        data={
            CONF_NAME: "Circuit Light",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.bulb_1"],
        },
        options=options or {},
    )


async def test_hiding_leaves_a_user_hide_as_the_users(hass: HomeAssistant) -> None:
    """Finding 3: hiding must not turn the user's own hide into ours."""
    reg = await _two_children(hass, er.RegistryEntryHider.USER)
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert reg.async_get("light.bulb_1").hidden_by == er.RegistryEntryHider.USER
    assert reg.async_get("switch.relay").hidden_by == er.RegistryEntryHider.INTEGRATION

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert reg.async_get("light.bulb_1").hidden_by == er.RegistryEntryHider.USER
    assert reg.async_get("switch.relay").hidden_by is None


async def test_unload_leaves_another_integrations_hide_alone(hass: HomeAssistant) -> None:
    """Finding 3: an entity some other integration hid stays hidden."""
    reg = await _two_children(hass, er.RegistryEntryHider.INTEGRATION)
    entry = _entry()
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert reg.async_get("light.bulb_1").hidden_by == er.RegistryEntryHider.INTEGRATION
    assert reg.async_get("switch.relay").hidden_by is None


async def test_upgrade_adopts_children_hidden_by_older_versions(hass: HomeAssistant) -> None:
    """Entries from before this change never recorded what they hid.

    The one-time migration claims the children they hid, so unloading after an
    upgrade still unhides them.
    """
    reg = await _two_children(hass, er.RegistryEntryHider.INTEGRATION)
    reg.async_update_entity("switch.relay", hidden_by=er.RegistryEntryHider.INTEGRATION)
    entry = _entry(minor_version=1)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.minor_version == 2

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert reg.async_get("light.bulb_1").hidden_by is None
    assert reg.async_get("switch.relay").hidden_by is None
