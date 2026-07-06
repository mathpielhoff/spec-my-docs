---
id: tkt-007
title: Share a list via link
status: draft
epic: ep-002
priority: 3
created: 2026-06-20
---

## Context

First slice of the collaboration epic ([ep-002](../product/ep-002-collaboration.md)).
Deliberately still a `draft`: the sharing model is undecided — a secret
link-token (no accounts) versus lightweight accounts changes the shape of
this ticket completely. That choice needs a decision record first.

Open questions:

- Link-token or accounts? (leaning link-token for v1 — needs `dec-002`)
- Can a shared list be revoked / re-keyed?
- What happens to sharing when the app runs behind a reverse proxy path?

## Expected behavior

(To be specified once the sharing model is decided.) Roughly: a "Share"
action produces a URL; anyone with the URL sees the same list and can add and
complete tasks on it.

## Acceptance criteria

- [ ] To be written after the sharing-model decision

## Out of scope

- Real-time sync (refresh-based is fine for v1)
- Permissions / read-only sharing
