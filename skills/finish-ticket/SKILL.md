---
name: finish-ticket
description: >-
  Verify a ticket in review against its acceptance criteria, move it to done,
  and propose archiving. Use when the user says "finish this ticket",
  "close tkt-042", "mark it done", or asks to wrap up reviewed work.
---

# Finish a ticket

You are working in a repository that follows the SpecMyDoc standard (tickets
as markdown with YAML frontmatter under `docs/tickets/`).

## 1. Identify the ticket

If the user named a ticket id, use it. Otherwise list tickets with
`status: review` in `docs/tickets/` (via the SpecMyDoc MCP server if
configured, else by reading frontmatter) and confirm with the user which one
to finish. A ticket that is not in `review` should normally go through review
first — flag it rather than skipping the step silently.

## 2. Verify the acceptance criteria — actually verify

For **each** item under `## Acceptance criteria`:

- Find the code, test, or behavior that satisfies it. Run the relevant tests
  or the app when that is the only honest way to check.
- Check the box (`- [x]`) only when you have evidence, and note the evidence
  (file, test name, or command output) in your summary.

If any criterion is not met, **do not close the ticket**: report exactly what
is missing, set `status: in-progress` back if work must resume, and stop.

## 3. Close it

When every criterion holds:

1. Set `status: done` and `updated:` to today's date in the frontmatter.
2. Commit: `docs(tkt-042): done`.
3. If the `specmydoc` CLI is available, run `specmydoc validate docs`.

## 4. Propose archiving

Done tickets accumulate in `docs/tickets/` until archived. Check for other
`done` tickets, then propose the archive step to the user:

- With the CLI: `specmydoc archive docs` shows the dry-run plan;
  `specmydoc archive docs --apply` moves the files to `docs/archive/`.
- Without the CLI: move each `done` ticket file to `docs/archive/` verbatim
  (same file name, same frontmatter).

Only run the actual move if the user agrees. Commit as
`docs: archive N done tickets`.

Finish by summarizing: the criteria verified (with evidence), the status
change, and whether anything was archived.
