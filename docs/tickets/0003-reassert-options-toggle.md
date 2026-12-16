# 0003: Options toggle for re-assert after power restore

Parent: docs/specs/0001-power-restore-reassert.md

[Docs home](../README.md) › Plans

> **Type:** Plan (ticket) · **Audience:** implementers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

**What to build:** Users whose bulbs already restore correctly can turn re-asserting
off. The options flow gains a "Re-assert after power restore" boolean, default on,
stored in the entry's options (not its data). Changing it reloads the entry and the
new value takes effect without re-adding the integration. Demo: untick the option,
cycle the relay, bulbs keep hardware behaviour; tick it again, the re-assert comes
back.

**Blocked by:** 0002 (re-assert behaviour must exist before it can be switched).

**Status:** shelved

> [!NOTE]
> **Shelved 2026-12-16.** Written by an unattended planning run that assumed
> flash-back-on was the top complaint. Kevyn has not seen it on his circuits, and
> re-sending "off" after the relay closes would leave the Circuit Light showing on
> while the room is dark. Kept for the record; not planned.

## Acceptance criteria

- [ ] Options flow shows the toggle, defaulting to on; saving persists it in the
      entry's options.
- [ ] With the option off, power restore performs no bulb commands.
- [ ] With the option on, behaviour matches ticket 0002 exactly.
- [ ] Changing the option takes effect on the automatic reload, no manual
      re-setup.
- [ ] Config-flow/options tests cover the default, the off path, and reload
      pickup; existing options tests still pass.
- [ ] The option is documented in the integration's strings and translation files.

## See also

- [Spec 0001](../specs/0001-power-restore-reassert.md): the spec this ticket implements.
- [Ticket 0002](0002-reassert-after-power-restore.md): the behaviour this toggle switches.

## Linked from

<!-- backlinks:start -->
- [0002: Re-assert the last command after a power restore](0002-reassert-after-power-restore.md)
- [Circuit Light docs](../README.md)
- [Spec 0001: Re-assert the last command after a power restore](../specs/0001-power-restore-reassert.md)
<!-- backlinks:end -->
