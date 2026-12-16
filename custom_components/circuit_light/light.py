"""The Circuit Light entity: commands go out as service calls, state comes back
from the coordinator's snapshot."""

from __future__ import annotations

import asyncio
from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_NAME,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_EFFECT,
    ATTR_HS_COLOR,
    ATTR_RGB_COLOR,
    ATTR_TRANSITION,
    ATTR_XY_COLOR,
    DEFAULT_MAX_KELVIN,
    DEFAULT_MIN_KELVIN,
    EFFECT_OFF,
    ColorMode,
    LightEntity,
    LightEntityFeature,
    filter_turn_on_params,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import slugify

from . import CircuitLightConfigEntry
from .const import CONF_NAME, DOMAIN
from .coordinator import (
    CircuitLightCoordinator,
    snapshot_available,
    snapshot_brightness,
    snapshot_color_mode,
    snapshot_color_temp_kelvin,
    snapshot_hs_color,
    snapshot_is_on,
    snapshot_max_color_temp_kelvin,
    snapshot_min_color_temp_kelvin,
    snapshot_rgb_color,
    snapshot_supported_color_modes,
    snapshot_supported_features,
    snapshot_xy_color,
)
from .effects import EFFECT_LIST, async_run_effect

PARALLEL_UPDATES = 1

# turn_on parameters that are forwarded to the bulbs; anything else is a bare turn on.
ADJUSTMENTS = (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_NAME,
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_HS_COLOR,
    ATTR_RGB_COLOR,
    ATTR_TRANSITION,
    ATTR_XY_COLOR,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CircuitLightConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([CircuitLight(entry, entry.runtime_data)])


class CircuitLight(CoordinatorEntity[CircuitLightCoordinator], LightEntity):
    _attr_has_entity_name = False

    def __init__(
        self, entry: CircuitLightConfigEntry, coordinator: CircuitLightCoordinator
    ) -> None:
        self.entry = entry
        super().__init__(coordinator)
        # The unique_id is the power entity picked at setup, so the registry entry is stable.
        self._attr_unique_id = entry.unique_id or entry.entry_id
        self._attr_suggested_object_id = slugify(self.name or entry.title or entry.entry_id)
        self._attr_effect: str | None = None
        self._effect_task: asyncio.Task[None] | None = None

    # State: everything is read from the snapshot.

    @property
    def name(self) -> str | None:
        return self.entry.data.get(CONF_NAME) or self.entry.title

    @property
    def is_on(self) -> bool:
        return snapshot_is_on(self.coordinator.data)

    @property
    def available(self) -> bool:
        return snapshot_available(self.coordinator.data)

    @property
    def brightness(self) -> int | None:
        return snapshot_brightness(self.coordinator.data)

    @property
    def color_temp_kelvin(self) -> int | None:
        return snapshot_color_temp_kelvin(self.coordinator.data)

    @property
    def min_color_temp_kelvin(self) -> int:
        value = snapshot_min_color_temp_kelvin(self.coordinator.data)
        return DEFAULT_MIN_KELVIN if value is None else value

    @property
    def max_color_temp_kelvin(self) -> int:
        value = snapshot_max_color_temp_kelvin(self.coordinator.data)
        return DEFAULT_MAX_KELVIN if value is None else value

    @property
    def hs_color(self) -> tuple[float, float] | None:
        return snapshot_hs_color(self.coordinator.data)

    @property
    def xy_color(self) -> tuple[float, float] | None:
        return snapshot_xy_color(self.coordinator.data)

    @property
    def rgb_color(self) -> tuple[int, int, int] | None:
        return snapshot_rgb_color(self.coordinator.data)

    @property
    def color_mode(self) -> ColorMode:
        if self._attr_effect is not None:
            # An effect overwrites any adjustment, so report on/off only while it runs.
            return ColorMode.ONOFF
        return snapshot_color_mode(self.coordinator.data)

    @property
    def supported_color_modes(self) -> set[ColorMode]:
        return snapshot_supported_color_modes(self.coordinator.data)

    @property
    def supported_features(self) -> LightEntityFeature:
        return snapshot_supported_features(self.coordinator.data)

    @property
    def effect_list(self) -> list[str]:
        return list(EFFECT_LIST)

    @property
    def effect(self) -> str:
        return self._attr_effect or EFFECT_OFF

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=self.entry.title,
            manufacturer="Circuit Light",
            model="Virtual Circuit Light",
        )

    # Commands.

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._call_power("turn_on")
        await self._async_cancel_effect_task()

        effect = kwargs.get(ATTR_EFFECT)
        if effect == EFFECT_OFF:
            return
        if effect is not None:
            self._attr_effect = effect
            self._effect_task = self.hass.async_create_background_task(
                self._run_effect(effect), name=f"{DOMAIN} effect: {effect}"
            )
        else:
            data = (
                filter_turn_on_params(self, kwargs)
                if any(key in kwargs for key in ADJUSTMENTS)
                else {}
            )
            await self.hass.services.async_call(
                "light",
                "turn_on",
                {**data, "entity_id": list(self.coordinator.bulb_entity_ids)},
                blocking=False,
            )
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._async_cancel_effect_task()
        # Power only: the relay opens and the bulbs lose power.
        await self._call_power("turn_off")
        self.async_write_ha_state()

    async def async_will_remove_from_hass(self) -> None:
        await super().async_will_remove_from_hass()
        await self._async_cancel_effect_task()

    async def _call_power(self, service: str) -> None:
        power = self.coordinator.power_entity_id
        await self.hass.services.async_call(
            power.split(".", 1)[0], service, {"entity_id": power}, blocking=False
        )

    async def _run_effect(self, effect_name: str) -> None:
        try:
            await async_run_effect(
                self.hass,
                effect_name=effect_name,
                bulb_entity_ids=self.coordinator.bulb_entity_ids,
            )
        except asyncio.CancelledError:
            pass

    async def _async_cancel_effect_task(self) -> None:
        """Cancel an in-flight effect and wait for it to stop."""
        task = self._effect_task
        if task is None:
            return
        self._effect_task = None
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        if self._attr_effect is not None:
            self._attr_effect = None
            self.async_write_ha_state()
