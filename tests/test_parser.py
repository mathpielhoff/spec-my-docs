from __future__ import annotations

import pytest

from specmydoc.parser import ParseError, parse_file, parse_text


def test_parses_frontmatter_body_and_field_lines():
    text = (
        "---\n"
        "id: tkt-001\n"
        "title: Hello\n"
        "created: 2026-07-01\n"
        "---\n"
        "\n"
        "## Context\n"
        "Body here.\n"
    )
    frontmatter, body, field_lines = parse_text(text)
    assert frontmatter["id"] == "tkt-001"
    assert frontmatter["title"] == "Hello"
    assert "## Context" in body
    assert field_lines == {"id": 2, "title": 3, "created": 4}


def test_yaml_dates_are_normalized_to_iso_strings():
    frontmatter, _, _ = parse_text("---\ncreated: 2026-07-01\n---\nbody\n")
    assert frontmatter["created"] == "2026-07-01"
    assert isinstance(frontmatter["created"], str)


def test_missing_frontmatter_is_a_parse_error():
    with pytest.raises(ParseError) as excinfo:
        parse_text("# Just markdown\n")
    assert "missing frontmatter" in excinfo.value.message
    assert excinfo.value.line == 1


def test_empty_file_is_a_parse_error():
    with pytest.raises(ParseError):
        parse_text("")


def test_unterminated_frontmatter_is_a_parse_error():
    with pytest.raises(ParseError) as excinfo:
        parse_text("---\nid: tkt-001\n")
    assert "unterminated" in excinfo.value.message


def test_invalid_yaml_reports_a_line_number():
    text = "---\nid: tkt-001\ntitle: [unclosed\n---\nbody\n"
    with pytest.raises(ParseError) as excinfo:
        parse_text(text)
    assert "invalid YAML" in excinfo.value.message
    assert excinfo.value.line is not None


def test_non_mapping_frontmatter_is_a_parse_error():
    with pytest.raises(ParseError) as excinfo:
        parse_text("---\n- a\n- b\n---\nbody\n")
    assert "mapping" in excinfo.value.message


def test_empty_frontmatter_is_a_parse_error():
    with pytest.raises(ParseError) as excinfo:
        parse_text("---\n---\nbody\n")
    assert "empty frontmatter" in excinfo.value.message


def test_parse_file_reads_from_disk(tmp_path):
    path = tmp_path / "tkt-001-x.md"
    path.write_text("---\nid: tkt-001\ntitle: X\nstatus: ready\n---\nbody\n", encoding="utf-8")
    doc = parse_file(path)
    assert doc.id == "tkt-001"
    assert doc.status == "ready"
    assert doc.path == path


def test_parse_file_missing_file_raises_parse_error(tmp_path):
    with pytest.raises(ParseError) as excinfo:
        parse_file(tmp_path / "nope.md")
    assert "cannot read file" in excinfo.value.message
