# SpecMyDoc

**Specs and tickets as markdown in your repo — structured for AI coding agents.**

[![CI](https://github.com/mathpielhoff/spec-my-docs/actions/workflows/ci.yml/badge.svg)](https://github.com/mathpielhoff/spec-my-docs/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/specmydoc)](https://pypi.org/project/specmydoc/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Standard](https://img.shields.io/badge/standard-v1.0-informational)](spec/standard.md)

<!-- demo.gif: `specmydoc init`, then "take the next ticket" in Claude Code.
     Recorded on examples/todo-app — see the launch checklist. -->

## Why

Coding agents are only as good as the context you give them — and that
context usually lives in an issue tracker the agent can't see. SpecMyDoc
moves it into the repo: specs, tickets, and decisions as markdown files with
YAML frontmatter under `/docs`, versioned with your code. An agent scans a
hundred tickets by reading frontmatter alone, loads only what it needs, and
picks up work with `git clone` as the entire integration. Plain files, open
schemas, MIT — any tool can read or write the format.

## Quickstart

**1. Install** (any of):

```bash
pipx install specmydoc      # or: uvx specmydoc, pip install specmydoc
```

**2. Create your `/docs`:**

```bash
specmydoc init
# docs/architecture.md, product/, tickets/, archive/, decisions/
# + one sample epic and two sample tickets
```

`init` scaffolds the tree — it can't read your code, so `architecture.md`
starts as a template. On an existing project, copy the skills (step 4) and ask
Claude Code to **"set up SpecMyDoc here"**: the [`init-docs`](skills/init-docs/)
skill scans the whole repo and writes a real `architecture.md` plus a grounded
starting backlog.

**3. Validate — locally and in CI:**

```bash
specmydoc validate
# ✓ 3 file(s) valid in docs
```

**4. Put an agent to work.** Copy the [skills](skills/) into your project
(`.claude/skills/`), then in Claude Code:

```text
> take the next ticket
```

The agent finds the highest-priority `ready` ticket, reads the epic and
`architecture.md`, challenges the spec if it's ambiguous, implements it, and
moves it to `review`. Under ten minutes from install to here.

## What a ticket looks like

```markdown
---
id: tkt-042
title: Export tasks as CSV
status: ready
epic: ep-007
priority: 2
created: 2026-07-01
depends_on: [tkt-038]
---

## Context

Users asked for a way to get their data out. Exports respect the current
filter, hence the dependency on tkt-038.

## Expected behavior

An "Export CSV" link downloads the currently filtered tasks as a CSV file.

## Acceptance criteria

- [ ] `GET /export.csv` streams a CSV with a header row
- [ ] Titles containing commas or quotes are correctly escaped

## Out of scope

- Import
```

The frontmatter is machine-readable (validated by [JSON Schemas](spec/schemas/)),
the body is for humans and agents. Statuses flow
`draft → ready → in-progress → review → done → archive/`, and every change is
a commit.

## In this repo

| | |
| --- | --- |
| [**The standard**](spec/standard.md) | The full format specification (v1.0) — directory layout, frontmatter contracts, status transitions, conventions. |
| [**CLI**](src/specmydoc/) | `specmydoc init · validate · next · new ticket/epic · archive`. Zero config, errors that say what to fix. |
| [**GitHub Action**](action/) | Validate `/docs` on every PR in five lines of YAML. |
| [**Claude Code skills**](skills/) | `init-docs`, `scope-feature`, `propose-ticket`, `take-next-ticket`, `finish-ticket`. |
| [**Example project**](examples/todo-app/) | A realistic, fully-populated `/docs` — validated by this repo's own CI. |
| [**Templates**](templates/) | Starting files for tickets, epics, decisions, architecture. |

### CI validation in five lines

```yaml
jobs:
  validate-docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: mathpielhoff/spec-my-docs/action@v0.1.0
```

### CLI at a glance

```bash
specmydoc init                # create the /docs tree (--empty to skip samples)
specmydoc validate            # check everything; exit 1 on errors (CI-friendly)
specmydoc next                # highest-priority ready ticket with satisfied deps
specmydoc new ticket "Title" --epic ep-007
specmydoc new epic "Title"
specmydoc archive --apply     # move done tickets to /archive (dry-run without --apply)
```

## Want a board on top of your `/docs`?

The files are the source of truth — but if you want a visual board,
AI-assisted scoping, and a hosted MCP server on top of your `/docs`, that's
**SpecMyDoc Cloud**, the hosted companion to this standard.
<!-- TODO before launch: link + board screenshot -->

## Contributing & roadmap

Contributions welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Changes to
the standard go through [RFC issues](https://github.com/mathpielhoff/spec-my-docs/issues/new?template=rfc.md).

Short roadmap (star the repo to follow):

- **v0.2** — `specmydoc board` (terminal kanban view), watch mode for validate
- **v0.3** — reference MCP server (`next_ticket`, `get_ticket`, `update_status`)
- **Standard v1.1** — namespaced extension fields (RFC open)

## License

[MIT](LICENSE).
