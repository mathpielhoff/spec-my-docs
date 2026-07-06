from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def write_doc(docs_root: Path, relative: str, content: str) -> Path:
    """Write a file under a docs tree, creating parent directories."""
    path = docs_root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


TICKET = """---
id: {id}
title: {title}
status: {status}
{extra}---

## Context

Some context.

## Acceptance criteria

- [ ] Something observable
"""


def make_ticket(
    docs_root: Path,
    number: int,
    status: str = "ready",
    title: str = "A ticket",
    extra: str = "",
    directory: str = "tickets",
    slug: str = "a-ticket",
) -> Path:
    ticket_id = f"tkt-{number:03d}"
    return write_doc(
        docs_root,
        f"{directory}/{ticket_id}-{slug}.md",
        TICKET.format(id=ticket_id, title=title, status=status, extra=extra),
    )


EPIC = """---
id: {id}
title: {title}
status: {status}
---

## Goal

A goal.
"""


def make_epic(
    docs_root: Path,
    number: int,
    status: str = "active",
    title: str = "An epic",
    slug: str = "an-epic",
) -> Path:
    epic_id = f"ep-{number:03d}"
    return write_doc(
        docs_root,
        f"product/{epic_id}-{slug}.md",
        EPIC.format(id=epic_id, title=title, status=status),
    )


@pytest.fixture
def docs_root(tmp_path: Path) -> Path:
    root = tmp_path / "docs"
    for name in ("product", "tickets", "archive", "decisions"):
        (root / name).mkdir(parents=True)
    (root / "architecture.md").write_text("# Architecture\n", encoding="utf-8")
    return root
