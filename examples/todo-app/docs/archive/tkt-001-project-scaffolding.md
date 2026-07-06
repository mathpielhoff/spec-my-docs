---
id: tkt-001
title: Project scaffolding
status: done
epic: ep-001
priority: 1
created: 2026-06-01
updated: 2026-06-03
---

## Context

Starting point of the project: an empty repository. We need a runnable Flask
skeleton so every following ticket has something to build on.

## Expected behavior

`flask --app app run` serves a placeholder list page; `pytest` runs a passing
smoke test; the repo has a README with setup instructions.

## Acceptance criteria

- [x] Flask app factory in `app/__init__.py` serves `GET /` with a placeholder page
- [x] `pytest` runs one passing smoke test against the app factory
- [x] README documents setup and the run/test commands

## Out of scope

- Any real feature — this is scaffolding only

---

*Archived on 2026-06-15. This file was moved verbatim from `tickets/`; its id
stays reserved forever.*
