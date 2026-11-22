# Issue tracker: Gitea

[Docs home](../README.md) › Agents

> **Type:** Reference · **Audience:** agents · **Last reviewed:** 2026-11-22 · **Owner:** @kevynwatkins

Issues for this repo live in Gitea Issues at http://<gitea-host>/kevyn/circuit_light/issues (the instance host is configured in your `tea` login on the dev hosts).

## CLI

`tea` is authenticated against this instance on the dev hosts:

- List: `tea issues list --repo kevyn/circuit_light --state open`
- Create: `tea issues create --repo kevyn/circuit_light --title "..." --description-file body.md --labels ready-for-agent`
- Comment: `tea issues comment <n> --repo kevyn/circuit_light --text "..."`
- Close: `tea issues close <n> --repo kevyn/circuit_light`

Without `tea`, use the REST API against the same instance with `Authorization: token $GITEA_TOKEN`:

- `GET  /api/v1/repos/kevyn/circuit_light/issues?state=open&limit=50`
- `POST /api/v1/repos/kevyn/circuit_light/issues` with body `{"title", "body", "labels": [<label ids>]}`
- `POST /api/v1/repos/kevyn/circuit_light/issues/<n>/comments` with body `{"body"}`
- `PATCH /api/v1/repos/kevyn/circuit_light/issues/<n>` with body `{"state": "closed"}`

Labels are addressed by **numeric id**, not name: list them with
`GET /api/v1/repos/kevyn/circuit_light/labels` first.

## Conventions

- Titles are imperative and specific: "Guard the refund lookup against SQL injection",
  not "refund bug".
- The body carries what is wrong, the exact `path:line`, why it matters, and
  acceptance criteria the implementer can check off.
- Triage state uses the labels in `docs/agents/triage-labels.md`.
- PRs are not a request surface: do not file issues from review comments.

## See also

- [Triage labels](triage-labels.md): the label strings these commands reference.
- [Docs index](../README.md): where specs and tickets land once filed.

## Linked from

<!-- backlinks:start -->
- [Circuit Light docs](../README.md)
- [Domain Docs](domain.md)
- [Triage Labels](triage-labels.md)
<!-- backlinks:end -->
