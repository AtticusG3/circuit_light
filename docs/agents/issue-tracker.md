# Issue tracker: Gitea

Issues for this repo live in Gitea Issues at http://192.168.1.36:3006/kevyn/circuit_light/issues.

## CLI

`tea` is authenticated against this instance on the dev hosts:

- List: `tea issues list --repo kevyn/circuit_light --state open`
- Create: `tea issues create --repo kevyn/circuit_light --title "..." --description-file body.md --labels ready-for-agent`
- Comment: `tea issues comment <n> --repo kevyn/circuit_light --text "..."`
- Close: `tea issues close <n> --repo kevyn/circuit_light`

Without `tea`, use the REST API with `Authorization: token $GITEA_TOKEN`:

- `GET  http://192.168.1.36:3006/api/v1/repos/kevyn/circuit_light/issues?state=open&limit=50`
- `POST http://192.168.1.36:3006/api/v1/repos/kevyn/circuit_light/issues` — `{"title", "body", "labels": [<label ids>]}`
- `POST http://192.168.1.36:3006/api/v1/repos/kevyn/circuit_light/issues/<n>/comments` — `{"body"}`
- `PATCH http://192.168.1.36:3006/api/v1/repos/kevyn/circuit_light/issues/<n>` — `{"state": "closed"}`

Labels are addressed by **numeric id**, not name: list them with
`GET http://192.168.1.36:3006/api/v1/repos/kevyn/circuit_light/labels` first.

## Conventions

- Titles are imperative and specific: "Guard the refund lookup against SQL injection",
  not "refund bug".
- The body carries what is wrong, the exact `path:line`, why it matters, and
  acceptance criteria the implementer can check off.
- Triage state uses the labels in `docs/agents/triage-labels.md`.
- PRs are not a request surface: do not file issues from review comments.
