# Architecture

One page of context for anyone (human or agent) working on the todo-app.

## Overview

A small self-hosted todo web application: server-rendered pages, one
process, one file of storage. Optimized for simplicity over scale.

## Stack

- **Python 3.12 + Flask** — server-rendered HTML with Jinja templates, no
  frontend framework.
- **SQLite** — single-file storage; see [dec-001](decisions/dec-001-use-sqlite-for-storage.md)
  for why not Postgres.
- **pytest** — tests live in `tests/`, run with `pytest`.

## Directory layout

```
app/
  __init__.py      # Flask app factory
  models.py        # Task model + SQLite access
  routes.py        # HTTP handlers
  templates/       # Jinja templates
tests/
docs/              # you are here
```

## Conventions

- Every route change ships with a test in `tests/test_routes.py`.
- Database schema changes go through `app/models.py:migrate()` — never edit
  the DB file directly.
- Templates stay logic-free: computation happens in `routes.py`.
- Commits reference the ticket id: `feat(tkt-004): ...`, docs changes use
  `docs(tkt-004): ...`.

## Pointers

- Entry point: `app/__init__.py` (`create_app()`)
- Run locally: `flask --app app run --debug`
- Test suite: `pytest`
