"""Effects against bulbs that answer slowly, the way a busy radio does.

A fake light service with one shared lock stands in for a Zigbee coordinator or a
congested Wi-Fi network: commands to the bulbs go out one at a time, each taking
`per_cmd` seconds. The effect runs for a while, the task is cancelled (as turning
the Circuit Light off does), and the test checks nothing keeps arriving.
"""

from __future__ import annotations

import asyncio
import time

import pytest
from homeassistant.core import HomeAssistant, ServiceCall

from custom_components.circuit_light import effects as fx


async def _run_on_slow_radio(
    hass: HomeAssistant, effect: str, per_cmd: float, run_for: float
) -> tuple[int, float]:
    lock = asyncio.Lock()
    queued = [0]

    async def handle(call: ServiceCall) -> None:
        queued[0] += 1
        try:
            async with lock:
                await asyncio.sleep(per_cmd)
        finally:
            queued[0] -= 1

    hass.services.async_register("light", "turn_on", handle)
    hass.services.async_register("light", "turn_off", handle)
    ids = tuple(f"light.b{i}" for i in range(4))
    for bulb in ids:
        hass.states.async_set(bulb, "on")

    task = hass.async_create_task(
        fx.async_run_effect(hass, effect_name=effect, bulb_entity_ids=ids)
    )
    await asyncio.sleep(run_for)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    backlog = queued[0]
    t_stop = time.monotonic()
    while queued[0]:  # noqa: ASYNC110 - polling a test counter is fine here
        await asyncio.sleep(0.05)
    return backlog, time.monotonic() - t_stop


@pytest.mark.parametrize("effect", ["Colour Cycle", "Rainbow Chase", "Strobe", "Police"])
async def test_effect_does_not_build_a_backlog_on_a_slow_radio(
    hass: HomeAssistant, effect: str
) -> None:
    """Off means off: once cancelled, at most one frame is still on the radio."""
    backlog, drain = await _run_on_slow_radio(hass, effect, per_cmd=0.1, run_for=3)
    assert backlog <= 4, f"{backlog} commands still queued at turn off"
    assert drain < 1.0, f"bulbs kept changing for {drain:.1f} s after turn off"


async def test_late_frame_cannot_land_after_the_effect_stops(hass: HomeAssistant) -> None:
    """Review finding 7: one call to several real light entities, cancelled mid-frame.

    Home Assistant fans a multi-entity call out per entity. Cancelling the effect,
    or the frame timing out, must cancel those per-entity calls too, so nothing
    from the old frame lands after a new command.
    """
    from homeassistant.components.light import ColorMode, LightEntity
    from homeassistant.setup import async_setup_component
    from pytest_homeassistant_custom_component.common import setup_test_component_platform

    landed: list[str] = []

    class SlowBulb(LightEntity):
        _attr_color_mode = ColorMode.HS
        _attr_supported_color_modes = {ColorMode.HS}
        _attr_should_poll = False
        _attr_is_on = True

        def __init__(self, name: str) -> None:
            self._attr_unique_id = name
            self._attr_name = name

        async def async_turn_on(self, **kwargs: object) -> None:
            await asyncio.sleep(0.5)
            landed.append(self.entity_id)

        async def async_turn_off(self, **kwargs: object) -> None:
            await asyncio.sleep(0.5)
            landed.append(self.entity_id)

    bulbs = [SlowBulb(f"slow {i}") for i in range(3)]
    setup_test_component_platform(hass, "light", bulbs)
    assert await async_setup_component(hass, "light", {"light": {"platform": "test"}})
    await hass.async_block_till_done()
    ids = tuple(b.entity_id for b in bulbs)

    task = hass.async_create_task(
        fx.async_run_effect(hass, effect_name="Colour Cycle", bulb_entity_ids=ids)
    )
    await asyncio.sleep(0.1)  # mid-frame: all three calls in flight
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    await asyncio.sleep(1.0)
    assert landed == []


async def test_runner_backs_off_after_a_timed_out_frame(
    hass: HomeAssistant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After a frame times out the runner waits CALL_TIMEOUT, not MIN_FRAME."""
    sleeps: list[float] = []
    results = iter([False, True])

    async def fake_send(_hass: HomeAssistant, _calls: object) -> bool:
        return next(results)

    async def fake_sleep(delay: float) -> None:
        sleeps.append(delay)
        if len(sleeps) == 2:
            raise asyncio.CancelledError

    monkeypatch.setattr(fx, "_send_frame", fake_send)
    monkeypatch.setattr(fx.asyncio, "sleep", fake_sleep)
    hass.states.async_set("light.b0", "on")
    with pytest.raises(asyncio.CancelledError):
        await fx.async_run_effect(hass, effect_name="Police", bulb_entity_ids=("light.b0",))
    monkeypatch.undo()
    assert sleeps == [fx.CALL_TIMEOUT, fx.MIN_FRAME]
