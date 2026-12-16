[Docs home](README.md) › Architecture

# Architecture

> **Type:** Explanation · **Audience:** developers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

## System layout

One config entry creates one coordinator, stored on the entry as typed `runtime_data`, and one `light` entity. The entity never talks to the bulbs or the power entity directly for state: it reads a snapshot that the coordinator keeps fresh.

```mermaid
flowchart LR
  U([You or an<br/>automation]):::start --> L[Circuit Light entity<br/>light.py]:::process
  subgraph Coordinator push update
    L --> C[CircuitLightCoordinator<br/>coordinator.py]:::process
  end
  C -- tracks state changes --> PE[Power entity<br/>switch or light]:::ext
  C -- tracks state changes --> B[Bulb entities<br/>light]:::ext
  C -. snapshot .-> S[(CircuitLightSnapshot)]:::data
  S -- read only --> L
  L -- turn_on / turn_off services --> PE
  L -- turn_on services --> B
  classDef start   fill:#37474f,stroke:#263238,color:#ffffff
  classDef process fill:#0d47a1,stroke:#082f6b,color:#ffffff
  classDef ext     fill:#37474f,stroke:#263238,color:#ffffff,stroke-dasharray:4 3
  classDef data    fill:#eceff1,stroke:#607d8b,color:#263238
```

*Summary: commands flow out through services; state flows back through the coordinator's snapshot. The entity itself is a thin view.*

## Main process

```mermaid
flowchart TD
  A([Turn the Circuit Light on]):::start --> B[Turn the power<br/>entity on]:::process
  B --> C{What came<br/>with the call?}:::decision
  C -- Effect --> D[Cancel any running effect,<br/>start the effect loop<br/>as a background task]:::process
  C -- Brightness, colour,<br/>transition --> E[Cancel any running effect,<br/>send turn_on with the<br/>parameters to the bulbs]:::process
  C -- Nothing --> F[Cancel any running effect,<br/>send a bare turn_on<br/>to the bulbs]:::process
  G([Turn the Circuit Light off]):::start --> H[Cancel any running effect]:::process
  H --> I[Turn the power entity off<br/>only: the bulbs lose power]:::process
  B --> J([Power entity state change<br/>pushes a new snapshot]):::done
  I --> J
  classDef start    fill:#37474f,stroke:#263238,color:#ffffff
  classDef process  fill:#0d47a1,stroke:#082f6b,color:#ffffff
  classDef decision fill:#f9a825,stroke:#c17900,color:#000000
  classDef done     fill:#1b5e20,stroke:#0f3d13,color:#ffffff
```

*Summary: on commands the relay then drives the bulbs (effect, parameters or bare on); off cancels the effect and opens the relay only.*

## Derived state

`is_on`, `available` and every attribute (brightness, colour, effect support) come from `CircuitLightSnapshot`, which the coordinator builds in one place (`_build_snapshot`) at setup and again whenever the power entity or a bulb changes state. Nothing is polled: the coordinator subscribes with `async_track_state_change_event` and pushes updates. Availability is the power entity existing and not being `unavailable`; a missing or unavailable power entity makes the Circuit Light unavailable too.

## Effects

An effect is a background task. Each effect in `effects.py` is a small frame function in the `EFFECTS` table: given the live bulbs it returns one frame (the service calls and the wait before the next frame). One runner loops every effect:

| Rule | Why |
|---|---|
| Send a frame, wait for the calls to land (5 s timeout), then sleep | Fire-and-forget calls piled up on a busy Zigbee or Wi-Fi network, so bulbs drifted apart and kept animating up to 30 s after turn off. |
| Bulbs that get the same command share one call | They change together instead of one after another. |
| No frame shorter than 0.5 s (`MIN_FRAME`) | Caps traffic at about 2 commands a second per bulb, and any on/off effect at 1 flash a second, well under the 3 a second photosensitive limit. |
| Effects use the bulbs' own `transition` | Colours still glide at that frame rate. Home Assistant drops `transition` for bulbs without it. |
| While no bulb is available, wait 0.5 s and check again | One rule for every effect. |

The entity reports the running effect and, while one runs, a restrictive `color_mode` so the UI does not offer adjustments the effect would overwrite. Turning off, picking a new effect, or sending an adjustment cancels the running task first.

## Command model

[ADR 0001](adr/0001-command-model-and-derived-state.md) records the decision: commands go out as service calls and state stays derived from the power entity. Its re-assert part was shelved on 2026-12-16 (see [spec 0001](specs/0001-power-restore-reassert.md)), so a power restore leaves the bulbs at whatever their hardware kept. Turning on from off may lose brightness or colour while the bulbs boot; [ticket 0004](tickets/0004-wait-for-bulbs-after-power-on.md) covers confirming and fixing that.

## Setup and options flow

`config_flow.py` checks that the picked entities exist and uses the power entity ID as the unique ID. The setup flow rejects a power entity already used by another entry (it ends with `already_configured`). The options flow checks the entities again and edits the same fields plus `hide_child_entities`. On save it unhides the old children, saves data and options together, then reloads, which hides the new set if hiding is on; it does not check whether another entry already uses the new power entity, and the unique ID stays the power entity picked at setup.

## See also

- [Getting started](getting-started.md): install and set up your first Circuit Light.
- [Config reference](reference/config.md): every key, type and default.
- [ADR 0001](adr/0001-command-model-and-derived-state.md): why commands and state are split this way.
- [Ticket 0004](tickets/0004-wait-for-bulbs-after-power-on.md): the open question about commands sent while bulbs boot.

## Linked from

<!-- backlinks:start -->
- [0001: Command model: command power and bulbs, derive state from the power entity](adr/0001-command-model-and-derived-state.md)
- [0001: One snapshot builder in the coordinator](tickets/0001-single-snapshot-builder.md)
- [0004: Wait for the bulbs after closing the relay](tickets/0004-wait-for-bulbs-after-power-on.md)
- [Changelog](../CHANGELOG.md)
- [Circuit Light (Home Assistant Integration)](../README.md)
- [Circuit Light docs](README.md)
- [circuit_light](../AGENTS.md)
- [Config reference](reference/config.md)
- [Getting started](getting-started.md)
- [Spec 0001: Re-assert the last command after a power restore](specs/0001-power-restore-reassert.md)
<!-- backlinks:end -->
