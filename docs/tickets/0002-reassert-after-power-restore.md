# 0002: Re-assert the last command after a power restore

Parent: docs/specs/0001-power-restore-reassert.md

[Docs home](../README.md) › Plans

> **Type:** Plan (ticket) · **Audience:** implementers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

**What to build:** After a power cut (power entity off or unavailable), the Circuit
Light remembers what the user last commanded. When the power entity returns to on,
the coordinator re-asserts that command to the bulbs: the remembered on/off, plus
the last brightness/color adjustments in force at command time. Demo: turn the
Circuit Light off, force the power entity unavailable, then set it back on: the
bulbs receive a turn-off instead of being left at hardware-default on.

**Blocked by:** 0001 (one snapshot builder).

**Status:** shelved

> [!NOTE]
> **Shelved 2026-12-16.** Written by an unattended planning run that assumed
> flash-back-on was the top complaint. Kevyn has not seen it on his circuits, and
> re-sending "off" after the relay closes would leave the Circuit Light showing on
> while the room is dark. Kept for the record; not planned.

## Acceptance criteria

- [ ] Remembered command updates on every user command (on, off, adjustment,
      effect start/stop).
- [ ] Power restore (off or unavailable → on) sends the remembered command to the
      bulbs in the same event-loop turn as the state change.
- [ ] A remembered off restores bulbs off; a remembered on restores bulbs on with
      the last brightness/color, plain on when none was set.
- [ ] A running effect at command time re-asserts plain on, never restarts the
      animation.
- [ ] No re-assert fires at setup or on the first refresh; only on a real
      off/unavailable → on transition.
- [ ] Each Circuit Light entry remembers its own command independently.
- [ ] Coordinator/light tests cover: off restore, on restore with adjustments,
      unavailable → on, no transition no-op, and two entries not cross-talking.

## See also

- [Spec 0001](../specs/0001-power-restore-reassert.md): the spec this ticket implements.
- [Ticket 0001](0001-single-snapshot-builder.md): the prefactor this ticket is blocked by.
- [Ticket 0003](0003-reassert-options-toggle.md): the opt-out toggle that follows.

## Linked from

<!-- backlinks:start -->
- [0001: One snapshot builder in the coordinator](0001-single-snapshot-builder.md)
- [0003: Options toggle for re-assert after power restore](0003-reassert-options-toggle.md)
- [Circuit Light docs](../README.md)
- [Spec 0001: Re-assert the last command after a power restore](../specs/0001-power-restore-reassert.md)
<!-- backlinks:end -->
