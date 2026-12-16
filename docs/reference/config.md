[Docs home](../README.md) › Config reference

# Config reference

> **Type:** Reference · **Audience:** users and developers · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

Every key of a Circuit Light config entry. There is no YAML configuration: the integration is config-flow only (`config_flow.py`).

## Setup fields (entry data)

| Key | Type | Required | Default | Example | Notes |
|---|---|---|---|---|---|
| `name` | string | Yes | none | `Lounge circuit` | Display name of the virtual light entity. |
| `power_entity` | entity ID, domain `switch` or `light` | Yes | none | `switch.lounge_relay` | Gates circuit power. Also the entry's unique ID, set at setup. The setup flow rejects a power entity already in use; the options flow does not check this. |
| `bulb_entities` | entity ID list, domain `light`, multiple | Yes | none | `light.bulb_1`, `light.bulb_2` | Controlled together. Order matters for sequential effects (Rainbow Chase, Colour Wipe). |

Both flows check the picks exist (`config_flow.py`) and error with `invalid_power_entity` or `invalid_bulb_entities` when a selected entity is missing.

## Options (entry options)

| Key | Type | Default | Notes |
|---|---|---|---|
| `hide_child_entities` | bool | `true` | Hides the power entity and bulbs in the entity registry (hidden by the integration). Turning it off, changing the entities or unloading the entry unhides the ones it hid; entities you hid yourself are left alone. |

Saving the options flow also rewrites `name`, `power_entity` and `bulb_entities` in the entry data after revalidation, then reloads the entry.

## Missing entities

If a configured entity disappears, open the integration's options and pick the replacement.

## Error and abort messages

User-visible strings for both flows live in `custom_components/circuit_light/strings.json` (with translations under `translations/`).

## See also

- [Getting started](../getting-started.md): how to fill these fields in the UI.
- [Architecture](../architecture.md): what the coordinator does with them.

## Linked from

<!-- backlinks:start -->
- [Architecture](../architecture.md)
- [Changelog](../../CHANGELOG.md)
- [Circuit Light (Home Assistant Integration)](../../README.md)
- [Circuit Light docs](../README.md)
- [circuit_light](../../AGENTS.md)
- [Getting started](../getting-started.md)
<!-- backlinks:end -->
