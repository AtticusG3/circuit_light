[Docs home](README.md) › Getting started

# Getting started

> **Type:** Tutorial · **Audience:** new users · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

This walks you from nothing to a working Circuit Light in one sitting. You need a Home Assistant instance with at least one relay or smart switch and one or more bulb lights on that circuit.

```mermaid
flowchart TD
  A([Install the integration]):::start --> B[Restart Home Assistant]:::process
  B --> C[Add the Circuit Light<br/>integration]:::process
  C --> D[Name, power entity,<br/>bulb entities]:::process
  D --> E{All picked<br/>entities exist?}:::decision
  E -- No --> F[Form shows an error,<br/>fix the pick]:::process
  F --> D
  E -- Yes --> H{Power entity used by<br/>another Circuit Light?}:::decision
  H -- Yes --> X([Flow ends:<br/>already configured]):::stop
  H -- No --> G([Toggle the light,<br/>watch relay and bulbs]):::done
  classDef start    fill:#37474f,stroke:#263238,color:#ffffff
  classDef process  fill:#0d47a1,stroke:#082f6b,color:#ffffff
  classDef decision fill:#f9a825,stroke:#c17900,color:#000000
  classDef done     fill:#1b5e20,stroke:#0f3d13,color:#ffffff
  classDef stop     fill:#b71c1c,stroke:#7f0000,color:#ffffff
```

*Summary: install, restart, add the integration, pick the entities; a missing entity sends you back to the form, and a power entity already used by another Circuit Light ends the setup flow.*

## 1. Install

You need Home Assistant 2026.9 or later.

**With HACS:** open HACS, go to the ⋮ menu, choose Custom repositories, add `https://github.com/AtticusG3/circuit_light` as an Integration (HACS installs from GitHub only), install Circuit Light, then restart Home Assistant.

**Manual:** copy `custom_components/circuit_light/` into your Home Assistant `config/custom_components/` directory, then restart Home Assistant.

## 2. Add the integration

1. Open **Settings → Devices & services → Add integration**.
2. Search for **Circuit Light** and select it.
3. Enter a **Name** for the virtual light.
4. Pick the **Power entity**: a `switch` or `light` that gates circuit power (for example a relay).
5. Pick one or more **Bulb entities**: the `light` entities on that circuit. Order matters for sequential effects such as Rainbow Chase and Colour Wipe.
6. Submit. Home Assistant creates the Circuit Light entity.

If the power entity is already used by another Circuit Light, the setup flow ends with "already configured" and you start again with a different power entity. The options flow does not check this, so don't repoint an existing Circuit Light at a power entity another one already uses.

## 3. Check it works

1. Find the new entity on a dashboard and turn it on. The relay closes and the bulbs come on.
2. Turn it off. The relay opens; the bulbs lose power and go dark.
3. In Developer tools, check the power entity's state: the Circuit Light reports the same on/off and availability, because it derives its state from the power entity.

> [!TIP]
> Hide the relay and bulbs from your dashboards so nobody toggles them separately. **Hide child entities** (default on) does this in the entity registry; the option is on the integration's configure page.

## 4. Try an effect

1. Open the Circuit Light's more-info panel.
2. Pick an effect such as Christmas Lights or Rainbow Chase.
3. Send any adjustment (brightness, colour, temperature), another effect, or a turn-off to stop the animation.

Effects step at most twice a second and fade between steps, so Zigbee and Wi-Fi bulbs keep up. Strobe flashes once a second.

## 5. Where to next

- [Config reference](reference/config.md): every key, type and default.
- [Architecture](architecture.md): how commands and state flow.
- [README](../README.md): typical use cases and limitations.

## See also

- [Config reference](reference/config.md): what each field does and its default.
- [Architecture](architecture.md): what the integration does under the hood.

## Linked from

<!-- backlinks:start -->
- [Architecture](architecture.md)
- [Changelog](../CHANGELOG.md)
- [Circuit Light (Home Assistant Integration)](../README.md)
- [Circuit Light docs](README.md)
- [circuit_light](../AGENTS.md)
- [Config reference](reference/config.md)
<!-- backlinks:end -->
