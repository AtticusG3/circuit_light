"""Built-in bulb effects.

Each effect is a frame function: given the live bulbs and the run state it returns
the service calls for one frame and how long to wait before the next. One runner
loops every effect, so the service calls, pacing and cancellation live in one place.
"""

from __future__ import annotations

import asyncio
import logging
import random
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from homeassistant.const import STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.util.color import color_temperature_mired_to_kelvin

_LOGGER = logging.getLogger(__name__)

Call = tuple[str, str, dict[str, Any]]

# Longest one frame's calls may take before the runner moves on.
CALL_TIMEOUT = 5.0


@dataclass(frozen=True, slots=True)
class Frame:
    """Service calls for one frame, then the wait before the next frame."""

    calls: list[Call]
    wait: float
    advance: bool = True


@dataclass(slots=True)
class RunState:
    """State carried between frames of one effect run."""

    step: int = 0
    extra: dict[str, Any] = field(default_factory=dict)


FrameFn = Callable[[list[str], RunState], Frame]

# Wait used by effects that pause while no bulb is available.
IDLE = Frame([], 0.5, advance=False)


def _on(entity_id: str, **data: Any) -> Call:
    return ("turn_on", entity_id, data)


def _off(entity_id: str) -> Call:
    return ("turn_off", entity_id, {})


def _christmas_lights(bulbs: list[str], st: RunState) -> Frame:
    colours = [(0, 100), (60, 100), (50, 80), (0, 0)]  # red, green, gold, white
    offset = st.step % len(colours)
    calls = []
    for i, bulb in enumerate(bulbs):
        hue, sat = colours[(i + offset) % len(colours)]
        calls.append(_on(bulb, hs_color=[float(hue), float(sat)]))
    return Frame(calls, 30)


def _colour_cycle(bulbs: list[str], st: RunState) -> Frame:
    hue = st.step % 360
    return Frame([_on(b, hs_color=[float(hue), 100.0]) for b in bulbs], 0.1)


def _rainbow_chase(bulbs: list[str], st: RunState) -> Frame:
    if not bulbs:
        return IDLE
    n = len(bulbs)
    offset = st.step % 360
    calls = [
        _on(b, hs_color=[float(int((i * 360 / n) + offset) % 360), 100.0])
        for i, b in enumerate(bulbs)
    ]
    return Frame(calls, 0.08)


def _colour_wipe(bulbs: list[str], st: RunState) -> Frame:
    if not bulbs:
        return IDLE
    colours = [0, 120, 240]  # red, green, blue
    position = st.extra.get("position", 0)
    colour_index = st.extra.get("colour_index", 0)
    calls = [_off(b) for b in bulbs]
    if position < len(bulbs):
        calls.append(_on(bulbs[position], hs_color=[float(colours[colour_index]), 100.0]))
    position += 1
    if position >= len(bulbs):
        position = 0
        colour_index = (colour_index + 1) % len(colours)
    st.extra.update(position=position, colour_index=colour_index)
    return Frame(calls, 0.3)


def _strobe(bulbs: list[str], st: RunState) -> Frame:
    if st.step % 2 == 0:
        return Frame([_on(b, hs_color=[0, 0], brightness=255) for b in bulbs], 0.1)
    return Frame([_off(b) for b in bulbs], 0.1)


def _candle_flicker(bulbs: list[str], st: RunState) -> Frame:
    if not bulbs:
        return IDLE
    calls = []
    delay = 0.0
    for bulb in bulbs:
        # Warm white, 370-450 mireds, sent in kelvin.
        kelvin = color_temperature_mired_to_kelvin(random.randint(370, 450))
        brightness = random.randint(100, 255)
        delay = random.uniform(0.05, 0.2)
        calls.append(_on(bulb, color_temp_kelvin=kelvin, brightness=brightness))
    return Frame(calls, delay)


def _police(bulbs: list[str], st: RunState) -> Frame:
    if not bulbs:
        return IDLE
    red, blue = [0, 100], [240, 100]
    half = len(bulbs) // 2
    first, second = (red, blue) if st.step % 2 == 0 else (blue, red)
    calls = [_on(b, hs_color=first if i < half else second) for i, b in enumerate(bulbs)]
    return Frame(calls, 0.15)


def _warm_fade(bulbs: list[str], st: RunState) -> Frame:
    if not bulbs:
        return IDLE
    # Cool white (153 mireds) to warm white (450 mireds) and back, sent in kelvin.
    # 250 K steps with a 2 s fade: about 35 s each way.
    low = color_temperature_mired_to_kelvin(450)
    high = color_temperature_mired_to_kelvin(153)
    kelvin = st.extra.get("kelvin", high)
    rising = st.extra.get("rising", False)
    calls = [_on(b, color_temp_kelvin=kelvin, transition=2) for b in bulbs]
    kelvin += 250 if rising else -250
    if kelvin >= high:
        kelvin, rising = high, False
    elif kelvin <= low:
        kelvin, rising = low, True
    st.extra.update(kelvin=kelvin, rising=rising)
    return Frame(calls, 2)


EFFECTS: dict[str, FrameFn] = {
    "Christmas Lights": _christmas_lights,
    "Colour Cycle": _colour_cycle,
    "Rainbow Chase": _rainbow_chase,
    "Colour Wipe": _colour_wipe,
    "Strobe": _strobe,
    "Candle Flicker": _candle_flicker,
    "Police": _police,
    "Warm Fade": _warm_fade,
}
EFFECT_LIST = list(EFFECTS)


def _available_bulbs(hass: HomeAssistant, bulb_entity_ids: tuple[str, ...]) -> list[str]:
    return [
        entity_id
        for entity_id in bulb_entity_ids
        if (state := hass.states.get(entity_id)) is not None and state.state != STATE_UNAVAILABLE
    ]


def group_calls(calls: list[Call]) -> list[tuple[str, list[str], dict[str, Any]]]:
    """Merge calls that send the same service and data into one call per group.

    Bulbs that should show the same thing then get it in one command and change
    together. Order of first appearance is kept, so a frame's turn_offs still go
    before its turn_on.
    """
    groups: dict[tuple[str, str], tuple[str, list[str], dict[str, Any]]] = {}
    for service, entity_id, data in calls:
        key = (service, repr(sorted(data.items())))
        if key not in groups:
            groups[key] = (service, [], data)
        groups[key][1].append(entity_id)
    return list(groups.values())


async def _send_frame(hass: HomeAssistant, calls: list[Call]) -> None:
    """Send one frame and wait for it to land, so commands never pile up.

    A bulb that is slow or errors cannot stall the effect: the frame gives up after
    CALL_TIMEOUT and failures are logged at debug level.
    """
    coros = [
        hass.services.async_call("light", service, {"entity_id": ids, **data}, blocking=True)
        for service, ids, data in group_calls(calls)
    ]
    if not coros:
        return
    try:
        results = await asyncio.wait_for(
            asyncio.gather(*coros, return_exceptions=True), CALL_TIMEOUT
        )
    except TimeoutError:
        _LOGGER.debug("Effect frame took longer than %s s; moving on", CALL_TIMEOUT)
        return
    for result in results:
        if isinstance(result, Exception):
            _LOGGER.debug("Effect call failed: %s", result)


async def async_run_effect(
    hass: HomeAssistant,
    *,
    effect_name: str,
    bulb_entity_ids: tuple[str, ...],
) -> None:
    """Run an effect until the task is cancelled. Unknown names do nothing."""
    frame_fn = EFFECTS.get(effect_name)
    if frame_fn is None:
        return
    st = RunState()
    while True:
        frame = frame_fn(_available_bulbs(hass, bulb_entity_ids), st)
        await _send_frame(hass, frame.calls)
        if frame.advance:
            st.step += 1
        await asyncio.sleep(frame.wait)
