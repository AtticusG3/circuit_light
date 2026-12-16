"""Characterisation of the options flow and child hiding, through the real flow.

Records, for each scenario, which entities end up hidden and what the entry holds.
Today's output includes two known bugs (turning hiding off does not unhide;
repointing leaves the old entity hidden). They are pinned on purpose so the fix
commits show up as a golden diff rather than a silent change.
"""

from __future__ import annotations

from typing import Any

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.circuit_light.const import (
    CONF_BULB_ENTITIES,
    CONF_HIDE_CHILD_ENTITIES,
    CONF_NAME,
    CONF_POWER_ENTITY,
    DOMAIN,
)

from .test_characterisation import _check

CHILDREN = ("switch.relay", "switch.relay_2", "light.bulb_1", "light.bulb_2", "light.bulb_3")


async def _setup(hass: HomeAssistant, options: dict[str, Any]) -> MockConfigEntry:
    assert await async_setup_component(hass, "homeassistant", {})
    reg = er.async_get(hass)
    for ent_id in CHILDREN:
        domain, object_id = ent_id.split(".", 1)
        reg.async_get_or_create(domain, "test", unique_id=ent_id, suggested_object_id=object_id)
        hass.states.async_set(ent_id, "on")
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Circuit Light",
        unique_id="switch.relay",
        data={
            CONF_NAME: "Circuit Light",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.bulb_1", "light.bulb_2"],
        },
        options=options,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _snapshot(hass: HomeAssistant, entry: MockConfigEntry) -> dict[str, Any]:
    reg = er.async_get(hass)
    hidden = {}
    for ent_id in CHILDREN:
        reg_entry = reg.async_get(ent_id)
        assert reg_entry is not None
        hidden[ent_id] = None if reg_entry.hidden_by is None else str(reg_entry.hidden_by)
    return {
        "hidden_by": hidden,
        "data": dict(entry.data),
        "options": dict(entry.options),
        "title": entry.title,
        "state": str(entry.state),
    }


SCENARIOS: list[tuple[str, dict[str, Any], dict[str, Any]]] = [
    (
        "hide_on_to_off",
        {},
        {
            CONF_NAME: "Circuit Light",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.bulb_1", "light.bulb_2"],
            CONF_HIDE_CHILD_ENTITIES: False,
        },
    ),
    (
        "hide_off_to_on",
        {CONF_HIDE_CHILD_ENTITIES: False},
        {
            CONF_NAME: "Circuit Light",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.bulb_1", "light.bulb_2"],
            CONF_HIDE_CHILD_ENTITIES: True,
        },
    ),
    (
        "repoint_power_and_drop_bulb",
        {},
        {
            CONF_NAME: "Renamed",
            CONF_POWER_ENTITY: "switch.relay_2",
            CONF_BULB_ENTITIES: ["light.bulb_1", "light.bulb_3"],
            CONF_HIDE_CHILD_ENTITIES: True,
        },
    ),
]


@pytest.mark.parametrize(("label", "start", "submit"), SCENARIOS, ids=[s[0] for s in SCENARIOS])
async def test_options_flow_matches_golden(
    hass: HomeAssistant, label: str, start: dict[str, Any], submit: dict[str, Any]
) -> None:
    entry = await _setup(hass, start)
    before = _snapshot(hass, entry)

    flow = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(flow["flow_id"], submit)
    assert result["type"] == "create_entry"
    await hass.async_block_till_done()
    after_save = _snapshot(hass, entry)

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    after_unload = _snapshot(hass, entry)

    _check(
        f"options_{label}",
        {"before": before, "after_save": after_save, "after_unload": after_unload},
    )
