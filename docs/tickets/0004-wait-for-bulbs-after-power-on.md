# 0004: Wait for the bulbs after closing the relay

Parent: none (from the 2026-12-16 audit, finding 10)

[Docs home](../README.md) › Plans

> **Type:** Plan (ticket) · **Audience:** implementers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

**What to build:** When the Circuit Light is turned on from off, `light.py` closes the
relay (`blocking=False`) and sends `turn_on` with brightness or colour to the bulbs
straight away. Bulbs that were unpowered are still booting or rejoining (Zigbee a few
seconds, Wi-Fi up to 10 s or more), so that command is usually lost and the bulbs come
up at whatever they kept. Make the Circuit Light wait for the bulbs to report back
(state no longer `unavailable`) before it sends them anything, with a timeout.

**Status:** needs-info. Unproven: the behaviour has not been seen on real bulbs yet.
Confirm on Kevyn's Zigbee and Wi-Fi circuits before building.

**Blocked by:** None.

## How to confirm first

1. With the Circuit Light off for at least a minute, call `light.turn_on` on it with
   `brightness_pct: 20`.
2. Check whether the bulbs come up at 20%. Repeat for a Zigbee circuit and a Wi-Fi
   circuit. If they already do, close this ticket.

## Acceptance criteria

- [ ] Turning on from off with brightness, colour or an effect waits until every bulb
      is available (or a timeout, default 15 s), then sends the command once.
- [ ] Turning on while the relay is already on sends to the bulbs at once, as today.
- [ ] A bulb that never comes back is skipped after the timeout and logged, and does
      not hold up the others.
- [ ] A turn-off, or a new turn-on, during the wait cancels the pending command.
- [ ] Tests drive it through the public service with bulbs that go unavailable and
      come back after a delay, and the golden command files show the change.

## See also

- [Architecture](../architecture.md): the command flow this changes.
- [ADR 0001](../adr/0001-command-model-and-derived-state.md): commands out, state derived.

## Linked from

<!-- backlinks:start -->
- [Architecture](../architecture.md)
- [Circuit Light docs](../README.md)
<!-- backlinks:end -->
