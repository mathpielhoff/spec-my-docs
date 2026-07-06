"""Parse markdown documents with YAML frontmatter.

A SpecMyDoc document is a markdown file that starts with a YAML frontmatter
block delimited by ``---`` lines. This module splits a file into its
frontmatter (as a dict) and its markdown body, and records the line number of
every top-level frontmatter field so validation errors can point at the exact
line.
"""

from __future__ import annotations

import datetime as _dt
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

FRONTMATTER_DELIMITER = "---"


class ParseError(Exception):
    """Raised when a document cannot be parsed as frontmatter + body."""

    def __init__(self, message: str, line: int | None = None):
        super().__init__(message)
        self.message = message
        self.line = line


@dataclass
class Document:
    """A parsed SpecMyDoc document."""

    path: Path | None
    frontmatter: dict[str, Any]
    body: str
    #: Line number (1-based, within the file) of each top-level frontmatter field.
    field_lines: dict[str, int] = field(default_factory=dict)

    @property
    def id(self) -> str | None:
        value = self.frontmatter.get("id")
        return value if isinstance(value, str) else None

    @property
    def status(self) -> str | None:
        value = self.frontmatter.get("status")
        return value if isinstance(value, str) else None


def _normalize(value: Any) -> Any:
    """Convert YAML-native dates to ISO strings so downstream code sees plain data."""
    if isinstance(value, _dt.datetime):
        return value.isoformat()
    if isinstance(value, _dt.date):
        return value.isoformat()
    if isinstance(value, list):
        return [_normalize(item) for item in value]
    if isinstance(value, dict):
        return {key: _normalize(item) for key, item in value.items()}
    return value


def parse_text(text: str) -> tuple[dict[str, Any], str, dict[str, int]]:
    """Split raw file content into (frontmatter, body, field_lines).

    Raises :class:`ParseError` when the frontmatter is missing, unterminated,
    not valid YAML, or not a mapping.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != FRONTMATTER_DELIMITER:
        raise ParseError(
            "missing frontmatter: the file must start with '---' on the first line",
            line=1,
        )

    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == FRONTMATTER_DELIMITER:
            end = index
            break
    if end is None:
        raise ParseError("unterminated frontmatter: no closing '---' found", line=1)

    frontmatter_text = "\n".join(lines[1:end])
    body = "\n".join(lines[end + 1 :])

    try:
        data = yaml.safe_load(frontmatter_text)
    except yaml.YAMLError as exc:
        line = None
        mark = getattr(exc, "problem_mark", None)
        if mark is not None:
            # +1 for zero-based mark, +1 for the opening delimiter line.
            line = mark.line + 2
        problem = getattr(exc, "problem", None) or str(exc)
        raise ParseError(f"invalid YAML in frontmatter: {problem}", line=line) from exc

    if data is None:
        raise ParseError("empty frontmatter: expected at least id, title and status", line=2)
    if not isinstance(data, dict):
        raise ParseError("frontmatter must be a YAML mapping of fields", line=2)

    field_lines: dict[str, int] = {}
    for offset, raw in enumerate(lines[1:end], start=2):
        if raw[:1] in (" ", "\t", "#", ""):
            continue
        if ":" not in raw:
            continue
        key = raw.split(":", 1)[0].strip()
        if key:
            field_lines.setdefault(key, offset)

    return _normalize(data), body, field_lines


def parse_file(path: Path) -> Document:
    """Parse a document from disk. Raises :class:`ParseError` on failure."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ParseError(f"cannot read file: {exc}") from exc
    frontmatter, body, field_lines = parse_text(text)
    return Document(path=path, frontmatter=frontmatter, body=body, field_lines=field_lines)
