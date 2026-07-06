from __future__ import annotations

import json

from click.testing import CliRunner

from conftest import make_epic, make_ticket
from specmydoc.cli import main


def run(*args):
    return CliRunner().invoke(main, args)


def test_version():
    result = run("--version")
    assert result.exit_code == 0
    assert "specmydoc" in result.output
    assert "standard v1.0" in result.output


def test_init_then_validate(tmp_path):
    docs = tmp_path / "docs"
    result = run("init", str(docs))
    assert result.exit_code == 0
    assert "Initialized" in result.output

    result = run("validate", str(docs))
    assert result.exit_code == 0
    assert "valid" in result.output


def test_init_twice_reports_nothing_to_do(tmp_path):
    docs = tmp_path / "docs"
    assert run("init", str(docs)).exit_code == 0
    result = run("init", str(docs))
    assert result.exit_code == 0
    assert "already initialized" in result.output


def test_validate_invalid_docs_exits_nonzero(docs_root):
    make_ticket(docs_root, 1, status="bogus")
    result = run("validate", str(docs_root))
    assert result.exit_code == 1
    assert "[status]" in result.output
    assert "error" in result.output


def test_validate_json_output(docs_root):
    make_ticket(docs_root, 1, status="bogus")
    result = run("validate", str(docs_root), "--format", "json")
    assert result.exit_code == 1
    data = json.loads(result.output)
    assert data["valid"] is False
    assert data["errors"][0]["field"] == "status"


def test_next_shows_top_ticket(docs_root):
    make_ticket(docs_root, 1, status="ready", extra="priority: 2\n", slug="two")
    make_ticket(docs_root, 2, status="ready", extra="priority: 1\n", slug="one")
    result = run("next", str(docs_root))
    assert result.exit_code == 0
    assert "tkt-002" in result.output


def test_next_json_when_empty(docs_root):
    result = run("next", str(docs_root), "--format", "json")
    assert result.exit_code == 0
    assert json.loads(result.output) == {"ticket": None}


def test_new_ticket_with_epic(docs_root):
    make_epic(docs_root, 7)
    result = run(
        "new", "ticket", "Export tasks as CSV", "--epic", "ep-007", "--path", str(docs_root)
    )
    assert result.exit_code == 0
    assert "tkt-001-export-tasks-as-csv.md" in result.output
    assert run("validate", str(docs_root)).exit_code == 0


def test_new_ticket_unknown_epic_fails_cleanly(docs_root):
    result = run("new", "ticket", "X", "--epic", "ep-099", "--path", str(docs_root))
    assert result.exit_code != 0
    assert "unknown epic" in result.output


def test_new_epic(docs_root):
    result = run("new", "epic", "Collaboration", "--path", str(docs_root))
    assert result.exit_code == 0
    assert "ep-001-collaboration.md" in result.output


def test_archive_dry_run_then_apply(docs_root):
    done = make_ticket(docs_root, 1, status="done", slug="finished")

    result = run("archive", str(docs_root))
    assert result.exit_code == 0
    assert "would move" in result.output
    assert done.exists()

    result = run("archive", str(docs_root), "--apply")
    assert result.exit_code == 0
    assert "Archived 1 ticket(s)" in result.output
    assert not done.exists()
    assert (docs_root / "archive" / done.name).exists()


def test_archive_nothing_to_do(docs_root):
    result = run("archive", str(docs_root))
    assert result.exit_code == 0
    assert "Nothing to archive" in result.output


def test_help_shows_examples():
    result = run("--help")
    assert result.exit_code == 0
    assert "specmydoc init" in result.output
