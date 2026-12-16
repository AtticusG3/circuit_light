"""Push-updated snapshot of the power entity and bulbs, and the values derived from it.

The coordinator never polls. It reads the current states once at setup and again
whenever the power entity or a bulb changes, and hands the light entity a frozen
snapshot. Everything the Circuit Light reports is a pure function of that snapshot.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any, cast

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_HS_COLOR,
    ATTR_RGB_COLOR,
    ATTR_XY_COLOR,
    ColorMode,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import (
    ATTR_COLOR_TEMP_KELVIN,
    ATTR_COLOR_TEMP_MIREDS,
    CONF_BULB_ENTITIES,
    CONF_POWER_ENTITY,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class BulbSnapshot:
    entity_id: str
    state: str | None
    attributes: dict[str, Any]


@dataclass(frozen=True, slots=True)
class CircuitLightSnapshot:
    power_entity_id: str
    bulb_entity_ids: tuple[str, ...]
    power_state: str | None
    bulbs: tuple[BulbSnapshot, ...]


class CircuitLightCoordinator(DataUpdateCoordinator[CircuitLightSnapshot]):
    """Snapshot the power entity and bulbs on every state change."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass, logger=_LOGGER, name=f"{DOMAIN}-{entry.entry_id}", config_entry=entry
        )
        self._entry = entry
        self.power_entity_id: str = entry.data[CONF_POWER_ENTITY]
        self.bulb_entity_ids: tuple[str, ...] = tuple(entry.data[CONF_BULB_ENTITIES])

    async def async_config_entry_first_refresh(self) -> None:
        await super().async_config_entry_first_refresh()
        # The base class already registers async_shutdown on the entry's unload;
        # the state listener is dropped the same way.
        self._entry.async_on_unload(
            async_track_state_change_event(
                self.hass,
                [self.power_entity_id, *self.bulb_entity_ids],
                self._async_state_changed,
            )
        )

    async def _async_update_data(self) -> CircuitLightSnapshot:
        return self._build_snapshot()

    @callback
    def _async_state_changed(self, _event: Event[EventStateChangedData]) -> None:
        self.async_set_updated_data(self._build_snapshot())

    def _build_snapshot(self) -> CircuitLightSnapshot:
        power = self.hass.states.get(self.power_entity_id)
        bulbs = []
        for entity_id in self.bulb_entity_ids:
            st = self.hass.states.get(entity_id)
            bulbs.append(
                BulbSnapshot(
                    entity_id=entity_id,
                    state=None if st is None else st.state,
                    attributes={} if st is None else dict(st.attributes),
                )
            )
        return CircuitLightSnapshot(
            power_entity_id=self.power_entity_id,
            bulb_entity_ids=self.bulb_entity_ids,
            power_state=None if power is None else power.state,
            bulbs=tuple(bulbs),
        )


# Derived values. Each takes the snapshot (None before the first refresh) and
# ignores bulbs that are missing or unavailable.


def _live_attrs(data: CircuitLightSnapshot | None) -> Iterator[dict[str, Any]]:
    if data is None:
        return
    for bulb in data.bulbs:
        if bulb.state not in (None, STATE_UNAVAILABLE):
            yield bulb.attributes


def _num_pair(value: object) -> tuple[float, float] | None:
    if (
        isinstance(value, (list, tuple))
        and len(value) == 2
        and isinstance(value[0], (int, float))
        and isinstance(value[1], (int, float))
    ):
        return float(value[0]), float(value[1])
    return None


def _mean_pair(pairs: list[tuple[float, float]]) -> tuple[float, float] | None:
    if not pairs:
        return None
    return sum(p[0] for p in pairs) / len(pairs), sum(p[1] for p in pairs) / len(pairs)


def snapshot_is_on(data: CircuitLightSnapshot | None) -> bool:
    return data is not None and data.power_state == STATE_ON


def snapshot_available(data: CircuitLightSnapshot | None) -> bool:
    return data is not None and data.power_state not in (None, STATE_UNAVAILABLE)


def snapshot_brightness(data: CircuitLightSnapshot | None) -> int | None:
    values = [v for a in _live_attrs(data) if isinstance(v := a.get(ATTR_BRIGHTNESS), int)]
    return round(sum(values) / len(values)) if values else None


def snapshot_color_temp_kelvin(data: CircuitLightSnapshot | None) -> int | None:
    """Average colour temperature in kelvin, converting bulbs that only report mireds."""
    values: list[float] = []
    for attrs in _live_attrs(data):
        kelvin = attrs.get(ATTR_COLOR_TEMP_KELVIN)
        mireds = attrs.get(ATTR_COLOR_TEMP_MIREDS)
        if isinstance(kelvin, (int, float)) and kelvin > 0:
            values.append(float(kelvin))
        elif isinstance(mireds, (int, float)) and mireds > 0:
            values.append(1_000_000.0 / float(mireds))
    return round(sum(values) / len(values)) if values else None


def snapshot_min_color_temp_kelvin(data: CircuitLightSnapshot | None) -> int | None:
    values = [v for a in _live_attrs(data) if isinstance(v := a.get("min_color_temp_kelvin"), int)]
    return min(values) if values else None


def snapshot_max_color_temp_kelvin(data: CircuitLightSnapshot | None) -> int | None:
    values = [v for a in _live_attrs(data) if isinstance(v := a.get("max_color_temp_kelvin"), int)]
    return max(values) if values else None


def snapshot_xy_color(data: CircuitLightSnapshot | None) -> tuple[float, float] | None:
    return _mean_pair([p for a in _live_attrs(data) if (p := _num_pair(a.get(ATTR_XY_COLOR)))])


def snapshot_hs_color(data: CircuitLightSnapshot | None) -> tuple[float, float] | None:
    return _mean_pair([p for a in _live_attrs(data) if (p := _num_pair(a.get(ATTR_HS_COLOR)))])


def snapshot_rgb_color(data: CircuitLightSnapshot | None) -> tuple[int, int, int] | None:
    values: list[tuple[int, int, int]] = []
    for attrs in _live_attrs(data):
        rgb = attrs.get(ATTR_RGB_COLOR)
        if (
            isinstance(rgb, (list, tuple))
            and len(rgb) == 3
            and all(isinstance(v, int) for v in rgb)
        ):
            values.append((rgb[0], rgb[1], rgb[2]))
    if not values:
        return None
    n = len(values)
    return (
        round(sum(v[0] for v in values) / n),
        round(sum(v[1] for v in values) / n),
        round(sum(v[2] for v in values) / n),
    )


def snapshot_supported_color_modes(data: CircuitLightSnapshot | None) -> set[ColorMode]:
    out: set[ColorMode] = set()
    for attrs in _live_attrs(data):
        modes = attrs.get("supported_color_modes")
        if isinstance(modes, (list, set, tuple)):
            candidates: list[object] = list(modes)
        else:
            mode = attrs.get("color_mode")
            candidates = [] if mode is None else [mode]
        # Entity attributes carry colour modes as plain strings; they are runtime
        # data, so cast rather than validate.
        out.update(cast(ColorMode, c) for c in candidates)
    return out or {ColorMode.ONOFF}


def snapshot_color_mode(data: CircuitLightSnapshot | None) -> ColorMode:
    modes = [
        cast(ColorMode, m) for a in _live_attrs(data) if (m := a.get("color_mode")) is not None
    ]
    if not modes:
        return ColorMode.ONOFF
    return max(set(modes), key=modes.count)


def snapshot_supported_features(data: CircuitLightSnapshot | None) -> LightEntityFeature:
    if data is None:
        return LightEntityFeature(0)
    features = LightEntityFeature.EFFECT
    for attrs in _live_attrs(data):
        raw = attrs.get("supported_features", 0)
        if isinstance(raw, int):
            features |= LightEntityFeature(raw)
    return features
