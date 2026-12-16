"""Circuit Light: one virtual light over a power entity (relay) and its bulbs."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import (
    CONF_BULB_ENTITIES,
    CONF_HIDE_CHILD_ENTITIES,
    CONF_POWER_ENTITY,
    DOMAIN,
    PLATFORMS,
)
from .coordinator import CircuitLightCoordinator

type CircuitLightConfigEntry = ConfigEntry[CircuitLightCoordinator]


def _child_entity_ids(entry: ConfigEntry) -> list[str]:
    return [entry.data[CONF_POWER_ENTITY], *entry.data[CONF_BULB_ENTITIES]]


def _should_hide_children(entry: ConfigEntry) -> bool:
    return bool(entry.options.get(CONF_HIDE_CHILD_ENTITIES, True))


# hidden_by only says "an integration", not which one, so each entity this entry
# hides is also tagged with the entry's ID in its registry options. Only tagged
# entities are ever unhidden.
_HID_KEY = "hidden_by_entry"


def _hid_it(reg_entry: er.RegistryEntry, entry: ConfigEntry) -> bool:
    ours = reg_entry.options.get(DOMAIN)
    return ours is not None and ours.get(_HID_KEY) == entry.entry_id


def _hide_children(hass: HomeAssistant, entry: ConfigEntry) -> None:
    reg = er.async_get(hass)
    for ent_id in _child_entity_ids(entry):
        reg_entry = reg.async_get(ent_id)
        if reg_entry is None or (reg_entry.hidden_by is not None and not _hid_it(reg_entry, entry)):
            continue  # missing, or already hidden by the user or someone else
        reg.async_update_entity(ent_id, hidden_by=er.RegistryEntryHider.INTEGRATION)
        reg.async_update_entity_options(ent_id, DOMAIN, {_HID_KEY: entry.entry_id})


def release_children(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Unhide the children this entry hid, and only those.

    Call before changing which entities the entry points at, so the old ones are
    not left hidden with nothing to unhide them.
    """
    reg = er.async_get(hass)
    for ent_id in _child_entity_ids(entry):
        reg_entry = reg.async_get(ent_id)
        if reg_entry is None or not _hid_it(reg_entry, entry):
            continue
        reg.async_update_entity_options(ent_id, DOMAIN, None)
        if reg_entry.hidden_by == er.RegistryEntryHider.INTEGRATION:
            reg.async_update_entity(ent_id, hidden_by=None)


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """1.1 -> 1.2: tag the children older versions hid, so they can be released."""
    if entry.version == 1 and entry.minor_version < 2:
        if _should_hide_children(entry):
            reg = er.async_get(hass)
            for ent_id in _child_entity_ids(entry):
                reg_entry = reg.async_get(ent_id)
                if reg_entry is not None and reg_entry.hidden_by == er.RegistryEntryHider.INTEGRATION:
                    reg.async_update_entity_options(ent_id, DOMAIN, {_HID_KEY: entry.entry_id})
        hass.config_entries.async_update_entry(entry, minor_version=2)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: CircuitLightConfigEntry) -> bool:
    coordinator = CircuitLightCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    if _should_hide_children(entry):
        _hide_children(hass, entry)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: CircuitLightConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    release_children(hass, entry)
    return True
