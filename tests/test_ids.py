from __future__ import annotations

import pytest

from conftest import make_epic, make_ticket, write_doc
from specmydoc.ids import existing_ids, next_id


def test_next_id_on_empty_tree(docs_root):
    assert next_id(docs_root, "tkt") == "tkt-001"
    assert next_id(docs_root, "ep") == "ep-001"
    assert next_id(docs_root, "dec") == "dec-001"


def test_next_id_increments_past_highest(docs_root):
    make_ticket(docs_root, 1)
    make_ticket(docs_root, 7, slug="seven")
    assert next_id(docs_root, "tkt") == "tkt-008"


def test_archive_ids_are_never_reused(docs_root):
    make_ticket(docs_root, 9, directory="archive", status="done", slug="archived")
    assert next_id(docs_root, "tkt") == "tkt-010"


def test_prefixes_are_independent(docs_root):
    make_ticket(docs_root, 5, slug="five")
    make_epic(docs_root, 2)
    assert next_id(docs_root, "tkt") == "tkt-006"
    assert next_id(docs_root, "ep") == "ep-003"
    assert next_id(docs_root, "dec") == "dec-001"


def test_frontmatter_id_counts_even_when_filename_disagrees(docs_root):
    write_doc(
        docs_root, "tickets/tkt-002-x.md", "---\nid: tkt-042\ntitle: X\nstatus: ready\n---\nb\n"
    )
    ids = existing_ids(docs_root)
    assert {"tkt-002", "tkt-042"} <= ids
    assert next_id(docs_root, "tkt") == "tkt-043"


def test_unparseable_files_still_contribute_filename_ids(docs_root):
    write_doc(docs_root, "tickets/tkt-003-broken.md", "no frontmatter at all\n")
    assert next_id(docs_root, "tkt") == "tkt-004"


def test_unknown_prefix_rejected(docs_root):
    with pytest.raises(ValueError):
        next_id(docs_root, "story")


def test_ids_can_grow_beyond_three_digits(docs_root):
    write_doc(
        docs_root,
        "tickets/tkt-1042-big.md",
        "---\nid: tkt-1042\ntitle: Big\nstatus: ready\n---\nb\n",
    )
    assert next_id(docs_root, "tkt") == "tkt-1043"
