"""Create the /docs tree.

``init_docs`` is idempotent: existing files and directories are left
untouched, so it is always safe to re-run.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path

from specmydoc.ops import create_epic, create_ticket

SUBDIRS = ("product", "tickets", "archive", "decisions")

_SAMPLE_TICKET_BODY = """## Context

This is a sample ticket created by `specmydoc init` so you can see the format
in action. Replace it with real work, or delete it once you have your own
tickets.

## Expected behavior

The repository has a README that explains what the project does, how to run
it, and where the specs live (`/docs`).

## Acceptance criteria

- [ ] README exists at the repository root
- [ ] It links to `docs/architecture.md` and the tickets directory

## Out of scope

- Full documentation site
"""

_SAMPLE_TICKET_2_BODY = """## Context

Second sample ticket, kept in `draft` on purpose: drafts are ideas that are
not ready to be picked up by an agent yet. Promote it to `ready` when the
acceptance criteria are precise enough to implement without guessing.

## Expected behavior

A CONTRIBUTING guide describes how to propose changes, run the test suite,
and update the docs when behavior changes.

## Acceptance criteria

- [ ] CONTRIBUTING.md exists at the repository root
- [ ] It explains how to run the tests locally

## Out of scope

- CI configuration
"""

_SAMPLE_EPIC_BODY = """## Goal

Give newcomers (and coding agents) everything they need to start working on
this project confidently.

## Context

This sample epic was created by `specmydoc init`. Epics group related tickets
around one user-facing outcome; tickets reference their epic through the
`epic` frontmatter field.

## Success criteria

- A newcomer can set the project up and land a first change without asking
  for help.
"""


def _template_text(name: str) -> str:
    return resources.files("specmydoc").joinpath("templates", f"{name}.md").read_text(
        encoding="utf-8"
    )


def init_docs(docs_root: Path, empty: bool = False) -> list[Path]:
    """Create the /docs tree at ``docs_root`` and return the paths created.

    Unless ``empty`` is true, one sample epic and two sample tickets are
    created — but only when the tree contains no epics or tickets yet, so
    re-running init never duplicates samples.
    """
    docs_root = Path(docs_root)
    created: list[Path] = []

    for directory in (docs_root, *(docs_root / name for name in SUBDIRS)):
        if not directory.exists():
            directory.mkdir(parents=True)
            created.append(directory)

    architecture = docs_root / "architecture.md"
    if not architecture.exists():
        architecture.write_text(_template_text("architecture"), encoding="utf-8")
        created.append(architecture)

    gitkeep = docs_root / "archive" / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("", encoding="utf-8")
        created.append(gitkeep)

    if not empty:
        has_content = any((docs_root / "product").glob("*.md")) or any(
            (docs_root / "tickets").glob("*.md")
        )
        if not has_content:
            epic_path = create_epic(
                docs_root,
                "Sample epic: project onboarding",
                status="active",
                body=_SAMPLE_EPIC_BODY,
            )
            created.append(epic_path)
            epic_id = epic_path.name.split("-", 2)
            epic_id = f"{epic_id[0]}-{epic_id[1]}"
            created.append(
                create_ticket(
                    docs_root,
                    "Write a project README",
                    epic=epic_id,
                    priority=2,
                    status="ready",
                    body=_SAMPLE_TICKET_BODY,
                )
            )
            created.append(
                create_ticket(
                    docs_root,
                    "Add a contributing guide",
                    epic=epic_id,
                    priority=3,
                    status="draft",
                    body=_SAMPLE_TICKET_2_BODY,
                )
            )

    return created
