from __future__ import annotations

from specmydoc.init import init_docs
from specmydoc.validator import validate_docs


def test_init_creates_full_tree(tmp_path):
    root = tmp_path / "docs"
    created = init_docs(root)
    for name in ("product", "tickets", "archive", "decisions"):
        assert (root / name).is_dir()
    assert (root / "architecture.md").is_file()
    assert (root / "archive" / ".gitkeep").is_file()
    assert created

    epics = list((root / "product").glob("ep-*.md"))
    tickets = list((root / "tickets").glob("tkt-*.md"))
    assert len(epics) == 1
    assert len(tickets) == 2


def test_init_result_validates_cleanly(tmp_path):
    root = tmp_path / "docs"
    init_docs(root)
    report = validate_docs(root)
    assert report.ok, [i.format() for i in report.issues]


def test_init_empty_skips_samples(tmp_path):
    root = tmp_path / "docs"
    init_docs(root, empty=True)
    assert not list((root / "product").glob("*.md"))
    assert not list((root / "tickets").glob("*.md"))
    report = validate_docs(root)
    assert report.ok


def test_init_is_idempotent(tmp_path):
    root = tmp_path / "docs"
    init_docs(root)
    architecture_before = (root / "architecture.md").read_text(encoding="utf-8")
    (root / "architecture.md").write_text("# My custom architecture\n", encoding="utf-8")

    created_again = init_docs(root)

    assert created_again == []
    # Existing files are never overwritten.
    assert (root / "architecture.md").read_text(encoding="utf-8") == "# My custom architecture\n"
    assert architecture_before != "# My custom architecture\n"
    # Samples are not duplicated.
    assert len(list((root / "tickets").glob("tkt-*.md"))) == 2


def test_init_on_partially_existing_tree_only_fills_gaps(tmp_path):
    root = tmp_path / "docs"
    (root / "tickets").mkdir(parents=True)
    (root / "tickets" / "tkt-001-mine.md").write_text(
        "---\nid: tkt-001\ntitle: Mine\nstatus: ready\n---\nb\n", encoding="utf-8"
    )
    init_docs(root)
    # Existing user content means no samples are added.
    assert len(list((root / "tickets").glob("tkt-*.md"))) == 1
    assert (root / "product").is_dir()
    assert (root / "architecture.md").is_file()
