"""Circuit Light: one virtual light over a power entity (relay) and its bulbs."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import CONF_BULB_ENTITIES, CONF_HIDE_CHILD_ENTITIES, CONF_POWER_ENTITY, PLATFORMS
from .coordinator import CircuitLightCoordinator

type CircuitLightConfigEntry = ConfigEntry[CircuitLightCoordinator]


def _child_entity_ids(entry: ConfigEntry) -> list[str]:
    return [entry.data[CONF_POWER_ENTITY], *entry.data[CONF_BULB_ENTITIES]]


def _should_hide_children(entry: ConfigEntry) -> bool:
    return bool(entry.options.get(CONF_HIDE_CHILD_ENTITIES, True))


def _apply_child_hidden_state(hass: HomeAssistant, entry: ConfigEntry, *, hide: bool) -> None:
    entity_reg = er.async_get(hass)
    for ent_id in _child_entity_ids(entry):
        reg_entry = entity_reg.async_get(ent_id)
        if reg_entry is None:
            continue
        if hide and reg_entry.hidden_by != er.RegistryEntryHider.INTEGRATION:
            entity_reg.async_update_entity(ent_id, hidden_by=er.RegistryEntryHider.INTEGRATION)
        elif not hide and reg_entry.hidden_by == er.RegistryEntryHider.INTEGRATION:
            # Only unhide what an integration hid; leave user choices alone.
            entity_reg.async_update_entity(ent_id, hidden_by=None)


async def async_setup_entry(hass: HomeAssistant, entry: CircuitLightConfigEntry) -> bool:
    coordinator = CircuitLightCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    if _should_hide_children(entry):
        _apply_child_hidden_state(hass, entry, hide=True)
    return True


def release_children(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Unhide the children this entry hid, using the entry's current settings.

    Call before changing which entities the entry points at, so the old ones are
    not left hidden with nothing to unhide them.
    """
    if _should_hide_children(entry):
        _apply_child_hidden_state(hass, entry, hide=False)


async def async_unload_entry(hass: HomeAssistant, entry: CircuitLightConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    await entry.runtime_data.async_shutdown()
    release_children(hass, entry)
    return True
