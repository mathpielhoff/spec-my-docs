"""Operations on a /docs tree: create documents, pick the next ticket, archive.

These functions are the same primitives the CLI exposes, kept importable so
other tools (MCP servers, scripts, editors) can reuse them.
"""

from __future__ import annotations

import datetime as _dt
import json
import re
from importlib import resources
from pathlib import Path

from specmydoc.ids import next_id
from specmydoc.parser import Document, ParseError, parse_file, parse_text

DEFAULT_PRIORITY = 3


def slugify(title: str) -> str:
    """Turn a title into a file-name slug (lowercase, dash-separated)."""
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    slug = slug[:60].rstrip("-")
    return slug or "untitled"


def _template_body(name: str) -> str:
    """Return the markdown body (sections) of a packaged template."""
    text = resources.files("specmydoc").joinpath("templates", f"{name}.md").read_text(
        encoding="utf-8"
    )
    _, body, _ = parse_text(text)
    return body.lstrip("\n")


_PLAIN_YAML = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 _./()'-]*$")
_YAML_KEYWORDS = frozenset({"true", "false", "yes", "no", "on", "off", "null", "none"})


def _yaml_value(value: object) -> str:
    if isinstance(value, str):
        # Keep simple values unquoted for readability; JSON-quote anything
        # YAML could misread (JSON strings are valid YAML and escape safely).
        if (
            _PLAIN_YAML.match(value)
            and not value.endswith(" ")
            and value.lower() not in _YAML_KEYWORDS
        ):
            return value
        return json.dumps(value)
    return str(value)


def _write_document(path: Path, fields: list[tuple[str, object]], body: str) -> None:
    lines = ["---"]
    lines.extend(f"{key}: {_yaml_value(value)}" for key, value in fields)
    lines.append("---")
    content = "\n".join(lines) + "\n\n" + body.rstrip("\n") + "\n"
    path.write_text(content, encoding="utf-8")


def load_tickets(docs_root: Path, include_archive: bool = True) -> list[Document]:
    """Parse every ticket in tickets/ (and optionally archive/), skipping unparseable files."""
    docs_root = Path(docs_root)
    directories = [docs_root / "tickets"]
    if include_archive:
        directories.append(docs_root / "archive")
    tickets: list[Document] = []
    for directory in directories:
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.md")):
            if not path.name.startswith("tkt-"):
                continue
            try:
                tickets.append(parse_file(path))
            except ParseError:
                continue
    return tickets


def find_next_ticket(docs_root: Path) -> Document | None:
    """Return the highest-priority ``ready`` ticket whose dependencies are all done.

    Priority 1 beats priority 5; ties break on the lower ticket ID. Tickets in
    /archive are never candidates but do count as completed dependencies.
    """
    docs_root = Path(docs_root)
    tickets = load_tickets(docs_root, include_archive=True)

    completed = {
        t.id
        for t in tickets
        if t.id and (t.status == "done" or (t.path and "archive" in t.path.parts))
    }

    def is_candidate(ticket: Document) -> bool:
        if ticket.status != "ready":
            return False
        if ticket.path and "archive" in ticket.path.parts:
            return False
        depends_on = ticket.frontmatter.get("depends_on") or []
        return all(dep in completed for dep in depends_on if isinstance(dep, str))

    candidates = [t for t in tickets if is_candidate(t)]

    def sort_key(ticket: Document) -> tuple[int, str]:
        priority = ticket.frontmatter.get("priority")
        if not isinstance(priority, int):
            priority = DEFAULT_PRIORITY
        return (priority, ticket.id or "")

    candidates.sort(key=sort_key)
    return candidates[0] if candidates else None


def create_ticket(
    docs_root: Path,
    title: str,
    epic: str | None = None,
    priority: int = DEFAULT_PRIORITY,
    status: str = "draft",
    body: str | None = None,
) -> Path:
    """Create a new, standard-conforming ticket file and return its path."""
    docs_root = Path(docs_root)
    tickets_dir = docs_root / "tickets"
    if not tickets_dir.is_dir():
        raise FileNotFoundError(
            f"no tickets/ directory under {docs_root} — run 'specmydoc init' first"
        )
    if epic is not None and not _epic_exists(docs_root, epic):
        raise ValueError(f"unknown epic '{epic}': no such epic in product/ or archive/")

    ticket_id = next_id(docs_root, "tkt")
    fields: list[tuple[str, object]] = [
        ("id", ticket_id),
        ("title", title),
        ("status", status),
    ]
    if epic is not None:
        fields.append(("epic", epic))
    fields.append(("priority", priority))
    fields.append(("created", _dt.date.today().isoformat()))

    path = tickets_dir / f"{ticket_id}-{slugify(title)}.md"
    _write_document(path, fields, body if body is not None else _template_body("ticket"))
    return path


def create_epic(
    docs_root: Path,
    title: str,
    status: str = "draft",
    body: str | None = None,
) -> Path:
    """Create a new, standard-conforming epic file and return its path."""
    docs_root = Path(docs_root)
    product_dir = docs_root / "product"
    if not product_dir.is_dir():
        raise FileNotFoundError(
            f"no product/ directory under {docs_root} — run 'specmydoc init' first"
        )

    epic_id = next_id(docs_root, "ep")
    fields: list[tuple[str, object]] = [
        ("id", epic_id),
        ("title", title),
        ("status", status),
        ("created", _dt.date.today().isoformat()),
    ]
    path = product_dir / f"{epic_id}-{slugify(title)}.md"
    _write_document(path, fields, body if body is not None else _template_body("epic"))
    return path


def _epic_exists(docs_root: Path, epic_id: str) -> bool:
    for dirname in ("product", "archive"):
        directory = docs_root / dirname
        if not directory.is_dir():
            continue
        for path in directory.rglob("*.md"):
            if path.name.startswith(f"{epic_id}-") or path.name == f"{epic_id}.md":
                return True
    return False


def archive_done(docs_root: Path, apply: bool = False) -> list[tuple[Path, Path]]:
    """Move ``done`` tickets from tickets/ to archive/.

    Returns the list of (source, destination) moves. With ``apply=False`` (the
    default) nothing is moved — callers get a dry-run plan.
    """
    docs_root = Path(docs_root)
    tickets_dir = docs_root / "tickets"
    archive_dir = docs_root / "archive"
    moves: list[tuple[Path, Path]] = []
    if not tickets_dir.is_dir():
        return moves

    for path in sorted(tickets_dir.glob("tkt-*.md")):
        try:
            doc = parse_file(path)
        except ParseError:
            continue
        if doc.status != "done":
            continue
        destination = archive_dir / path.name
        if destination.exists():
            raise FileExistsError(
                f"cannot archive {path.name}: {destination} already exists"
            )
        moves.append((path, destination))

    if apply and moves:
        archive_dir.mkdir(parents=True, exist_ok=True)
        for source, destination in moves:
            source.rename(destination)
    return moves
