---
id: ep-001
title: Core task management
status: active
created: 2026-06-01
tags: [mvp]
---

## Goal

A single user can capture tasks, see them at a glance, complete them, and
find them again later. This is the reason the app exists — everything else
builds on it.

## Context

First epic of the project. The scaffolding ([tkt-001](../archive/tkt-001-project-scaffolding.md),
archived) and SQLite persistence ([tkt-002](../tickets/tkt-002-persist-tasks-in-sqlite.md))
are done; the remaining tickets cover creating, completing, filtering, and
prioritizing tasks. Storage choices are recorded in
[dec-001](../decisions/dec-001-use-sqlite-for-storage.md).

## Success criteria

- A user can create a task, mark it complete, and filter the list by status
  without reading any documentation.
- All state survives an app restart.
