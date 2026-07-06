---
id: tkt-008
title: Export tasks as CSV
status: ready
epic: ep-001
priority: 2
created: 2026-06-22
depends_on: [tkt-005]
---

## Context

Users asked for a way to get their data out (also good for the no-lock-in
story). Exports should respect the current filter, which is why this depends
on [tkt-005](tkt-005-filter-tasks-by-status.md) — it is `ready` but blocked
until the filter ships.

## Expected behavior

An "Export CSV" link on the list page downloads the currently filtered tasks
as a CSV file with header row `id,title,created_at,completed_at,due_date`.

## Acceptance criteria

- [ ] `GET /export.csv?status=...` streams a CSV with the header row above
- [ ] The export honors the same `status` filter semantics as the list page
- [ ] Response has `Content-Type: text/csv` and a `Content-Disposition` filename
- [ ] Titles containing commas, quotes, or newlines are correctly escaped
- [ ] Route test covers filtering and CSV escaping

## Out of scope

- Import
- Other formats (JSON, iCal)
