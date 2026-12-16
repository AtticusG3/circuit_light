# 0001: Command model: command power and bulbs, derive state from the power entity

[Docs home](../README.md) › [Decisions](../README.md#all-pages) › ADR 0001

Date: 2026-11-13
Status: Accepted in part (points 1-2); points 3-4 superseded 2026-12-16

> **Type:** Explanation (ADR) · **Audience:** developers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

## Context

Circuit Light wraps a power entity (a relay on the circuit) and a set of bulbs into
one virtual light. When the user turns the Circuit Light off, the relay opens and the
bulbs lose power. When power later returns (because the user toggles the Circuit
Light back on, or an automation closes the relay directly) the bulbs come back with
whatever their hardware kept, which is frequently "on at last brightness" even though
the user last commanded off. That flash-back-on is the top complaint pattern for
relay-plus-bulb setups.

The current code already has a command model: entities call services to command the
power entity and the bulbs, and read state only from a push-updated snapshot. What it
does not have is any memory of the last command, so a power restore silently
contradicts the user's last command.

## Decision

1. The Circuit Light's `is_on` and `available` stay **derived** from the live power
   entity state. We do not store or poll them.
2. User actions are **commands**: turn on/off and adjustments are sent to the power
   entity and bulbs via services. State is never written back into the virtual light
   by hand.
3. The coordinator additionally remembers the **last commanded state** (on or off)
   per config entry. When the power entity transitions back to on after having been
   off or unavailable (a power restore), the coordinator **re-asserts** that command
   to the bulbs so bulbs agree with the user's last command.
4. Re-asserting is the default behaviour. A later options entry may turn it off for
   users whose hardware already restores bulbs correctly.

## Consequences

- Bulbs cannot flash back on against the user's last command after a power cut.
- One more piece of runtime state lives in the coordinator (in memory only; nothing
  to migrate, it resets on restart).
- Direct relay automations become safe: they no longer surprise the user with lights
  turning themselves on.

Update 2026-12-16: points 3 and 4 (re-assert) are **superseded and not planned**. Kevyn has
not seen flash-back-on on his circuits, and re-sending "off" after the relay closes would
leave the Circuit Light showing on with the room dark. Points 1 and 2 stand. See
[spec 0001](../specs/0001-power-restore-reassert.md), now shelved.

## See also

- [Architecture](../architecture.md): how the command model shows up in code.
- [Spec 0001](../specs/0001-power-restore-reassert.md): the planned re-assert implementation.
- [Glossary](../../GLOSSARY.md): commanded state, derived state, re-assert.

## Linked from

<!-- backlinks:start -->
- [0004: Wait for the bulbs after closing the relay](../tickets/0004-wait-for-bulbs-after-power-on.md)
- [Architecture](../architecture.md)
- [Circuit Light docs](../README.md)
- [circuit_light](../../AGENTS.md)
- [Domain Docs](../agents/domain.md)
- [Spec 0001: Re-assert the last command after a power restore](../specs/0001-power-restore-reassert.md)
<!-- backlinks:end -->
