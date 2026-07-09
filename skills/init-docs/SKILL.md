---
name: init-docs
description: >-
  Bootstrap SpecMyDoc in a repository by scanning the whole project and writing
  its base documentation — a real architecture.md plus a grounded starting
  backlog — instead of leaving the empty template `specmydoc init` creates. Use
  when the user says "set up SpecMyDoc here", "init the docs", "onboard this
  repo", "generate the base docs", or runs this on a project that has code but
  no /docs yet.
---

# Initialize the docs from the real project

`specmydoc init` (the CLI) only scaffolds the `/docs` tree: an empty
`architecture.md` template and throwaway sample tickets. It cannot read the
codebase. Your job is the part the CLI can't do — **actually walk the project
and turn what is really there into base documentation** an agent can trust at
the start of every future ticket. Do not leave the placeholder text in place.

If `docs/` already contains a real `architecture.md` or real tickets, this is
not a fresh repo: stop and confirm with the user before touching anything —
they may want `scope-feature` or `propose-ticket` instead.

## 1. Create the tree (no samples)

Prefer, in order: a SpecMyDoc MCP server if configured; the `specmydoc` CLI —
run `specmydoc init --empty` so no sample epic or tickets are created (you are
writing real ones); otherwise create `docs/` with `architecture.md`,
`product/`, `tickets/`, `archive/`, `decisions/` by hand.

Never generate the throwaway samples here — everything you write must come from
the real project.

## 2. Explore the whole project — this is the point

Read broadly before writing a single line. Cover, as they exist:

- **What it is** — `README*`, top-level docs, the package/description in the
  manifest. What does this project do, for whom, at what stage?
- **Stack & tooling** — manifests and lockfiles (`pyproject.toml`,
  `package.json`, `go.mod`, `Cargo.toml`, `Gemfile`, `pom.xml`, …), language
  versions, frameworks, database/storage, and how it builds.
- **Directory layout** — the real tree: where source, tests, config, and
  assets live, and the shape (CLI, library, web app, service, monorepo).
- **Entry points** — `main`, CLI definitions, server bootstrap, exported API.
- **Conventions actually in use** — test framework and where tests live, lint/
  format config, error-handling patterns, naming, commit-message style from
  recent `git log`. Report what the code *does*, not what you'd recommend.
- **Existing decisions & gaps** — architectural choices worth recording, plus
  `TODO`/`FIXME` markers, unfinished areas, and obvious missing pieces. Skim
  `git log` for what's been built recently and what's in flight.

Use search and directory listing to sample widely rather than reading every
file. Aim for an accurate map, not an exhaustive one.

## 3. Write a real `architecture.md`

Replace the template with one page grounded in what you found, following the
standard's recommended shape — `## Overview`, `## Stack`, `## Directory
layout`, `## Conventions`, `## Pointers`. Concretely:

- Name the actual languages, frameworks, and storage, with versions where the
  manifest pins them.
- Show the real directory tree (the parts that matter) and say where new code
  of each kind belongs.
- State the conventions you *observed* — the test command, how to run the app,
  the commit style — not generic best practice.
- Keep it to roughly one page. It is read at the start of every ticket; long
  and stale is worse than short and current.

Where a non-obvious architectural choice is already baked into the code (e.g. a
storage engine, a sync strategy), write it up as a `dec-NNN` record in
`decisions/` with `status: accepted` and link it from `architecture.md` rather
than re-explaining it inline.

## 4. Seed a grounded backlog — then get sign-off

Propose a starting set of documents that reflect the project's real state, not
invented work:

- One or two **epics** (`product/`) capturing the project's main outcomes.
  Use `status: active` for what's being built now, `done` for a shipped
  capability you're documenting for context.
- **Tickets** (`tickets/`) for genuine, near-term work you found evidence for —
  a `TODO`, an unfinished feature, a missing test suite, a gap between the
  README's promise and the code. Each gets honest `## Context`, `## Expected
  behavior`, `## Acceptance criteria`, and `## Out of scope`.

Rules that must hold: everything starts `status: draft`; ids are allocated by
scanning `product/`, `tickets/`, **and** `archive/` for the max per prefix;
file names are `<id>-<slug>.md`; every `epic`/`depends_on`/`supersedes`
reference resolves. Promoting anything to `ready` is the user's sign-off — do
not do it for them.

Do not fabricate acceptance criteria to make a ticket look ready. If you are
inferring rather than certain, say so in the ticket's Context as an open
question — that is what `draft` is for.

Present the proposed epics and tickets (titles + one line each) to the user
**before** creating a large set, and adjust. A couple of accurate tickets beat
a dozen speculative ones.

## 5. Validate, commit, hand over

1. If the `specmydoc` CLI is available: `specmydoc validate docs` — fix every
   error it reports (ids, references, file names, schemas).
2. Commit the whole bootstrap together: `docs: bootstrap SpecMyDoc base docs`.
3. Summarize for the user: what the project turned out to be (one or two
   sentences proving you actually read it), what `architecture.md` now says,
   the epics and tickets you created, and which ticket you'd promote to `ready`
   first — leaving that promotion to them.
