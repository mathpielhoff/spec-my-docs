---
id: dec-001
title: Use SQLite for storage
status: accepted
date: 2026-06-02
---

## Context

The app needs persistence before any real feature can ship
(tkt-002). Candidates: SQLite, Postgres, or a flat JSON file. The app is
self-hosted, single-process, and expected to hold thousands of tasks, not
millions.

## Decision

Use SQLite through the standard-library `sqlite3` module, one database file,
schema managed by a `migrate()` function in `app/models.py`.

Postgres adds an operational dependency (a running server) that contradicts
the "one process, one file" simplicity goal. A JSON file cannot give us
atomic writes or concurrent-read safety. SQLite gives real SQL, transactions
and a single-file story with zero setup.

## Consequences

- Setup stays `pip install` + run — nothing else to operate.
- Concurrent writes are limited; acceptable for a single-household user base.
  If collaboration (ep-002) ever needs real concurrency, revisit with a new
  decision that supersedes this one.
- Backups are `cp todo.db`.
