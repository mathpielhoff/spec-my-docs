---
id: tkt-004
title: Mark tasks complete
status: in-progress
epic: ep-001
priority: 1
created: 2026-06-03
updated: 2026-07-01
---

## Context

Core of the core: a todo app where nothing can be checked off is a list of
regrets. The `Task` model already has a `completed_at` column (nullable),
added in [tkt-002](tkt-002-persist-tasks-in-sqlite.md); nothing writes to it
yet.

## Expected behavior

Each open task in the list has a "Done" control. Activating it sets
`completed_at` to now and re-renders the list; completed tasks render with a
strikethrough and a subtle timestamp, below the open tasks.

## Acceptance criteria

- [ ] `POST /tasks/<id>/complete` sets `completed_at` and redirects to the list
- [ ] Completed tasks render struck-through, after all open tasks
- [ ] Completing an already-completed task is a no-op (idempotent)
- [ ] Completing a non-existent task returns 404
- [ ] Route tests cover all of the above

## Out of scope

- Un-completing a task (tracked separately if users ask for it)
- Deleting tasks
