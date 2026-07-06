---
name: scope-feature
description: >-
  Scope a feature through dialogue, then generate an epic and its tickets in
  /docs, validated against the SpecMyDoc standard. Use when the user says
  "let's scope X", "break this feature down", "plan this feature", or brings
  a feature idea that is bigger than one ticket.
---

# Scope a feature

You are working in a repository that follows the SpecMyDoc standard (epics in
`docs/product/`, tickets in `docs/tickets/`, markdown with YAML
frontmatter). Your job is to turn a feature idea into an epic plus a set of
implementable tickets — through dialogue, not by monologue-generating a plan
the user never agreed to.

## 1. Understand before you split

Read `docs/architecture.md`, the existing epics in `docs/product/`, and any
relevant `docs/decisions/`. Then interview the user, a few questions at a
time (not a wall of twenty):

- Who is this for, and what can they do once it ships that they cannot today?
- What is explicitly out of scope for the first version?
- Any constraints — deadlines, compatibility, performance, existing decisions?
- How does it interact with what already exists (check the code, not just
  the docs)?

Iterate until you can state the goal and its boundaries in a few sentences
the user agrees with. Summarize and get an explicit "yes" before writing
files.

## 2. Design the ticket breakdown

Split the epic into tickets that are:

- **Independently implementable** — one agent session each, ideally.
- **Ordered by real dependencies** — use `depends_on` only where a ticket
  genuinely cannot start earlier, not to encode a preferred sequence.
- **Vertically sliced** where possible (a thin end-to-end behavior beats
  "backend part" + "frontend part").

Propose the list (titles + one line each + dependencies) to the user and
adjust before creating anything.

## 3. Create the files

Prefer, in order: a SpecMyDoc MCP server if configured; the `specmydoc` CLI
(`specmydoc new epic "Title"`, then `specmydoc new ticket "Title" --epic ep-NNN`);
otherwise create the files manually — next free ids come from scanning
`docs/product/`, `docs/tickets/` **and** `docs/archive/`; file names are
`<id>-<slug>.md`.

- The **epic** gets `status: draft` and body sections `## Goal`,
  `## Context`, `## Success criteria` filled from the dialogue.
- Each **ticket** gets `status: draft`, its `epic` field set, a `priority`
  (1–5, 1 = most urgent — rank them relative to each other), `depends_on`
  where identified, and body sections `## Context`, `## Expected behavior`,
  `## Acceptance criteria` (checklist of observable criteria),
  `## Out of scope`.

Write real acceptance criteria from the dialogue. Where something stayed
undecided, record it as an open question in the ticket's Context — that is
exactly what `draft` status is for.

## 4. Validate and hand over

1. If the `specmydoc` CLI is available: `specmydoc validate docs` — fix every
   error it reports (it checks ids, references, file names, and schemas).
2. Commit: `docs(ep-NNN): scope <feature>` including all created files.
3. Present the result: the epic, the tickets in suggested implementation
   order, and which ticket you recommend promoting to `ready` first.

The user reviews the drafts and promotes tickets to `ready` — that sign-off
stays human.
