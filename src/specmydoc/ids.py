"""ID generation for SpecMyDoc documents.

IDs are sequential per prefix (``tkt-042``, ``ep-007``, ``dec-003``) and are
never reused: the scan that determines the next free number includes
``/archive``, so archiving a ticket cannot free its ID.
"""

from __future__ import annotations

import re
from pathlib import Path

from specmydoc.parser import ParseError, parse_file

ID_PATTERN = re.compile(r"^(tkt|ep|dec)-(\d{3,})")

#: Directories scanned for existing IDs. /archive is deliberately included.
SCANNED_DIRS = ("product", "tickets", "decisions", "archive")


def existing_ids(docs_root: Path) -> set[str]:
    """Collect every document ID in the docs tree, from file names and frontmatter."""
    docs_root = Path(docs_root)
    found: set[str] = set()
    for dirname in SCANNED_DIRS:
        directory = docs_root / dirname
        if not directory.is_dir():
            continue
        for path in directory.rglob("*.md"):
            match = ID_PATTERN.match(path.name)
            if match:
                found.add(f"{match.group(1)}-{match.group(2)}")
            try:
                doc = parse_file(path)
            except ParseError:
                continue
            if doc.id and ID_PATTERN.match(doc.id):
                found.add(doc.id)
    return found


def next_id(docs_root: Path, prefix: str) -> str:
    """Return the next free ID for a prefix (``tkt``, ``ep`` or ``dec``)."""
    if prefix not in ("tkt", "ep", "dec"):
        raise ValueError(f"unknown id prefix '{prefix}': expected tkt, ep or dec")
    highest = 0
    for doc_id in existing_ids(docs_root):
        match = ID_PATTERN.match(doc_id)
        if match and match.group(1) == prefix:
            highest = max(highest, int(match.group(2)))
    return f"{prefix}-{highest + 1:03d}"
