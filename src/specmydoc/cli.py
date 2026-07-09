"""specmydoc command line interface."""

from __future__ import annotations

import json
from pathlib import Path

import click

from specmydoc import STANDARD_VERSION, __version__
from specmydoc.init import init_docs
from specmydoc.ops import archive_done, create_epic, create_ticket, find_next_ticket
from specmydoc.validator import validate_docs

_DOCS_ARG = click.argument(
    "path",
    default="docs",
    type=click.Path(path_type=Path),
    metavar="[DOCS_DIR]",
)


@click.group(context_settings={"help_option_names": ["-h", "--help"]})
@click.version_option(
    __version__, message=f"specmydoc {__version__} (standard v{STANDARD_VERSION})"
)
def main() -> None:
    """Specs and tickets as markdown in your repo — structured for AI coding agents.

    Typical flow:

    \b
      specmydoc init                 # create the /docs tree
      specmydoc new ticket "Title"   # add work
      specmydoc validate             # check everything against the standard
      specmydoc next                 # what should be picked up next?
      specmydoc archive --apply      # move done tickets to /archive

    Full standard: https://github.com/mathpielhoff/spec-my-docs/blob/main/spec/standard.md
    """


@main.command()
@_DOCS_ARG
@click.option("--empty", is_flag=True, help="Do not create the sample epic and tickets.")
def init(path: Path, empty: bool) -> None:
    """Create the /docs tree (default: ./docs).

    Safe to re-run: existing files are never overwritten.

    \b
      specmydoc init
      specmydoc init docs --empty
    """
    created = init_docs(path, empty=empty)
    if not created:
        click.echo(f"Nothing to do: {path} is already initialized.")
        return
    for item in created:
        kind = "dir " if item.is_dir() else "file"
        click.echo(f"  created {kind}  {item}")
    click.secho(f"\n✓ Initialized {path}", fg="green")
    click.echo("Next: fill in docs/architecture.md, then run 'specmydoc validate'.")
    click.echo(
        "Tip: in Claude Code, the 'init-docs' skill scans your project and writes "
        "a real architecture.md and starting backlog for you."
    )


@main.command()
@_DOCS_ARG
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json"]),
    default="text",
    show_default=True,
    help="Output format. Use json for tooling/CI integrations.",
)
def validate(path: Path, output_format: str) -> None:
    """Validate every spec and ticket under DOCS_DIR (default: ./docs).

    Exits with a non-zero status code when any document is invalid, so it can
    gate CI.

    \b
      specmydoc validate
      specmydoc validate examples/todo-app/docs --format json
    """
    report = validate_docs(path)
    if output_format == "json":
        click.echo(report.to_json())
    else:
        for issue in report.issues:
            click.echo(issue.format())
        if report.ok:
            click.secho(
                f"✓ {report.files_checked} file(s) valid in {path}", fg="green"
            )
        else:
            click.secho(
                f"✖ {len(report.issues)} error(s) in {report.files_checked} file(s)",
                fg="red",
            )
    if not report.ok:
        raise SystemExit(1)


@main.command(name="next")
@_DOCS_ARG
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json"]),
    default="text",
    show_default=True,
    help="Output format. Use json for tooling/scripts.",
)
def next_ticket(path: Path, output_format: str) -> None:
    """Show the most important ticket to pick up next.

    Picks the highest-priority ticket with status 'ready' whose depends_on
    tickets are all done. Priority 1 is the most urgent; ties break on the
    lower ticket ID.

    \b
      specmydoc next
      specmydoc next docs --format json
    """
    ticket = find_next_ticket(path)
    if output_format == "json":
        if ticket is None:
            click.echo(json.dumps({"ticket": None}))
        else:
            click.echo(
                json.dumps(
                    {"ticket": ticket.frontmatter, "path": str(ticket.path)}, indent=2
                )
            )
        return
    if ticket is None:
        click.echo("No ready ticket found (nothing with status 'ready' and satisfied deps).")
        return
    fm = ticket.frontmatter
    details = [f"priority {fm.get('priority', 3)}"]
    if fm.get("epic"):
        details.append(f"epic {fm['epic']}")
    click.secho(f"{ticket.id}  {fm.get('title', '')}", bold=True)
    click.echo(f"  {', '.join(details)}")
    click.echo(f"  {ticket.path}")


@main.group()
def new() -> None:
    """Create a new document with an auto-generated ID."""


@new.command(name="ticket")
@click.argument("title")
@click.option("--epic", default=None, metavar="EP-ID", help="Epic this ticket belongs to.")
@click.option(
    "--priority",
    default=3,
    show_default=True,
    type=click.IntRange(1, 5),
    help="1 (most urgent) to 5 (least urgent).",
)
@click.option(
    "--path",
    "docs_dir",
    default="docs",
    show_default=True,
    type=click.Path(path_type=Path),
    help="Docs directory.",
)
def new_ticket(title: str, epic: str, priority: int, docs_dir: Path) -> None:
    """Create a ticket in draft status.

    \b
      specmydoc new ticket "Export tasks as CSV"
      specmydoc new ticket "Export tasks as CSV" --epic ep-007 --priority 2
    """
    try:
        path = create_ticket(docs_dir, title, epic=epic, priority=priority)
    except (FileNotFoundError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    click.secho(f"✓ Created {path}", fg="green")
    click.echo("Fill in the Context and Acceptance criteria sections, then set status: ready.")


@new.command(name="epic")
@click.argument("title")
@click.option(
    "--path",
    "docs_dir",
    default="docs",
    show_default=True,
    type=click.Path(path_type=Path),
    help="Docs directory.",
)
def new_epic(title: str, docs_dir: Path) -> None:
    """Create an epic in draft status.

    \b
      specmydoc new epic "Team collaboration"
    """
    try:
        path = create_epic(docs_dir, title)
    except FileNotFoundError as exc:
        raise click.ClickException(str(exc)) from exc
    click.secho(f"✓ Created {path}", fg="green")


@main.command()
@_DOCS_ARG
@click.option(
    "--apply",
    "apply_moves",
    is_flag=True,
    help="Actually move the files. Without this flag, only shows what would move.",
)
def archive(path: Path, apply_moves: bool) -> None:
    """Move done tickets from tickets/ to archive/ (dry-run by default).

    \b
      specmydoc archive           # preview
      specmydoc archive --apply   # move the files
    """
    try:
        moves = archive_done(path, apply=apply_moves)
    except FileExistsError as exc:
        raise click.ClickException(str(exc)) from exc
    if not moves:
        click.echo("Nothing to archive: no tickets with status 'done' in tickets/.")
        return
    verb = "moved" if apply_moves else "would move"
    for source, destination in moves:
        click.echo(f"  {verb}  {source}  ->  {destination}")
    if apply_moves:
        click.secho(f"✓ Archived {len(moves)} ticket(s)", fg="green")
    else:
        click.echo(f"\nDry run: {len(moves)} ticket(s) to archive. Re-run with --apply to move.")


if __name__ == "__main__":
    main()
