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


@pytest.mark.xfail(strict=True, reason="fire-and-forget effects queue without limit (fixed next commit)")
@pytest.mark.parametrize("effect", ["Colour Cycle", "Rainbow Chase", "Strobe", "Police"])
async def test_effect_does_not_build_a_backlog_on_a_slow_radio(
    hass: HomeAssistant, effect: str
) -> None:
    """Off means off: once cancelled, at most one frame is still on the radio."""
    backlog, drain = await _run_on_slow_radio(hass, effect, per_cmd=0.1, run_for=3)
    assert backlog <= 4, f"{backlog} commands still queued at turn off"
    assert drain < 1.0, f"bulbs kept changing for {drain:.1f} s after turn off"
