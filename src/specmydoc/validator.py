"""Validate a /docs tree against the SpecMyDoc standard.

Every issue carries the file it was found in, the line number when it can be
determined, and the frontmatter field it relates to — so both humans and CI
logs can jump straight to the problem.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from dataclasses import field as dataclass_field
from importlib import resources
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from specmydoc.parser import Document, ParseError, parse_file

#: Directories of a /docs tree mapped to the document type they contain.
TYPED_DIRS = {
    "product": "epic",
    "tickets": "ticket",
    "decisions": "decision",
}

#: ID prefixes mapped to document types (used for files in /archive).
PREFIX_TYPES = {
    "tkt": "ticket",
    "ep": "epic",
    "dec": "decision",
}

TICKET_STATUSES = ("draft", "ready", "in-progress", "review", "done")
EPIC_STATUSES = ("draft", "active", "done")
DECISION_STATUSES = ("proposed", "accepted", "rejected", "superseded")


@dataclass
class Issue:
    """A single validation error."""

    file: str
    message: str
    line: int | None = None
    field: str | None = None

    def format(self) -> str:
        location = self.file if self.line is None else f"{self.file}:{self.line}"
        prefix = f"[{self.field}] " if self.field else ""
        return f"{location}: {prefix}{self.message}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "file": self.file,
            "line": self.line,
            "field": self.field,
            "message": self.message,
        }


@dataclass
class Report:
    """Result of validating a docs tree."""

    docs_root: Path
    issues: list[Issue] = dataclass_field(default_factory=list)
    files_checked: int = 0

    @property
    def ok(self) -> bool:
        return not self.issues

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.ok,
            "docs_root": str(self.docs_root),
            "files_checked": self.files_checked,
            "errors": [issue.to_dict() for issue in self.issues],
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2)


def load_schema(doc_type: str) -> dict[str, Any]:
    """Load the packaged JSON Schema for a document type (ticket, epic, decision)."""
    schema_file = resources.files("specmydoc").joinpath("schemas", f"{doc_type}.json")
    return json.loads(schema_file.read_text(encoding="utf-8"))


def _relative(path: Path, docs_root: Path) -> str:
    try:
        return str(path.relative_to(docs_root.parent))
    except ValueError:
        return str(path)


def collect_typed_files(docs_root: Path) -> list[tuple[Path, str, Issue | None]]:
    """Find every typed document under a docs root.

    Returns (path, doc_type, issue) tuples; ``issue`` is set (and ``doc_type``
    empty) when the type cannot be determined, e.g. an unrecognized file name
    in /archive.
    """
    found: list[tuple[Path, str, Issue | None]] = []
    for dirname, doc_type in TYPED_DIRS.items():
        directory = docs_root / dirname
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.md")):
            found.append((path, doc_type, None))

    archive = docs_root / "archive"
    if archive.is_dir():
        for path in sorted(archive.rglob("*.md")):
            prefix = path.name.split("-", 1)[0]
            doc_type = PREFIX_TYPES.get(prefix)
            if doc_type is None:
                found.append(
                    (
                        path,
                        "",
                        Issue(
                            file=_relative(path, docs_root),
                            message=(
                                "cannot determine document type from file name: archived "
                                "files must keep their original name "
                                "(tkt-*, ep-* or dec-*)"
                            ),
                        ),
                    )
                )
            else:
                found.append((path, doc_type, None))
    return found


def _schema_issues(doc: Document, doc_type: str, rel_path: str) -> list[Issue]:
    validator = Draft202012Validator(load_schema(doc_type))
    issues: list[Issue] = []
    for error in sorted(validator.iter_errors(doc.frontmatter), key=lambda e: str(e.path)):
        field_name: str | None = None
        message = error.message

        if error.validator == "required":
            match = re.match(r"'(.+?)' is a required property", error.message)
            field_name = match.group(1) if match else None
            message = f"missing required field '{field_name}'"
        elif error.validator == "additionalProperties":
            properties = set(error.schema.get("properties", {}))
            unknown = sorted(set(error.instance) - properties)
            message = (
                f"unknown field(s): {', '.join(unknown)} — "
                f"a {doc_type} only allows: {', '.join(sorted(properties))}"
            )
        elif error.path:
            field_name = str(error.path[0])
            if error.validator == "enum":
                allowed = ", ".join(str(v) for v in error.validator_value)
                message = f"invalid value '{error.instance}': must be one of: {allowed}"
            elif error.validator == "pattern":
                message = (
                    f"invalid value '{error.instance}': must match pattern "
                    f"'{error.validator_value}'"
                )
            elif error.validator == "type":
                message = (
                    f"invalid type: expected {error.validator_value}, "
                    f"got '{error.instance}'"
                )

        issues.append(
            Issue(
                file=rel_path,
                line=doc.field_lines.get(field_name) if field_name else None,
                field=field_name,
                message=message,
            )
        )
    return issues


def validate_docs(docs_root: Path) -> Report:
    """Validate every typed document under ``docs_root``.

    Checks, in order: parseability, schema conformance, file name / id
    agreement, id uniqueness (including /archive), and cross-references
    (ticket → epic, ticket → depends_on).
    """
    docs_root = Path(docs_root)
    report = Report(docs_root=docs_root)

    if not docs_root.is_dir():
        report.issues.append(
            Issue(file=str(docs_root), message="docs directory not found")
        )
        return report

    if not any((docs_root / name).is_dir() for name in (*TYPED_DIRS, "archive")):
        report.issues.append(
            Issue(
                file=str(docs_root),
                message=(
                    "not a SpecMyDoc docs directory: expected at least one of "
                    "product/, tickets/, decisions/, archive/ "
                    "(run 'specmydoc init' to create one)"
                ),
            )
        )
        return report

    documents: list[tuple[Document, str, str]] = []  # (doc, doc_type, rel_path)
    for path, doc_type, issue in collect_typed_files(docs_root):
        if issue is not None:
            report.files_checked += 1
            report.issues.append(issue)
            continue
        rel_path = _relative(path, docs_root)
        report.files_checked += 1
        try:
            doc = parse_file(path)
        except ParseError as exc:
            report.issues.append(Issue(file=rel_path, line=exc.line, message=exc.message))
            continue
        documents.append((doc, doc_type, rel_path))

    seen_ids: dict[str, str] = {}
    epic_ids: set[str] = set()
    ticket_ids: set[str] = set()
    done_or_archived: set[str] = set()

    for doc, doc_type, rel_path in documents:
        report.issues.extend(_schema_issues(doc, doc_type, rel_path))

        doc_id = doc.id
        if not doc_id:
            continue

        name = doc.path.name if doc.path else ""
        if name != f"{doc_id}.md" and not name.startswith(f"{doc_id}-"):
            report.issues.append(
                Issue(
                    file=rel_path,
                    line=doc.field_lines.get("id"),
                    field="id",
                    message=(
                        f"file name does not match id: expected the file to be named "
                        f"'{doc_id}.md' or '{doc_id}-<slug>.md'"
                    ),
                )
            )

        if doc_id in seen_ids:
            report.issues.append(
                Issue(
                    file=rel_path,
                    line=doc.field_lines.get("id"),
                    field="id",
                    message=f"duplicate id '{doc_id}' (already used by {seen_ids[doc_id]})",
                )
            )
        else:
            seen_ids[doc_id] = rel_path

        if doc_type == "epic":
            epic_ids.add(doc_id)
        elif doc_type == "ticket":
            ticket_ids.add(doc_id)
            in_archive = doc.path is not None and "archive" in doc.path.parts
            if doc.status == "done" or in_archive:
                done_or_archived.add(doc_id)

    for doc, doc_type, rel_path in documents:
        if doc_type != "ticket":
            continue
        epic_ref = doc.frontmatter.get("epic")
        if isinstance(epic_ref, str) and epic_ref and epic_ref not in epic_ids:
            report.issues.append(
                Issue(
                    file=rel_path,
                    line=doc.field_lines.get("epic"),
                    field="epic",
                    message=f"unknown epic '{epic_ref}': no such epic in product/ or archive/",
                )
            )
        depends_on = doc.frontmatter.get("depends_on")
        if isinstance(depends_on, list):
            for dep in depends_on:
                if isinstance(dep, str) and dep not in ticket_ids:
                    report.issues.append(
                        Issue(
                            file=rel_path,
                            line=doc.field_lines.get("depends_on"),
                            field="depends_on",
                            message=f"unknown ticket '{dep}' in depends_on",
                        )
                    )

    report.issues.sort(key=lambda issue: (issue.file, issue.line or 0, issue.field or ""))
    return report
