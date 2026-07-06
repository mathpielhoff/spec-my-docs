---
id: tkt-005
title: Filter tasks by status
status: ready
epic: ep-001
priority: 2
created: 2026-06-05
updated: 2026-06-25
---

## Context

Once completed tasks accumulate ([tkt-004](tkt-004-mark-tasks-complete.md)),
the list gets noisy. Users need to narrow the view. Filtering happens
server-side via a query parameter — no JavaScript, per the conventions in
[architecture.md](../architecture.md).

## Expected behavior

The list page accepts `?status=open|done|all` (default `open`). Three filter
links above the list switch between views; the active filter is visually
marked. Unknown values fall back to `open`.

## Acceptance criteria

- [ ] `GET /?status=open` shows only tasks without `completed_at`
- [ ] `GET /?status=done` shows only completed tasks
- [ ] `GET /?status=all` shows everything, open tasks first
- [ ] Default (no parameter) is `open`; unknown values fall back to `open`
- [ ] The active filter link is marked with `aria-current`
- [ ] Route tests cover each filter value and the fallback

## Out of scope

- Free-text search
- Filter by date range
