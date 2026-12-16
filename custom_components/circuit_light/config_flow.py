"""Setup and options flows: pick a power entity and the bulbs it feeds."""

from __future__ import annotations

from typing import Any

import probatio as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers import selector

from . import release_children
from .const import (
    CONF_BULB_ENTITIES,
    CONF_HIDE_CHILD_ENTITIES,
    CONF_NAME,
    CONF_POWER_ENTITY,
    DOMAIN,
)

POWER_SELECTOR = selector.EntitySelector(selector.EntitySelectorConfig(domain=["switch", "light"]))
BULBS_SELECTOR = selector.EntitySelector(
    selector.EntitySelectorConfig(domain=["light"], multiple=True)
)


def _validation_error(hass: HomeAssistant, power: str, bulbs: list[str]) -> str | None:
    """Return the form error key if any selected entity does not exist."""
    reg = er.async_get(hass)

    def exists(entity_id: str) -> bool:
        return reg.async_get(entity_id) is not None or hass.states.get(entity_id) is not None

    if not exists(power):
        return "invalid_power_entity"
    if not all(exists(b) for b in bulbs):
        return "invalid_bulb_entities"
    return None


class CircuitLightConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    MINOR_VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            power = user_input[CONF_POWER_ENTITY]
            bulbs = list(user_input[CONF_BULB_ENTITIES])
            if error := _validation_error(self.hass, power, bulbs):
                errors["base"] = error
            else:
                await self.async_set_unique_id(power)
                self._abort_if_unique_id_configured()
                name = user_input[CONF_NAME].strip()
                return self.async_create_entry(
                    title=name,
                    data={CONF_NAME: name, CONF_POWER_ENTITY: power, CONF_BULB_ENTITIES: bulbs},
                )

        data_schema = vol.Schema(
            {
                vol.Required(CONF_NAME): str,
                vol.Required(CONF_POWER_ENTITY): POWER_SELECTOR,
                vol.Required(CONF_BULB_ENTITIES): BULBS_SELECTOR,
            }
        )
        return self.async_show_form(step_id="user", data_schema=data_schema, errors=errors)

    @staticmethod
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        return OptionsFlowHandler()


class OptionsFlowHandler(config_entries.OptionsFlow):
    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            # This integration's core settings live in entry.data, so the options
            # flow edits data as well as options.
            power = user_input[CONF_POWER_ENTITY]
            bulbs = list(user_input[CONF_BULB_ENTITIES])
            if error := _validation_error(self.hass, power, bulbs):
                errors["base"] = error
            else:
                entry = self.config_entry
                name = user_input[CONF_NAME].strip()
                new_options = {
                    **entry.options,
                    CONF_HIDE_CHILD_ENTITIES: bool(user_input.get(CONF_HIDE_CHILD_ENTITIES, True)),
                }
                # Unhide under the old settings first: once data and options change,
                # nothing else knows which entities this entry hid.
                release_children(self.hass, entry)
                self.hass.config_entries.async_update_entry(
                    entry,
                    title=name,
                    data={
                        **entry.data,
                        CONF_NAME: name,
                        CONF_POWER_ENTITY: power,
                        CONF_BULB_ENTITIES: bulbs,
                    },
                    options=new_options,
                )
                # The reload re-hides the new children if hiding is on.
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_create_entry(title="", data=new_options)

        data = self.config_entry.data
        data_schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=data.get(CONF_NAME, "")): str,
                vol.Required(
                    CONF_POWER_ENTITY, default=data.get(CONF_POWER_ENTITY, "")
                ): POWER_SELECTOR,
                vol.Required(
                    CONF_BULB_ENTITIES, default=data.get(CONF_BULB_ENTITIES, [])
                ): BULBS_SELECTOR,
                vol.Required(
                    CONF_HIDE_CHILD_ENTITIES,
                    default=bool(self.config_entry.options.get(CONF_HIDE_CHILD_ENTITIES, True)),
                ): bool,
            }
        )
        return self.async_show_form(step_id="init", data_schema=data_schema, errors=errors)
