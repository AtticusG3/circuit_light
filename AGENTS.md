# circuit_light

> **Type:** Agent rules · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

## Project in one paragraph

Circuit Light is a Home Assistant custom integration: one virtual `light` entity per config entry that drives a power entity (relay) and a group of bulbs together. Python, tested with pytest against the pytest-homeassistant-custom-component harness.

## Commands

| Task | Command | Notes |
|---|---|---|
| Install | `uv venv --python 3.14 .venv && uv pip install --python .venv -r requirements-dev.txt` | Home Assistant 2026.x needs Python 3.14 |
| Lint | `ruff check custom_components tests` | Config in `ruff.toml` |
| Type check | `mypy --config-file mypy.ini custom_components/circuit_light` | |
| Test | `python -m pytest --cov=custom_components/circuit_light --cov-fail-under=95` | CI fails under 95% coverage |
| Regenerate golden files | `CIRCUIT_LIGHT_REGEN=1 python -m pytest tests/test_characterisation*.py` | Only in a commit that changes behaviour on purpose; the golden diff goes in the same commit |
| Docs lint | `python3 <skills>/kevyn-docs-standard/scripts/docs_lint.py . --skip .cursor --skip .agents --skip .claude` | 0 errors before push |

## Agent skills

### Home Assistant integration rules

Use the shared `ha-integration-dev` agent skill (Hermes skills, `software-development`).
It replaced the `skills/ha_platinum_integration_dev/` copy that used to live here, which
predated HA 2026.x and pushed a cloud-API shape onto an integration that has no API.

### Issue tracker

Gitea Issues on this instance, via `tea` or the REST API. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical roles, label strings equal to their names. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` + `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Boundaries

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
