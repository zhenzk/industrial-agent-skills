# AI screen editing with dry-run diff (MCP workflow spec)

Standard workflow for an AI agent (or MCP client) that modifies a factory
screen project: **never write a screen directly. Produce a candidate,
dry-run it, show the diff to a human, apply only after confirmation,
then read back and verify.**

The reference implementation is the 2.5D manufacturing screen backend
(Go sidecar): `POST /api/v1/screens/{id}/diff` runs the exact same
validation as saving, returns a structured diff, and persists nothing.
Applying is the existing `PUT /api/v1/screens/{id}`. The same flow maps
cleanly onto MCP tools (`screen_get`, `screen_diff`, `screen_apply`)
wrapping those REST calls.

## The five steps

1. **Read the current screen.** `GET /api/v1/screens/{id}` — work from
   the stored definition, not from memory. Note `schemaVersion` and
   each widget's `id`; widget ids are the diff alignment key, so keep
   existing ids stable when editing a widget in place.
2. **Build the candidate.** Start from the current screen JSON and apply
   the requested change minimally (change one widget's colour, add one
   binding, …). Do not regenerate the whole screen from scratch — a
   minimal candidate produces a reviewable diff. Keep bindings
   declarative (`binding.props` expression ASTs, `binding.write`
   ranges); never embed scripts.
3. **Dry-run.** `POST /api/v1/screens/{id}/diff` with the candidate as
   the body (admin/editor token required).
   - `400` with `valid:false`: validation failed — the error names the
     widget and field (bad expression, write-range declaration, schema
     version guard, missing `widgets`). Fix the candidate and re-run
     the dry-run. Never bypass by writing around the diff.
   - `200` with `valid:true`: inspect `diff.summary`
     (added/removed/changed/unchanged), `diff.changes[]`
     (per-widget `fields[]` with `from`/`to`, including `binding.*`),
     and `diff.screen_changes` (title/schema). Sanity-check the diff
     against the request: an unexpected removal or a binding change
     nobody asked for means the candidate is wrong — rebuild it.
4. **Human confirmation.** Present the diff in plain language (what is
   added, removed, changed, with old → new values). Apply only on an
   explicit yes. Silence is not approval; a changed request means a
   new candidate and a new dry-run.
5. **Apply and read back.** `PUT /api/v1/screens/{id}` with the exact
   candidate that passed the dry-run (the save path re-validates, so a
   stale candidate still cannot slip bad bindings in). Then
   `GET /api/v1/screens/{id}` and verify the stored screen matches the
   confirmed diff (widget count, the changed fields). Report the
   read-back result; if it differs, say so and offer rollback from
   backups (`GET /api/v1/screens/backups`, restore is admin-only).

## Rules

- **No diff, no write.** An AI-generated screen change that has not
  passed a dry-run and human confirmation must not reach `PUT`.
- **One candidate per confirmation.** Do not batch unrelated edits
  into one diff; small diffs are reviewable, large ones are not.
- **Ranges and alarms are safety-relevant.** Changes to
  `binding.write` ranges, alarm thresholds (e.g. cold storage
  2–6 °C for refrigerated yogurt — not freezer temperatures), or
  declarative alarm expressions must be called out explicitly in the
  confirmation summary, with old → new values.
- **Audit is automatic.** Both the dry-run (`screen_diff`) and the
  save (`screen_update`) are written to the audit log; do not try to
  suppress or forge audit entries.
- **Failure is information.** A `400` from the dry-run is the system
  working. Report the position it names, fix the candidate, re-run.

## MCP tool mapping (suggested)

| MCP tool | Wraps | Notes |
|---|---|---|
| `screen_get(id)` | `GET /api/v1/screens/{id}` | read-only |
| `screen_diff(id, candidate)` | `POST /api/v1/screens/{id}/diff` | read-only, no persistence |
| `screen_apply(id, candidate)` | `PUT /api/v1/screens/{id}` | destructive: gate behind human confirmation of the diff |
| `screen_history(tag, from, to)` | `GET /api/v1/history` | read-only trend data for context |
| `tags_catalog(q, source, type)` | `GET /api/v1/tags` | pick real tags instead of inventing field names |

Mark `screen_apply` as a destructive tool in the MCP server so clients
prompt before calling it; `screen_diff` is always safe to call.
