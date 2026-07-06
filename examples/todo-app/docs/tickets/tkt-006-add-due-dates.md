---
id: tkt-006
title: Add due dates to tasks
status: ready
epic: ep-001
priority: 1
created: 2026-06-05
updated: 2026-06-30
tags: [schema-change]
---

## Context

The most requested capability in early feedback: "when is this due?". Needs a
schema addition (`due_date`, nullable date column) via
`app/models.py:migrate()` — see the conventions in
[architecture.md](../architecture.md). Rendering must degrade gracefully for
the majority of tasks that have no due date.

## Expected behavior

The creation form gains an optional date input. Tasks with a due date show it
in the list; overdue open tasks are visually flagged. Sorting within each
status group: overdue first, then by due date ascending, then tasks without a
due date.

## Acceptance criteria

- [ ] `migrate()` adds a nullable `due_date` column without losing existing rows
- [ ] Creation form accepts an optional due date (HTML `<input type="date">`)
- [ ] Invalid dates are rejected with an inline error, task is not created
- [ ] Overdue open tasks are flagged in the list (visual + `aria-label`)
- [ ] List ordering: overdue, then due date ascending, then no due date
- [ ] Model and route tests cover the migration, validation, and ordering

## Out of scope

- Reminders / notifications
- Recurring tasks
