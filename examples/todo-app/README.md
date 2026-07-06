# Example: todo-app

A realistic, fully-populated `/docs` tree for a small (fictional) todo web
app, following the [SpecMyDoc standard](../../spec/standard.md). This example
is validated in CI by `specmydoc validate` — the framework dogfoods itself.

Things to look at:

- [`docs/architecture.md`](docs/architecture.md) — the one-page context an
  agent reads before every ticket.
- [`docs/product/`](docs/product/) — two epics, one `active`, one still `draft`.
- [`docs/tickets/`](docs/tickets/) — tickets across the whole lifecycle:
  `draft`, `ready`, `in-progress`, `review`, `done`, including a ticket
  blocked by `depends_on`.
- [`docs/archive/`](docs/archive/) — an archived done ticket (its id stays
  reserved forever).
- [`docs/decisions/`](docs/decisions/) — an accepted decision record.

Try it:

```bash
specmydoc validate examples/todo-app/docs
specmydoc next examples/todo-app/docs      # → tkt-006 (priority 1)
specmydoc archive examples/todo-app/docs   # dry-run: would archive tkt-002
```
