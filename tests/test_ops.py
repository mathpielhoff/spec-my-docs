from __future__ import annotations

import pytest

from conftest import make_epic, make_ticket
from specmydoc.ops import archive_done, create_epic, create_ticket, find_next_ticket, slugify
from specmydoc.validator import validate_docs


class TestSlugify:
    def test_basic(self):
        assert slugify("Export tasks as CSV") == "export-tasks-as-csv"

    def test_special_characters(self):
        assert slugify("Fix crash: when title has 'quotes'!") == "fix-crash-when-title-has-quotes"

    def test_empty_falls_back(self):
        assert slugify("???") == "untitled"


class TestFindNextTicket:
    def test_picks_highest_priority_ready(self, docs_root):
        make_ticket(docs_root, 1, status="ready", extra="priority: 3\n", slug="low")
        make_ticket(docs_root, 2, status="ready", extra="priority: 1\n", slug="high")
        make_ticket(docs_root, 3, status="draft", extra="priority: 1\n", slug="draft")
        ticket = find_next_ticket(docs_root)
        assert ticket is not None and ticket.id == "tkt-002"

    def test_ties_break_on_lower_id(self, docs_root):
        make_ticket(docs_root, 4, status="ready", slug="later")
        make_ticket(docs_root, 2, status="ready", slug="earlier")
        assert find_next_ticket(docs_root).id == "tkt-002"

    def test_missing_priority_counts_as_three(self, docs_root):
        make_ticket(docs_root, 1, status="ready", slug="default")
        make_ticket(docs_root, 2, status="ready", extra="priority: 4\n", slug="lowprio")
        assert find_next_ticket(docs_root).id == "tkt-001"

    def test_blocked_by_unfinished_dependency(self, docs_root):
        make_ticket(docs_root, 1, status="in-progress", slug="dep")
        make_ticket(
            docs_root, 2, status="ready", extra="priority: 1\ndepends_on: [tkt-001]\n", slug="blk"
        )
        make_ticket(docs_root, 3, status="ready", extra="priority: 2\n", slug="free")
        assert find_next_ticket(docs_root).id == "tkt-003"

    def test_done_dependency_unblocks(self, docs_root):
        make_ticket(docs_root, 1, status="done", slug="dep")
        make_ticket(docs_root, 2, status="ready", extra="depends_on: [tkt-001]\n", slug="blk")
        assert find_next_ticket(docs_root).id == "tkt-002"

    def test_archived_dependency_unblocks(self, docs_root):
        make_ticket(docs_root, 1, status="done", directory="archive", slug="dep")
        make_ticket(docs_root, 2, status="ready", extra="depends_on: [tkt-001]\n", slug="blk")
        assert find_next_ticket(docs_root).id == "tkt-002"

    def test_no_ready_tickets(self, docs_root):
        make_ticket(docs_root, 1, status="draft")
        assert find_next_ticket(docs_root) is None


class TestCreateTicket:
    def test_creates_valid_ticket(self, docs_root):
        make_epic(docs_root, 1)
        path = create_ticket(docs_root, "Export tasks as CSV", epic="ep-001", priority=2)
        assert path.name == "tkt-001-export-tasks-as-csv.md"
        report = validate_docs(docs_root)
        assert report.ok, [i.format() for i in report.issues]

    def test_default_status_is_draft(self, docs_root):
        path = create_ticket(docs_root, "Something")
        assert "status: draft" in path.read_text(encoding="utf-8")

    def test_id_scan_includes_archive(self, docs_root):
        make_ticket(docs_root, 5, directory="archive", status="done", slug="old")
        path = create_ticket(docs_root, "New work")
        assert path.name.startswith("tkt-006-")

    def test_unknown_epic_rejected(self, docs_root):
        with pytest.raises(ValueError, match="unknown epic"):
            create_ticket(docs_root, "X", epic="ep-099")

    def test_title_with_quotes_stays_valid(self, docs_root):
        create_ticket(docs_root, 'Handle "quoted" input: colons, too')
        report = validate_docs(docs_root)
        assert report.ok, [i.format() for i in report.issues]

    def test_missing_tickets_dir(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            create_ticket(tmp_path / "docs", "X")


class TestCreateEpic:
    def test_creates_valid_epic(self, docs_root):
        path = create_epic(docs_root, "Team collaboration")
        assert path.name == "ep-001-team-collaboration.md"
        assert "status: draft" in path.read_text(encoding="utf-8")
        report = validate_docs(docs_root)
        assert report.ok, [i.format() for i in report.issues]


class TestArchive:
    def test_dry_run_moves_nothing(self, docs_root):
        done = make_ticket(docs_root, 1, status="done", slug="finished")
        moves = archive_done(docs_root, apply=False)
        assert len(moves) == 1
        assert done.exists()
        assert not (docs_root / "archive" / done.name).exists()

    def test_apply_moves_done_tickets_only(self, docs_root):
        done = make_ticket(docs_root, 1, status="done", slug="finished")
        active = make_ticket(docs_root, 2, status="ready", slug="active")
        moves = archive_done(docs_root, apply=True)
        assert len(moves) == 1
        assert not done.exists()
        assert (docs_root / "archive" / done.name).exists()
        assert active.exists()
        report = validate_docs(docs_root)
        assert report.ok, [i.format() for i in report.issues]

    def test_nothing_to_archive(self, docs_root):
        make_ticket(docs_root, 1, status="ready")
        assert archive_done(docs_root, apply=True) == []

    def test_collision_in_archive_raises(self, docs_root):
        make_ticket(docs_root, 1, status="done", slug="dup")
        make_ticket(docs_root, 1, status="done", slug="dup", directory="archive")
        with pytest.raises(FileExistsError):
            archive_done(docs_root, apply=True)
