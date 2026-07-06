---
name: take-next-ticket
description: >-
  Pick the highest-priority ready ticket from the /docs backlog, load its full
  context (epic, architecture), challenge the spec if it is ambiguous,
  implement it, and move it to review. Use when the user says "take the next
  ticket", "what's next", "work on the backlog", or asks you to pick up work
  from /docs.
---

# Take the next ticket

You are working in a repository that follows the SpecMyDoc standard: specs and
tickets live as markdown files with YAML frontmatter under `docs/`
(see `docs/architecture.md`, `docs/product/`, `docs/tickets/`).

## 1. Find the next ticket

Try these in order; use the first that works:

1. **MCP** — if a SpecMyDoc MCP server is configured (tools like
   `next_ticket` / `get_ticket`), use it: it is the source of truth when
   present.
2. **CLI** — if the `specmydoc` CLI is installed:
   `specmydoc next docs --format json`
3. **Files** — otherwise, read the frontmatter of every file in
   `docs/tickets/`. Candidates have `status: ready` and every ticket in their
   `depends_on` either `status: done` or located in `docs/archive/`. Pick the
   lowest `priority` number (missing priority = 3); break ties on the lowest
   ticket id.

If there is no candidate, say so and list what is blocked and why — do not
start work on a `draft` ticket.

## 2. Load the context — all of it, before writing any code

- Read the ticket file completely (frontmatter and body).
- Read `docs/architecture.md`.
- If the ticket has an `epic`, read that epic file in `docs/product/`.
- Read any decisions in `docs/decisions/` that touch the area you are about
  to change.

## 3. Challenge the spec before implementing

The ticket is `ready`, but verify it deserves to be:

- Are the acceptance criteria observable and testable, or do they require
  interpretation?
- Do they contradict the architecture, a decision record, or the current code?
- Is anything essential missing (error cases, edge cases, migration)?

If yes, **stop and ask the user** — concise, concrete questions with your
suggested answer for each. Do not silently guess on ambiguity: a wrong guess
costs a review round-trip. If the spec is clear, proceed without ceremony.

## 4. Claim the ticket

Edit the ticket frontmatter: set `status: in-progress` and `updated:` to
today's date (YYYY-MM-DD). Commit only the docs change:

```
docs(tkt-042): start work
```

## 5. Implement

- Respect the conventions in `docs/architecture.md`.
- Treat the acceptance criteria as the definition of done: each one must be
  demonstrably satisfied, with tests where the project has them.
- Stay inside the ticket's scope; respect its "Out of scope" section. If you
  discover necessary work beyond the scope, propose a new ticket instead of
  expanding this one (see the `propose-ticket` skill).
- Reference the ticket id in code commits, e.g. `feat(tkt-042): add CSV
  export endpoint`.

## 6. Move to review

When every acceptance criterion is met and the test suite passes:

1. Check off the satisfied criteria in the ticket body (`- [x]`).
2. Set `status: review` and update `updated:`.
3. Commit: `docs(tkt-042): move to review`.
4. If the `specmydoc` CLI is available, run `specmydoc validate docs` and fix
   any errors it reports.

Finish by summarizing for the user: what was implemented, how each acceptance
criterion is satisfied, and anything a reviewer should look at first.
