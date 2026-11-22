[Docs home](README.md) › Architecture

# Architecture

> **Type:** Explanation · **Audience:** developers · **Last reviewed:** 2026-11-22 · **Owner:** @kevynwatkins

## System layout

One config entry creates one coordinator and one `light` entity. The entity never talks to the bulbs or the power entity directly for state: it reads a snapshot that the coordinator keeps fresh.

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

`is_on`, `available` and every attribute (brightness, colour, effect support) come from `CircuitLightSnapshot`, which the coordinator rebuilds whenever the power entity or a bulb changes state. Nothing is polled: the coordinator subscribes with `async_track_state_change_event` and pushes updates. Availability is the power entity existing and not being `unavailable`; a missing or unavailable power entity makes the Circuit Light unavailable too.

## Effects

An effect is a background task in `effects.py` that loops service calls to the bulbs. The entity reports the running effect and, while one runs, a restrictive `color_mode` so the UI does not offer adjustments the effect would overwrite. Turning off, picking a new effect, or sending an adjustment cancels the running task first.

## Command model and the planned re-assert

[ADR 0001](adr/0001-command-model-and-derived-state.md) records the decision: commands go out as service calls, state stays derived, and after a power restore the coordinator will re-assert the last command to the bulbs. The re-assert itself is **not built yet**: it is specced in [spec 0001](specs/0001-power-restore-reassert.md) and ticketed as 0002 and 0003. Today a power restore leaves the bulbs at whatever their hardware kept.

## Setup and options flow

`config_flow.py` validates the entities through `api.py`, uses the power entity ID as the unique ID, and supports reauth. The setup flow rejects a power entity already used by another entry (it ends with `already_configured`). The options flow revalidates that the entities exist and edits the same fields plus `hide_child_entities`, then reloads the entry; it does not check whether another entry already uses the new power entity, and the unique ID stays the power entity picked at setup.

## See also

- [Getting started](getting-started.md): install and set up your first Circuit Light.
- [Config reference](reference/config.md): every key, type and default.
- [ADR 0001](adr/0001-command-model-and-derived-state.md): why commands and state are split this way.
- [Spec 0001](specs/0001-power-restore-reassert.md): the planned power-restore re-assert.

## Linked from

<!-- backlinks:start -->
- [0001: Command model: command power and bulbs, derive state from the power entity](adr/0001-command-model-and-derived-state.md)
- [0001: One snapshot builder in the coordinator](tickets/0001-single-snapshot-builder.md)
- [Changelog](../CHANGELOG.md)
- [Circuit Light (Home Assistant Integration)](../README.md)
- [Circuit Light docs](README.md)
- [circuit_light](../AGENTS.md)
- [Config reference](reference/config.md)
- [Getting started](getting-started.md)
- [Spec 0001: Re-assert the last command after a power restore](specs/0001-power-restore-reassert.md)
<!-- backlinks:end -->
