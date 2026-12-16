[Project README](../README.md) › Docs home

# Circuit Light docs

> **Type:** Reference (index) · **Audience:** everyone · **Last reviewed:** 2026-12-16 · **Owner:** @kevynwatkins

## Start here

| You are | Start with | Then |
|---|---|---|
| New user | [Getting started](getting-started.md) | [Config reference](reference/config.md) |
| Operator | [Getting started](getting-started.md) | [README options](../README.md#options) |
| Developer | [Architecture](architecture.md) | [ADR 0001](adr/0001-command-model-and-derived-state.md) |
| Agent | [AGENTS.md](../AGENTS.md) | [Domain terms](../GLOSSARY.md) |

## Map

```mermaid
flowchart LR
  R([README]):::start --> H[Docs home]:::hub
  H --> T[Getting started]:::page
  H --> A[Architecture]:::page
  H --> C[Config reference]:::page
  H --> D[Decisions, specs,<br/>tickets]:::page
  classDef start fill:#37474f,stroke:#263238,color:#ffffff
  classDef hub  fill:#0d47a1,stroke:#082f6b,color:#ffffff
  classDef page fill:#eceff1,stroke:#607d8b,color:#263238
```

*Summary: the README is the front door; this index routes you to the tutorial, the explanation, the reference and the planning docs.*

## All pages

Legend: 🟢 current or done · 🔵 planned · 🟡 needs info · ⚪ shelved

| Section | Page | Type | Status | Last reviewed |
|---|---|---|---|---|
| Tutorial | [Getting started](getting-started.md) | Tutorial | 🟢 | 2026-11-22 |
| Explanation | [Architecture](architecture.md) | Explanation | 🟢 | 2026-11-22 |
| Reference | [Config](reference/config.md) | Reference | 🟢 | 2026-11-22 |
| Decisions | [ADR 0001: command model](adr/0001-command-model-and-derived-state.md) | Explanation | 🟢 | 2026-11-22 |
| Plans | [Ticket 0004: wait for bulbs after power on](tickets/0004-wait-for-bulbs-after-power-on.md) | Plan | 🟡 needs info | 2026-12-16 |
| Plans | [Spec 0001: power-restore re-assert](specs/0001-power-restore-reassert.md) | Plan | ⚪ shelved | 2026-12-16 |
| Plans | [Ticket 0001: one snapshot builder](tickets/0001-single-snapshot-builder.md) | Plan | 🟢 done | 2026-12-16 |
| Plans | [Ticket 0002: re-assert after power restore](tickets/0002-reassert-after-power-restore.md) | Plan | ⚪ shelved | 2026-12-16 |
| Plans | [Ticket 0003: re-assert options toggle](tickets/0003-reassert-options-toggle.md) | Plan | ⚪ shelved | 2026-12-16 |
| Agents | [Issue tracker](agents/issue-tracker.md) | Reference | 🟢 | 2026-11-22 |
| Agents | [Triage labels](agents/triage-labels.md) | Reference | 🟢 | 2026-11-22 |
| Agents | [Domain docs](agents/domain.md) | Reference | 🟢 | 2026-11-22 |

Planned pages (not yet written): runbook, user guide, API reference, ADR log index. They get added when the triggers apply.

## See also

- [Project README](../README.md): what the integration is and how to install it.
- [CHANGELOG](../CHANGELOG.md): what changed and when.
- [Glossary](../GLOSSARY.md): domain terms.

## Linked from

<!-- backlinks:start -->
- [0001: Command model: command power and bulbs, derive state from the power entity](adr/0001-command-model-and-derived-state.md)
- [0001: One snapshot builder in the coordinator](tickets/0001-single-snapshot-builder.md)
- [0002: Re-assert the last command after a power restore](tickets/0002-reassert-after-power-restore.md)
- [0003: Options toggle for re-assert after power restore](tickets/0003-reassert-options-toggle.md)
- [0004: Wait for the bulbs after closing the relay](tickets/0004-wait-for-bulbs-after-power-on.md)
- [Architecture](architecture.md)
- [Changelog](../CHANGELOG.md)
- [Circuit Light (Home Assistant Integration)](../README.md)
- [circuit_light](../AGENTS.md)
- [Config reference](reference/config.md)
- [Domain Docs](agents/domain.md)
- [Getting started](getting-started.md)
- [Issue tracker: Gitea](agents/issue-tracker.md)
- [Spec 0001: Re-assert the last command after a power restore](specs/0001-power-restore-reassert.md)
- [Triage Labels](agents/triage-labels.md)
<!-- backlinks:end -->
