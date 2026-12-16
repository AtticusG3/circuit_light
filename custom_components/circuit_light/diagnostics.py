"""Diagnostics download for a Circuit Light entry.

Nothing here is secret (entity IDs and their states), so nothing is redacted.
"""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from . import CircuitLightConfigEntry
from .const import CONF_BULB_ENTITIES, CONF_NAME, CONF_POWER_ENTITY


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: CircuitLightConfigEntry
) -> dict[str, Any]:
    entity_reg = er.async_get(hass)
    coordinator = getattr(entry, "runtime_data", None)
    bulbs: list[str] = entry.data.get(CONF_BULB_ENTITIES, [])
    return {
        "entry": {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "data": {
                CONF_NAME: entry.data.get(CONF_NAME),
                CONF_POWER_ENTITY: entry.data.get(CONF_POWER_ENTITY),
                CONF_BULB_ENTITIES: bulbs,
            },
            "options": dict(entry.options),
        },
        "entity_registry": {
            "power_entity_exists": entity_reg.async_get(entry.data.get(CONF_POWER_ENTITY, ""))
            is not None,
            "bulb_entities_exist": {ent: entity_reg.async_get(ent) is not None for ent in bulbs},
        },
        "coordinator": {
            "last_update_success": getattr(coordinator, "last_update_success", None),
            "data": getattr(coordinator, "data", None),
        },
    }
