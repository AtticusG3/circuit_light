# 0002: Re-assert the last command after a power restore

Parent: docs/specs/0001-power-restore-reassert.md

**What to build:** After a power cut (power entity off or unavailable), the Circuit
Light remembers what the user last commanded. When the power entity returns to on,
the coordinator re-asserts that command to the bulbs: the remembered on/off, plus
the last brightness/color adjustments in force at command time. Demo: turn the
Circuit Light off, force the power entity unavailable, then set it back on — the
bulbs receive a turn-off instead of being left at hardware-default on.

**Blocked by:** 0001 (one snapshot builder).

**Status:** ready-for-agent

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
