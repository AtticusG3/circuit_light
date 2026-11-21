# Spec 0001: Re-assert the last command after a power restore

Parent: docs/specs source; published from issue #3 (planning chain run unattended).
Status: ready-for-agent

[Docs home](../README.md) › Plans

> **Type:** Plan (spec) · **Audience:** implementers · **Last reviewed:** 2026-11-22 · **Owner:** @kevynwatkins

## Problem Statement

A user turns their Circuit Light off. The relay opens, the bulbs go dark. Later the
relay closes again (the user toggles the light back on, or a separate automation
closes the relay directly). Because smart bulbs default to "on at last brightness"
when they get power, the bulbs come back **on** even though the user's last command
was off. In some setups the bulbs come back as a different colour, or out of sync with
each other. The user has a light that visibly ignores what they last asked for, and
they cannot tell whether the Circuit Light or the bulbs are lying.

The same mismatch bites on Home Assistant restarts and on relays that drop their own
state (going `unavailable`) while the circuit is cut.

## Solution

The Circuit Light remembers the last thing the user commanded it to do (on or off).
Whenever the circuit power returns after having been off or unavailable, it
re-asserts that last command to the bulbs, so the bulbs always converge on the
user's last command instead of on whatever the hardware happened to keep.

A per-entry option ("Re-assert after power restore") lets users whose hardware
already restores bulbs correctly opt out.

## User Stories

1. As a Circuit Light user, I want bulbs to end up off after a power restore if my
   last command was off, so that the room does not light itself up unexpectedly.
2. As a Circuit Light user, I want bulbs to end up on after a power restore if my
   last command was on, so that the light is where I left it.
3. As a user who toggles the Circuit Light on after a long power cut, I want the
   bulbs to come on reliably, so that I do not end up with only the relay closed and
   the bulbs still off.
4. As a user who turns the Circuit Light on, I want an effect or brightness I
   previously set to keep working after a power restore, so that decorations and
   scenes survive a power cut.
5. As a user who runs an automation that closes the relay directly, I want the bulbs
   to follow my last Circuit Light command, so that side-channel relay toggles do
   not surprise me with lights on.
6. As a user whose bulbs restore themselves correctly, I want to opt out of
   re-asserting, so that the integration does not send redundant commands.
7. As a user who has two Circuit Lights on different circuits, I want each to
   remember its own last command, so that one circuit's restore does not affect the
   other.
8. As a user who restarts Home Assistant while the circuit is off, I want the
   remembered command to survive as a sensible default, so that the first restore
   after restart still behaves.
9. As a user, I want the Circuit Light to remain unavailable while the power entity
   is unavailable, so that dashboards and automations do not act on a light that
   cannot act.
10. As a user, I want re-asserting to happen quickly after the power entity flips to
    on, so that I do not see a flash of bulbs at hardware-default state.
11. As a user, I want the Circuit Light's on/off and availability to keep coming
    from the power entity, so that the entity honestly reflects the circuit.
12. As a maintainer, I want the remembered command to be in-memory only, so that
    there are no storage migrations or corruption risk.
13. As a dashboard user, I want no state changes on the Circuit Light itself during
    a power cut, so that history shows the true circuit behaviour.
14. As an automation author, I want re-asserting to use the same service calls a
    normal toggle uses, so that logging and trace tools show familiar actions.

## Implementation Decisions

- The coordinator owns the remembered last commanded state per config entry:
  in-memory, reset on restart, nothing persisted.
- Commands (turn on, turn off, effects, adjustments) update the remembered command
  at the moment the user acts.
- The coordinator watches the power entity, which it already tracks. On the
  transition off-or-unavailable → on, it re-asserts the remembered command to the
  bulbs: send the remembered on/off, and re-send the last non-effect adjustments
  (brightness/color) that were in force at command time.
- Effects: a remembered "on" from while an effect was running re-asserts plain on;
  restarting the effect animation automatically is out of scope (see below).
- Direct relay-off by automation is just a power cut from the Circuit Light's point
  of view; the same re-assert path covers it.
- A new options entry, "Re-assert after power restore", defaults to on. The options
  flow gains a toggle; the option is read by the coordinator at setup and on reload.
- The existing duplicated snapshot-building code in the coordinator is collapsed
  into one builder before the re-assert logic lands, so both draw on one snapshot
  path.

## Testing Decisions

- Good tests exercise external behaviour only: what services get called, what state
  the Circuit Light reports, what options flows do. No pokes at private methods.
- Test the feature at the coordinator/state seam, using the existing
  pytest-homeassistant-custom-component harness: set underlying entity states,
  observe service calls and the Circuit Light's reported state.
- Existing suites are prior art: the coordinator tests set up entries and toggle
  underlying states; the config-flow tests drive the options flow; the light tests
  assert reported state and service calls through the harness.
- One new seam at most: none is expected; the re-assert path is reachable by
  driving the power entity's state, exactly as existing coordinator tests do.

## Assumptions

Made in place of human answers; each is cheap to reverse.

1. The "Code review audit" issue was unreachable in this run (no network to the
   Gitea instance; `tea` absent). The repo's current state alone was grilled; if the
   audit issue lists findings that contradict this spec, the audit wins.
2. The top user complaint is the power-restore mismatch described above, chosen over
   two other candidates considered: fixing the options flow writing to the config
   entry's data instead of options only (code hygiene, not user value), and new
   effects (already several; no evidence of demand).
3. Re-asserting plain on/off plus the last adjustments is enough; users who want the
   exact post-cut effect animation are served by "off stays off, on turns on plainly".
4. In-memory only is acceptable; surviving a Home Assistant restart exactly is not a
   stated need. If it becomes one, storage-backed persistence is a follow-up slice.
5. The default for the new option is re-assert on, because the flash-back-on
   behaviour is the problem being solved; the opt-out is for correct hardware.
6. "Quickly" in story 10 means "in the same event-loop turn as the power entity's
   state change", not a guaranteed sub-second bound.
7. The runner will publish the files in this branch as issues; nothing is filed here.

## Out of Scope

- Persisting the last commanded state across Home Assistant restarts.
- Re-running effects automatically after a power restore.
- Any change to hiding child entities, reauth, or diagnostics.
- Changing how `is_on`/`available` are derived (already power-entity only).
- Supporting a power entity that is not a switch or light.

## Further Notes

- ADR 0001 records the command-model decision this spec implements.
- The options flow currently mutates the config entry's data (the anti-pattern noted
  in assumption 2). The new option must go in `options` and follow the current
  pattern until a separate ticket cleans that up.
- Tracer-bullet breakdown lives in the tickets published alongside this spec.

## Re-assert process (planned)

```mermaid
flowchart TD
  A([Power entity state change]):::start --> B{Transition to on<br/>from off or<br/>unavailable?}:::decision
  B -- No --> Z([Push snapshot only]):::done
  B -- Yes --> C{Re-assert option<br/>enabled?}:::decision
  C -- No --> Z
  C -- Yes --> D[Read the remembered<br/>command]:::process
  D --> E{Remembered<br/>command}:::decision
  E -- Off --> F[Send turn_off<br/>to the bulbs]:::process
  E -- On --> G[Send turn_on plus the last<br/>brightness and colour<br/>adjustments, plain on<br/>if none]:::process
  F --> Z
  G --> Z
  classDef start    fill:#37474f,stroke:#263238,color:#ffffff
  classDef process  fill:#0d47a1,stroke:#082f6b,color:#ffffff
  classDef decision fill:#f9a825,stroke:#c17900,color:#000000
  classDef done     fill:#1b5e20,stroke:#0f3d13,color:#ffffff
```

*Summary: only a real off-or-unavailable to on transition re-asserts, and only when the option is on; the remembered command drives plain on/off plus the last adjustments.*

## See also

- [ADR 0001](../adr/0001-command-model-and-derived-state.md): the decision this spec implements.
- [Ticket 0002](../tickets/0002-reassert-after-power-restore.md): the re-assert slice itself.
- [Ticket 0003](../tickets/0003-reassert-options-toggle.md): the opt-out toggle.
- [Architecture](../architecture.md): how state and commands work today.

## Linked from

<!-- backlinks:start -->
- [0001: Command model: command power and bulbs, derive state from the power entity](../adr/0001-command-model-and-derived-state.md)
- [0001: One snapshot builder in the coordinator](../tickets/0001-single-snapshot-builder.md)
- [0002: Re-assert the last command after a power restore](../tickets/0002-reassert-after-power-restore.md)
- [0003: Options toggle for re-assert after power restore](../tickets/0003-reassert-options-toggle.md)
- [Architecture](../architecture.md)
- [Circuit Light docs](../README.md)
<!-- backlinks:end -->
