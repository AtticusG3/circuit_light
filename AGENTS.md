# circuit_light

> **Type:** Agent rules · **Last reviewed:** 2026-11-22 · **Owner:** @kevynwatkins

## Project in one paragraph

Circuit Light is a Home Assistant custom integration: one virtual `light` entity per config entry that drives a power entity (relay) and a group of bulbs together. Python, tested with pytest against the pytest-homeassistant-custom-component harness.

## Commands

| Task | Command | Notes |
|---|---|---|
| Test | `python3 -m pytest` | Must pass before you push |
| Type check | `mypy custom_components/circuit_light` | Config in `mypy.ini` |
| Docs lint | `python3 <skills>/kevyn-docs-standard/scripts/docs_lint.py . --skip .cursor --skip .agents --skip .claude` | 0 errors before push |

## Agent skills

### Issue tracker

Gitea Issues on this instance, via `tea` or the REST API. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical roles, label strings equal to their names. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Boundaries

- Never edit, move or delete anything under `docs/charter/archive/`.
- No code changes outside the scope of the ticket you are working.
- Never commit secrets, tokens, internal IPs, hostnames or ports.

## Documentation rule (mandatory)

Docs are part of done. Follow the `kevyn-docs-standard` skill.

1. Any change to behaviour, config, CLI, API, deploy steps or user-visible output updates the matching docs **in the same PR**.
2. Update `Last reviewed:` on every page you touch.
3. Add a CHANGELOG line under `## [Unreleased]` when users or operators will notice.
4. New pages: add breadcrumbs, `See also`, a `Linked from` block, and list them in `docs/README.md`.
5. Run the docs lint with `--fix-backlinks` and fix every error before pushing.
6. If no docs change is needed, say "no docs impact" and why in the PR description.

## Where things are documented

| Topic | Page |
|---|---|
| Start here | [docs/getting-started.md](docs/getting-started.md) |
| Architecture | [docs/architecture.md](docs/architecture.md) |
| Config keys | [docs/reference/config.md](docs/reference/config.md) |
| Docs index | [docs/README.md](docs/README.md) |
| Decisions | [docs/adr/](docs/adr/0001-command-model-and-derived-state.md) |
| Domain terms | [GLOSSARY.md](GLOSSARY.md) |
