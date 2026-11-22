# Changelog

All notable changes to this project are recorded here.
Format: [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/). Versions: [SemVer 2.0.0](https://semver.org/spec/v2.0.0.html).
Dates are YYYY-MM-DD (AEST).

## [Unreleased]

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
