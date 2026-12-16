# Changelog

All notable changes to this project are recorded here.
Format: [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). Versions: [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html).
Dates are YYYY-MM-DD (AEST).

## [Unreleased]

### Fixed

- Turning **Hide child entities** off now unhides the relay and bulbs, and turning it on hides them straight away. Changing the power entity or bulbs in the options no longer leaves the old ones hidden.
- Effects no longer flood Zigbee or Wi-Fi networks or keep running after the light is turned off: each step waits for the bulbs, bulbs given the same colour change together, and no step is shorter than 0.5 s.
- Warm Fade sweeps in about 35 s each way; it took about an hour.

### Changed

- Strobe flashes once a second (was 5 a second, inside the photosensitive range).
- Colour Cycle, Rainbow Chase, Candle Flicker and Christmas Lights fade between steps using the bulbs' transition.
- Requires Home Assistant 2026.9 or later (declared in `hacs.json`).

### Removed

- The reauth step (nothing could start it; use the options to repoint entities) and the unused `quality_scale: platinum` claim.
- Tests no longer ship inside the integration folder.

### Added

- Added a docs set: [docs index](docs/README.md), [getting started](docs/getting-started.md), [architecture](docs/architecture.md) with diagrams, and a [config reference](docs/reference/config.md) checked against the config flow code.
- Added this changelog and a `Last reviewed` stamp, `See also` and `Linked from` blocks on every docs page.
- Corrected the README: turning the Circuit Light off switches the power entity only (the bulbs lose circuit power), and the options flow also edits name, power entity and bulbs.

## [0.1.0] - 2026-09-21

<!-- shortcut: the 0.1.0 date is approximate (repo has no tags; back-filled from the manifest version at the 21 Sep 2026 docs baseline; the v0.1.0 links at the foot of this file 404 until that tag exists), replace when a real tag lands. -->
### Added

- First release: a config-flow based virtual `light` entity that drives a power entity and a group of bulbs together, mirrors state from the power entity with local push updates, hides child entities, and runs 8 built-in bulb effects.

[Unreleased]: https://git.kevynwatkins.com/kevyn/circuit_light/compare/v0.1.0...master
[0.1.0]: https://git.kevynwatkins.com/kevyn/circuit_light/releases/tag/v0.1.0
