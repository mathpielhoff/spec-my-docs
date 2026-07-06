---
id: tkt-003
title: Add task creation form
status: review
epic: ep-001
priority: 1
created: 2026-06-02
updated: 2026-06-28
---

## Context

With persistence in place ([tkt-002](tkt-002-persist-tasks-in-sqlite.md)),
users need a way to create tasks from the UI. The list page
(`app/templates/index.html`) currently renders seeded data only.

## Expected behavior

The list page shows a form (single text input + submit button) at the top.
Submitting a non-empty title creates the task and redirects back to the list,
where the new task appears first. Empty submissions re-render the page with
an inline error and create nothing.

## Acceptance criteria

- [x] Form posts to `POST /tasks` and the new task appears in the list
- [x] Empty or whitespace-only titles are rejected with an inline error
- [x] Titles are trimmed and limited to 200 characters
- [ ] Route tests cover the success and the validation-error cases

## Out of scope

- Editing existing tasks
- Client-side JavaScript validation
