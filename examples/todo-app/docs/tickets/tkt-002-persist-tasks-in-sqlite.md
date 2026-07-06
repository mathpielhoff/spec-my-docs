---
id: tkt-002
title: Persist tasks in SQLite
status: done
epic: ep-001
priority: 1
created: 2026-06-02
updated: 2026-06-10
---

## Context

Tasks currently live in an in-memory list and vanish on restart. Storage
strategy was settled in [dec-001](../decisions/dec-001-use-sqlite-for-storage.md):
a single SQLite file, accessed through `app/models.py`.

## Expected behavior

Tasks survive an application restart. All reads and writes go through a
`Task` model backed by SQLite; the database file location is configurable via
`TODO_DB_PATH` (default `./todo.db`).

## Acceptance criteria

- [x] Tasks created before a restart are listed after the restart
- [x] Schema is created automatically on first run (`migrate()`)
- [x] `TODO_DB_PATH` environment variable overrides the database location
- [x] Model layer covered by tests using a temporary database file

## Out of scope

- Migrations of existing user data (there are no users yet)
- Any ORM — raw `sqlite3` is fine at this size
