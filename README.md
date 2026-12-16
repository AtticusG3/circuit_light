# Circuit Light (Home Assistant Integration)

> **Type:** Overview · **Audience:** new users · **Last reviewed:** 2026-11-22 · **Owner:** @kevynwatkins

Circuit Light is a **virtual light** for Home Assistant that lets you control a *circuit power switch / relay* (the “master”, e.g. **Shelly**, **Sonoff**, or **Tasmota** devices) and a *group of bulb lights* as **one** `light` entity.

It is designed for setups where:

- **A circuit/relay controls power** to one or more smart bulbs, and you want a single entity that keeps everything in sync.
- **A “master” relay/switch/light** (e.g. **Shelly**, **Sonoff**, **Tasmota**) should turn on/off together with multiple bulbs.
- You want to **hide the underlying child entities** (power + bulbs) and expose only one “clean” light entity in the UI.

The integration is **config-flow based** (set up in the UI), has **local push updates** (it listens to state changes), and creates **one** `light` entity per config entry.

## What it does

When you turn the Circuit Light entity on, it:

- **Turns the selected power entity on** (e.g., a `switch` controlling a relay, or a “master” `light`)
- **Turns the selected bulb lights on**
- **Forwards `brightness`, `color` and `transition`** service parameters to the bulb lights when you send them to the Circuit Light entity

When you turn it off, it **switches the power entity off only**. The bulbs lose circuit power, which is what keeps a relay-controlled circuit safe. On/off and availability come from the power entity's live state.

```mermaid
flowchart TD
  U([You toggle the<br/>Circuit Light]):::start --> ON{On or off?}:::decision
  ON -- On --> P1[Turn the power entity on]:::process
  P1 --> B1{Adjustment or<br/>effect sent?}:::decision
  B1 -- Effect --> E[Run the effect loop<br/>on the bulbs]:::process
  B1 -- Brightness or colour --> B2[Send the parameters<br/>to the bulbs]:::process
  B1 -- No --> B3[Turn the bulbs on]:::process
  ON -- Off --> P2[Turn the power entity off]:::process
  P2 --> D([Bulbs lose power]):::done
  E --> S([State comes back from the<br/>power entity snapshot]):::data
  B2 --> S
  B3 --> S
  classDef start    fill:#37474f,stroke:#263238,color:#ffffff
  classDef process  fill:#0d47a1,stroke:#082f6b,color:#ffffff
  classDef decision fill:#f9a825,stroke:#c17900,color:#000000
  classDef done     fill:#1b5e20,stroke:#0f3d13,color:#ffffff
  classDef data     fill:#eceff1,stroke:#607d8b,color:#263238
```

*Summary: on turns the relay on then drives the bulbs; off opens the relay only; state always reads back from the power entity.*

The on/off state and availability of the Circuit Light are **derived** from the power entity's state: if the relay is off or unavailable, the Circuit Light shows off or unavailable.

It also includes 8 built-in **effects** (“Christmas Lights”, “Colour Cycle”, “Rainbow Chase”, “Colour Wipe”, “Strobe”, “Candle Flicker”, “Police”, “Warm Fade”) that animate the selected bulbs. An effect runs until you turn the light off, pick another effect, or send an adjustment.

## Typical use cases

- **Smart bulbs on a switched circuit**: keep a relay “always on” when the bulbs are used, but still be able to cut power cleanly when turning the virtual light off.
- **One light card for many entities**: control “power + bulbs” from a single dashboard tile and a single automation target.
- **Kid/guest friendly UI**: hide underlying entities so people don’t accidentally toggle the relay separately from the bulbs.

## Installation

Requires Home Assistant **2026.9 or later**.

### Install with HACS (custom repository)

1. In Home Assistant, open **HACS**.
2. Go to **⋮ → Custom repositories**.
3. Add `https://github.com/AtticusG3/circuit_light` as an **Integration** (HACS installs from GitHub only; the GitHub copy is synced from Gitea).
4. Install **Circuit Light** from HACS.
5. Restart Home Assistant.
6. Add it via **Settings → Devices & services → Add integration → Circuit Light**.

### Manual install

1. Copy `custom_components/circuit_light/` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.
3. Add it via **Settings → Devices & services → Add integration → Circuit Light**.

## Configuration

During setup you’ll be asked for:

- **Name**: the display name for the virtual light entity
- **Power entity**: a `switch` or `light` that represents “circuit power” / master control
- **Bulb entities**: one or more `light` entities to be controlled as the bulbs

### Options

After adding the integration, the options flow (from the device/integration page) lets you change:

- **Name**, **power entity** and **bulb entities**: the same fields as the initial setup. Saving revalidates and reloads the entry.
- **Hide child entities**: when enabled (default), the selected power + bulb entities are hidden in the entity registry (hidden by the integration). Turning it off, or changing the entities, unhides the ones it hid.

## Notes / limitations

- The Circuit Light entity is a **virtual wrapper** around existing entities; it does not talk to hardware directly.
- Availability and on/off state are derived from the selected **power entity** state.
- One Circuit Light per power entity is checked at setup only: the setup flow rejects a power entity another Circuit Light already uses. The options flow does not check this, so don't repoint a Circuit Light at a power entity another one already uses.
- Effects run until changed/turned off, and stop as soon as you turn the Circuit Light entity off. They step at most twice a second and fade between steps so Zigbee and Wi-Fi networks keep up; Strobe flashes once a second.
- Turning the Circuit Light off does not send a turn-off to the bulbs; the relay opens and the bulbs lose power.

## Support / links

- **Documentation**: `https://git.kevynwatkins.com/kevyn/circuit_light`
- **Issues**: `https://git.kevynwatkins.com/kevyn/circuit_light/issues`
- **Docs index**: [docs/README.md](docs/README.md)
- **Getting started**: [docs/getting-started.md](docs/getting-started.md)
- **How it works**: [docs/architecture.md](docs/architecture.md)
- **Config reference**: [docs/reference/config.md](docs/reference/config.md)
- **Changes**: [CHANGELOG.md](CHANGELOG.md)

