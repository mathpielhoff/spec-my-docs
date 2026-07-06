---
name: propose-ticket
description: >-
  Turn an idea raised in conversation into a standard-conforming draft ticket
  in /docs. Use when the user says "make that a ticket", "add this to the
  backlog", "we should track this", or when out-of-scope work is discovered
  during another ticket.
---

# Propose a ticket

You are working in a repository that follows the SpecMyDoc standard (tickets
as markdown with YAML frontmatter under `docs/tickets/`).

Your job: capture an idea as a well-formed **draft** ticket — not to
implement it.

## 1. Extract the essentials from the conversation

From what was discussed, determine:

- **Title** — short and imperative ("Export tasks as CSV", not "CSV stuff").
- **Context** — why this came up; enough that someone reading the ticket in
  three weeks, without this conversation, understands the problem.
- **Expected behavior** — what should happen once done, as concretely as the
  discussion allows.
- **Epic** — read `docs/product/` and pick the epic it belongs to, if any.
  Do not invent a new epic for a single ticket; leave the field out instead.
- **Priority** — default to 3 unless the user signaled urgency.

If the idea is too vague to write an Expected behavior section, ask the user
one or two targeted questions first.

## 2. Create the file

Prefer, in order:

1. **MCP** — a SpecMyDoc MCP server's create-ticket tool, if configured.
2. **CLI** — `specmydoc new ticket "Title" [--epic ep-007] [--priority 3]`,
   then edit the generated file to fill in the body sections.
3. **Manually** — determine the next free id by scanning `docs/tickets/`
   **and** `docs/archive/` (and frontmatter ids) for the highest `tkt-NNN`,
   then create `docs/tickets/tkt-NNN-slug.md`:

```markdown
---
id: tkt-043
title: Export tasks as CSV
status: draft
epic: ep-007
priority: 3
created: 2026-07-06
---

## Context
...

## Expected behavior
...

## Acceptance criteria

- [ ] ...

## Out of scope

- ...
```

Rules that must hold: `status: draft` (a proposal is never born `ready` —
promoting it is the user's sign-off), the file name starts with the id, the
id is not already used anywhere (archive included), and any `epic` reference
exists.

## 3. Fill in acceptance criteria honestly

Write the criteria you are confident about as checklist items. If key
criteria are still unknown, add them as open questions in the Context section
instead of inventing precise-sounding but made-up criteria — a draft with
honest gaps beats a fake-ready spec.

## 4. Validate and commit

- If the `specmydoc` CLI is available: `specmydoc validate docs` and fix any
  reported errors.
- Commit: `docs(tkt-043): propose ticket`.

Report back with the ticket id and path, and remind the user to review it and
promote it to `ready` when the criteria are complete.
