from __future__ import annotations

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.circuit_light.const import (
    CONF_BULB_ENTITIES,
    CONF_HIDE_CHILD_ENTITIES,
    CONF_NAME,
    CONF_POWER_ENTITY,
    DOMAIN,
)


async def test_config_flow_success(hass: HomeAssistant) -> None:
    hass.states.async_set("switch.relay", "off")
    hass.states.async_set("light.bulb_1", "on")
    hass.states.async_set("light.bulb_2", "on")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    assert result["type"] == "form"

    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_NAME: "My Circuit",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.bulb_1", "light.bulb_2"],
        },
    )
    assert result2["type"] == "create_entry"
    assert result2["title"] == "My Circuit"


async def test_config_flow_invalid_power_entity(hass: HomeAssistant) -> None:
    hass.states.async_set("light.bulb_1", "on")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_NAME: "My Circuit",
            CONF_POWER_ENTITY: "switch.missing",
            CONF_BULB_ENTITIES: ["light.bulb_1"],
        },
    )
    assert result2["type"] == "form"
    assert result2["errors"] is not None
    assert result2["errors"]["base"] == "invalid_power_entity"


async def test_config_flow_invalid_bulb_entity(hass: HomeAssistant) -> None:
    hass.states.async_set("switch.relay", "off")

    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    result2 = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            CONF_NAME: "My Circuit",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.missing"],
        },
    )
    assert result2["type"] == "form"
    assert result2["errors"] is not None
    assert result2["errors"]["base"] == "invalid_bulb_entities"


async def test_options_flow_updates_entry(
    hass: HomeAssistant, setup_integration: MockConfigEntry
) -> None:
    entry = setup_integration

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] == "form"

    result2 = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {
            CONF_NAME: "Updated Circuit",
            CONF_POWER_ENTITY: "switch.relay",
            CONF_BULB_ENTITIES: ["light.bulb_1"],
            CONF_HIDE_CHILD_ENTITIES: False,
        },
    )
    assert result2["type"] == "create_entry"
    await hass.async_block_till_done()

    updated = hass.config_entries.async_get_entry(entry.entry_id)
    assert updated is not None
    assert updated.data[CONF_NAME] == "Updated Circuit"
    assert updated.data[CONF_BULB_ENTITIES] == ["light.bulb_1"]
    assert updated.options[CONF_HIDE_CHILD_ENTITIES] is False
