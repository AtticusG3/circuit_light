# Domain Docs

How the engineering skills should consume this repo's domain documentation.

## Before exploring, read these

- **`GLOSSARY.md`** at the repo root, or
- **`GLOSSARY-MAP.md`** at the repo root if it exists: it points at one `GLOSSARY.md`
  per context. Read each one relevant to the topic.
- **`docs/adr/`**: read ADRs that touch the area you are about to work in.

If any of these files do not exist, **proceed silently**. Do not flag their absence and
do not suggest creating them upfront; they get created lazily when a term or decision
actually resolves.

## File structure

Single-context repo (most repos):

```
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-some-decision.md
└── src/
```

## Use the glossary's vocabulary

When output names a domain concept — in an issue title, a refactor proposal, a test
name — use the term as defined in `GLOSSARY.md`. Do not drift to synonyms the glossary
avoids.

## Flag ADR conflicts

If output contradicts an existing ADR, surface it explicitly rather than silently
overriding it.
