# The SpecMyDoc Standard

**Version 1.0** · Status: stable · License: MIT

Specs and tickets as markdown files in your repository, structured for AI
coding agents.

This document is the normative reference. The key words **MUST**, **SHOULD**
and **MAY** are to be interpreted as in RFC 2119. Anything not covered here is
intentionally unspecified: tools MUST NOT reject documents for choices this
standard leaves open.

---

## 1. Motivation

Coding agents are only as good as the context you hand them. Today that
context lives in issue trackers, wikis, and chat threads — outside the
repository, behind APIs, invisible to `git clone`.

SpecMyDoc moves it into the repo:

- **Specs next to code.** A `/docs` directory holds the product specs, the
  work queue, and the architectural decisions. An agent (or a new teammate)
  gets the full picture from a checkout, with zero integration work.
- **Frontmatter first.** Every document starts with a small, machine-readable
  YAML frontmatter block. An agent can scan a hundred tickets by reading a
  few hundred tokens of frontmatter, then load only the bodies it needs —
  that is the difference between fitting in a context window and not.
- **Git as the workflow engine.** Status changes are commits. History,
  review, blame, and branching come for free. There is no second system to
  keep in sync.
- **No lock-in, by construction.** The format is plain markdown + YAML,
  validated by open JSON Schemas. Any tool can read and write it. This
  document is the contract that makes that promise durable.

## 2. The `/docs` tree

A conforming docs directory (canonically `/docs` at the repository root, but
tools MUST accept any path) has this layout:

```
docs/
  architecture.md      # one-page context: stack, layout, conventions
  product/             # epics — ep-001-slug.md
  tickets/             # active tickets — tkt-042-slug.md
  archive/             # completed tickets (and epics), moved here verbatim
  decisions/           # decision records — dec-003-slug.md
```

Rules:

- `product/`, `tickets/`, `decisions/` and `archive/` contain **typed
  documents** (§3). Tools MUST validate every `*.md` file inside them.
- `architecture.md` is free-form markdown. It SHOULD exist and SHOULD stay
  around one page: it is read at the start of every ticket.
- `archive/` holds documents moved from the other directories **without
  modification of their file name or id**. It MAY contain subdirectories
  (e.g. by year).
- Other files and directories under `docs/` are allowed and ignored by
  validation.

## 3. Document types and frontmatter contracts

Every typed document is a markdown file beginning with YAML frontmatter
delimited by `---` lines:

```markdown
---
id: tkt-042
title: Export tasks as CSV
status: ready
epic: ep-007
priority: 2
created: 2026-07-01
---

## Context
...
```

The frontmatter MUST be a YAML mapping and MUST validate against the JSON
Schema for its type: [`schemas/ticket.json`](schemas/ticket.json),
[`schemas/epic.json`](schemas/epic.json),
[`schemas/decision.json`](schemas/decision.json). Fields not listed below are
invalid in v1.0 (schemas set `additionalProperties: false`); extension fields
are a candidate for a future minor version.

### 3.1 Ticket (`tickets/`, prefix `tkt-`)

| Field        | Type            | Required | Meaning |
| ------------ | --------------- | -------- | ------- |
| `id`         | `tkt-NNN`       | yes      | Unique ID, `NNN` ≥ 3 digits. Never reused (§6). |
| `title`      | string          | yes      | Short imperative summary. |
| `status`     | enum            | yes      | `draft`, `ready`, `in-progress`, `review`, `done`. |
| `epic`       | `ep-NNN`        | no       | Epic this ticket belongs to. MUST reference an existing epic (including archived ones). |
| `priority`   | integer 1–5     | no       | 1 = most urgent. Tools MUST treat a missing priority as 3. |
| `created`    | `YYYY-MM-DD`    | no       | Creation date. |
| `updated`    | `YYYY-MM-DD`    | no       | Last meaningful change. |
| `depends_on` | list of `tkt-NNN` | no     | Tickets that must be `done` (or archived) first. Each MUST reference an existing ticket. |
| `tags`       | list of strings | no       | Free-form labels. |

**Status transitions.** The valid lifecycle is:

```
draft ⇄ ready → in-progress ⇄ review → done → (moved to archive/)
```

- `draft` — an idea; not ready to be picked up. Acceptance criteria may be
  incomplete.
- `ready` — fully specified; an agent can implement it without guessing.
  Promoting to `ready` is a human act of sign-off.
- `in-progress` — someone (or some agent) is actively working on it.
- `review` — implementation complete, awaiting human verification of the
  acceptance criteria. Review can send a ticket back to `in-progress`.
- `done` — verified. Terminal, except for the move to `archive/`.

Tools that change a status SHOULD also set `updated`.

### 3.2 Epic (`product/`, prefix `ep-`)

| Field     | Type            | Required | Meaning |
| --------- | --------------- | -------- | ------- |
| `id`      | `ep-NNN`        | yes      | Unique ID. |
| `title`   | string          | yes      | The user-facing outcome. |
| `status`  | enum            | yes      | `draft`, `active`, `done`. |
| `created` | `YYYY-MM-DD`    | no       | Creation date. |
| `updated` | `YYYY-MM-DD`    | no       | Last meaningful change. |
| `tags`    | list of strings | no       | Free-form labels. |

Transitions: `draft → active → done`. A `done` epic MAY be moved to
`archive/` once all its tickets are archived.

### 3.3 Decision (`decisions/`, prefix `dec-`)

Lightweight architecture decision records.

| Field        | Type         | Required | Meaning |
| ------------ | ------------ | -------- | ------- |
| `id`         | `dec-NNN`    | yes      | Unique ID. |
| `title`      | string       | yes      | The decision, stated as an assertion. |
| `status`     | enum         | yes      | `proposed`, `accepted`, `rejected`, `superseded`. |
| `date`       | `YYYY-MM-DD` | yes      | Date of the current status. |
| `supersedes` | `dec-NNN`    | no       | Earlier decision this one replaces. |
| `tags`       | list of strings | no    | Free-form labels. |

Transitions: `proposed → accepted | rejected`; `accepted → superseded` (when a
newer decision sets `supersedes`). Decisions are never edited into a different
decision — write a new one.

## 4. Conventions

### 4.1 File naming

A typed document's file name MUST be its id followed by a dash and a slug, or
the id alone:

```
tkt-042-export-csv.md      ✓
tkt-042.md                 ✓
export-csv.md              ✗  (no id)
tkt-42-export-csv.md       ✗  (id must be zero-padded to at least 3 digits)
```

Slugs SHOULD be lowercase ASCII words separated by dashes. Renaming the slug
is allowed; changing the id is not.

### 4.2 Commit messages

Changes to `/docs` SHOULD use the `docs(<id>)` conventional-commit form so the
history of a ticket is greppable:

```
docs(tkt-042): promote to ready
docs(tkt-042): move to review
docs(ep-007): add success criteria
docs: archive 3 done tickets
```

Code commits implementing a ticket SHOULD mention the id too, e.g.
`feat(tkt-042): add CSV export endpoint`.

### 4.3 Archiving

- Only `done` tickets (and `done` epics whose tickets are all archived) are
  moved to `archive/`.
- The move preserves file name and frontmatter verbatim.
- Archived documents still count for id uniqueness and as satisfied
  dependencies. Tools MUST include `archive/` when scanning for existing ids.

### 4.4 Recommended body sections

Ticket bodies SHOULD contain these sections — agents are told to rely on
them:

- `## Context` — why the ticket exists; assume no chat history.
- `## Expected behavior` — what the system should do afterwards.
- `## Acceptance criteria` — a checklist (`- [ ]`) of observable, testable
  criteria. This is the definition of done.
- `## Out of scope` — explicit exclusions that keep the change small.

Epic bodies SHOULD contain `## Goal`, `## Context`, `## Success criteria`.
Decision bodies SHOULD contain `## Context`, `## Decision`, `## Consequences`.

## 5. Validation

A conforming validator (such as `specmydoc validate`) MUST report:

1. Files in typed directories with missing, unterminated, or invalid YAML
   frontmatter, or frontmatter that is not a mapping.
2. Frontmatter that fails its type's JSON Schema.
3. File names that do not match the document's `id` (§4.1).
4. Duplicate ids anywhere in the tree, **including `archive/`**.
5. `epic` references to non-existent epics.
6. `depends_on` references to non-existent tickets.

Errors MUST name the file and SHOULD include the line and field. Validators
MUST exit non-zero when any error is found, so validation can gate CI.

## 6. IDs

- IDs are sequential per prefix within a repository: `tkt-001`, `tkt-002`, …
- The number part is zero-padded to at least three digits and MAY grow beyond
  (`tkt-1042`).
- **IDs are never reused.** New-id generation MUST scan `product/`,
  `tickets/`, `decisions/` **and `archive/`** and allocate max + 1.
- Gaps (from deleted drafts) are normal and MUST NOT be back-filled.

## 7. Versioning of this standard

The standard uses semantic versioning, independent of any tool's version.

- **Patch** (1.0.x): clarifications, no contract change.
- **Minor** (1.x): additive, backward-compatible — e.g. a new optional field.
  Documents valid under 1.0 remain valid.
- **Major** (2.0): breaking changes to required fields, enums, or layout.

Every change lands as a CHANGELOG entry and a version bump here. Tools SHOULD
declare which standard version they support. Proposals for changes go through
an RFC issue on the
[framework repository](https://github.com/mathpielhoff/spec-my-docs/issues).

## 8. Interoperability

This standard is deliberately small: markdown, YAML frontmatter, three JSON
Schemas. Anything that can read a file can consume it — a CLI, a CI job, an
MCP server, a SaaS board, `grep`. Anything that can write a file can produce
it, and validation tells you whether it did so correctly.

That is the promise: **your specs are yours, in your repo, in a format any
tool can implement from this document alone.** If you build a tool on
SpecMyDoc, we would love to [hear about
it](https://github.com/mathpielhoff/spec-my-docs/issues).
