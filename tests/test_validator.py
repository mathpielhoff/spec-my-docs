from __future__ import annotations

from conftest import make_epic, make_ticket, write_doc
from specmydoc.validator import validate_docs


def issues_by_message(report, fragment):
    return [issue for issue in report.issues if fragment in issue.message]


def test_valid_tree_passes(docs_root):
    make_epic(docs_root, 1)
    make_ticket(docs_root, 1, extra="epic: ep-001\npriority: 2\n")
    make_ticket(docs_root, 2, status="draft", slug="second", extra="")
    report = validate_docs(docs_root)
    assert report.ok, [i.format() for i in report.issues]
    assert report.files_checked == 3


def test_missing_docs_dir(tmp_path):
    report = validate_docs(tmp_path / "nope")
    assert not report.ok
    assert "not found" in report.issues[0].message


def test_directory_without_docs_structure(tmp_path):
    report = validate_docs(tmp_path)
    assert not report.ok
    assert "not a SpecMyDoc docs directory" in report.issues[0].message


def test_unknown_status_reports_field_and_line(docs_root):
    make_ticket(docs_root, 1, status="wip")
    report = validate_docs(docs_root)
    assert not report.ok
    issue = report.issues[0]
    assert issue.field == "status"
    assert issue.line == 4  # status is the 3rd frontmatter field
    assert "must be one of" in issue.message


def test_missing_required_field(docs_root):
    write_doc(docs_root, "tickets/tkt-001-x.md", "---\nid: tkt-001\nstatus: ready\n---\nbody\n")
    report = validate_docs(docs_root)
    assert issues_by_message(report, "missing required field 'title'")


def test_unknown_field_is_rejected(docs_root):
    write_doc(
        docs_root,
        "tickets/tkt-001-x.md",
        "---\nid: tkt-001\ntitle: X\nstatus: ready\nassignee: bob\n---\nbody\n",
    )
    report = validate_docs(docs_root)
    matches = issues_by_message(report, "unknown field(s): assignee")
    assert matches


def test_bad_id_pattern(docs_root):
    write_doc(docs_root, "tickets/tkt-1-x.md", "---\nid: tkt-1\ntitle: X\nstatus: ready\n---\nb\n")
    report = validate_docs(docs_root)
    assert any(issue.field == "id" and "pattern" in issue.message for issue in report.issues)


def test_priority_out_of_range(docs_root):
    make_ticket(docs_root, 1, extra="priority: 9\n")
    report = validate_docs(docs_root)
    assert any(issue.field == "priority" for issue in report.issues)


def test_filename_must_match_id(docs_root):
    write_doc(
        docs_root, "tickets/export-csv.md", "---\nid: tkt-001\ntitle: X\nstatus: ready\n---\nb\n"
    )
    report = validate_docs(docs_root)
    assert issues_by_message(report, "file name does not match id")


def test_duplicate_ids_are_reported_including_archive(docs_root):
    make_ticket(docs_root, 1, slug="original")
    make_ticket(docs_root, 1, slug="copy", directory="archive", status="done")
    report = validate_docs(docs_root)
    assert issues_by_message(report, "duplicate id 'tkt-001'")


def test_unknown_epic_reference(docs_root):
    make_ticket(docs_root, 1, extra="epic: ep-099\n")
    report = validate_docs(docs_root)
    matches = issues_by_message(report, "unknown epic 'ep-099'")
    assert matches
    assert matches[0].field == "epic"


def test_archived_epic_satisfies_reference(docs_root):
    write_doc(
        docs_root,
        "archive/ep-001-old-epic.md",
        "---\nid: ep-001\ntitle: Old\nstatus: done\n---\nb\n",
    )
    make_ticket(docs_root, 1, extra="epic: ep-001\n")
    report = validate_docs(docs_root)
    assert report.ok, [i.format() for i in report.issues]


def test_unknown_depends_on_reference(docs_root):
    make_ticket(docs_root, 1, extra="depends_on: [tkt-099]\n")
    report = validate_docs(docs_root)
    assert issues_by_message(report, "unknown ticket 'tkt-099' in depends_on")


def test_invalid_yaml_reported_with_line(docs_root):
    write_doc(docs_root, "tickets/tkt-001-x.md", "---\nid: tkt-001\ntitle: [oops\n---\nb\n")
    report = validate_docs(docs_root)
    assert issues_by_message(report, "invalid YAML")


def test_missing_frontmatter_reported(docs_root):
    write_doc(docs_root, "tickets/tkt-001-x.md", "# no frontmatter\n")
    report = validate_docs(docs_root)
    assert issues_by_message(report, "missing frontmatter")


def test_archive_file_with_unknown_prefix(docs_root):
    write_doc(docs_root, "archive/notes.md", "---\nid: tkt-001\n---\nb\n")
    report = validate_docs(docs_root)
    assert issues_by_message(report, "cannot determine document type")


def test_decision_requires_date(docs_root):
    write_doc(
        docs_root,
        "decisions/dec-001-choice.md",
        "---\nid: dec-001\ntitle: Choice\nstatus: accepted\n---\nb\n",
    )
    report = validate_docs(docs_root)
    assert issues_by_message(report, "missing required field 'date'")


def test_valid_decision_passes(docs_root):
    write_doc(
        docs_root,
        "decisions/dec-001-choice.md",
        "---\nid: dec-001\ntitle: Choice\nstatus: accepted\ndate: 2026-07-01\n---\nb\n",
    )
    report = validate_docs(docs_root)
    assert report.ok, [i.format() for i in report.issues]


def test_json_report_shape(docs_root):
    make_ticket(docs_root, 1, status="bogus")
    report = validate_docs(docs_root)
    data = report.to_dict()
    assert data["valid"] is False
    assert data["files_checked"] == 1
    error = data["errors"][0]
    assert set(error) == {"file", "line", "field", "message"}
