"""Dogfooding and repo-consistency checks.

The example project must validate with the framework itself, and the
canonical copies of the schemas/templates at the repo root must stay
identical to the ones shipped inside the package.
"""

from __future__ import annotations

import json

from conftest import REPO_ROOT
from specmydoc.ops import find_next_ticket
from specmydoc.validator import validate_docs

EXAMPLE_DOCS = REPO_ROOT / "examples" / "todo-app" / "docs"


def test_todo_app_example_is_valid():
    report = validate_docs(EXAMPLE_DOCS)
    assert report.ok, [issue.format() for issue in report.issues]
    assert report.files_checked >= 9


def test_todo_app_next_ticket_is_the_priority_one():
    ticket = find_next_ticket(EXAMPLE_DOCS)
    assert ticket is not None
    # tkt-006 is priority 1; tkt-008 is priority 2 and blocked by tkt-005.
    assert ticket.id == "tkt-006"


def test_spec_schemas_match_packaged_schemas():
    for name in ("ticket", "epic", "decision"):
        canonical = json.loads(
            (REPO_ROOT / "spec" / "schemas" / f"{name}.json").read_text(encoding="utf-8")
        )
        packaged = json.loads(
            (REPO_ROOT / "src" / "specmydoc" / "schemas" / f"{name}.json").read_text(
                encoding="utf-8"
            )
        )
        assert canonical == packaged, f"spec/schemas/{name}.json differs from the packaged schema"


def test_root_templates_match_packaged_templates():
    for name in ("architecture", "epic", "ticket", "decision"):
        canonical = (REPO_ROOT / "templates" / f"{name}.md").read_text(encoding="utf-8")
        packaged = (REPO_ROOT / "src" / "specmydoc" / "templates" / f"{name}.md").read_text(
            encoding="utf-8"
        )
        assert canonical == packaged, f"templates/{name}.md differs from the packaged template"
