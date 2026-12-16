"""Record what an effect does, tick by tick, without real time passing.

An effect is an endless loop of service calls and sleeps. The recorder swaps the
effects module's ``asyncio`` for one whose ``sleep`` only logs, swaps the service
registry's ``async_call`` for one that only logs, and pins ``random`` to a seeded
generator. It runs the effect until it has slept ``max_sleeps`` times and returns
the ordered steps.
"""

from __future__ import annotations

import asyncio
import random
from types import SimpleNamespace
from typing import Any

import pytest
from homeassistant.core import HomeAssistant

from custom_components.circuit_light import effects as effects_mod

Step = list[Any]


class _Stop(Exception):
    pass


async def record_effect(
    hass: HomeAssistant,
    monkeypatch: pytest.MonkeyPatch,
    effect_name: str,
    bulbs: tuple[str, ...],
    *,
    max_sleeps: int = 12,
) -> list[Step]:
    trace: list[Step] = []
    sleeps = 0

    async def fake_sleep(delay: float) -> None:
        nonlocal sleeps
        trace.append(["sleep", round(float(delay), 4)])
        sleeps += 1
        if sleeps >= max_sleeps:
            raise _Stop

    async def fake_call(
        _self: object,
        domain: str,
        service: str,
        service_data: dict[str, Any] | None = None,
        **_kwargs: Any,
    ) -> None:
        data = {
            k: (list(v) if isinstance(v, tuple) else v)
            for k, v in (service_data or {}).items()
        }
        trace.append(["call", domain, service, data])

    monkeypatch.setattr(
        effects_mod,
        "asyncio",
        SimpleNamespace(
            sleep=fake_sleep,
            CancelledError=asyncio.CancelledError,
            gather=asyncio.gather,
            wait_for=asyncio.wait_for,
        ),
    )
    monkeypatch.setattr(effects_mod, "random", random.Random(1234))
    monkeypatch.setattr(type(hass.services), "async_call", fake_call)
    try:
        await effects_mod.async_run_effect(
            hass, effect_name=effect_name, bulb_entity_ids=bulbs
        )
    except _Stop:
        pass
    return trace
