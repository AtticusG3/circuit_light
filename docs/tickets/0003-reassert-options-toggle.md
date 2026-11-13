# 0003: Options toggle for re-assert after power restore

Parent: docs/specs/0001-power-restore-reassert.md

**What to build:** Users whose bulbs already restore correctly can turn re-asserting
off. The options flow gains a "Re-assert after power restore" boolean, default on,
stored in the entry's options (not its data). Changing it reloads the entry and the
new value takes effect without re-adding the integration. Demo: untick the option,
cycle the relay, bulbs keep hardware behavior; tick it again, the re-assert comes
back.

**Blocked by:** 0002 (re-assert behavior must exist before it can be switched).

**Status:** ready-for-agent

## Acceptance criteria

- [ ] Options flow shows the toggle, defaulting to on; saving persists it in the
      entry's options.
- [ ] With the option off, power restore performs no bulb commands.
- [ ] With the option on, behavior matches ticket 0002 exactly.
- [ ] Changing the option takes effect on the automatic reload, no manual
      re-setup.
- [ ] Config-flow/options tests cover the default, the off path, and reload
      pickup; existing options tests still pass.
- [ ] The option is documented in the integration's strings and translation files.
