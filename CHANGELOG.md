# Changelog

All notable changes to this project are documented here. The project follows
[Semantic Versioning](https://semver.org). Standard versions (the format
contract in `spec/standard.md`) are called out explicitly.

## [0.1.0] - 2026-07-06

First public release. Implements **standard v1.0**.

### Added

- **Standard v1.0** (`spec/standard.md`): the `/docs` layout, frontmatter
  contracts for tickets, epics and decisions (JSON Schemas in
  `spec/schemas/`), status lifecycles, naming and archiving conventions.
- **CLI** (`specmydoc` on PyPI): `init`, `validate` (text/JSON, CI-friendly
  exit codes), `next`, `new ticket` / `new epic` with auto IDs, `archive`
  with dry-run default.
- **GitHub Action** (`action/`): composite action validating `/docs` on push
  and pull requests.
- **Claude Code skills** (`skills/`): `take-next-ticket`, `finish-ticket`,
  `propose-ticket`, `scope-feature` — file-based, MCP-aware when available.
- **Example** (`examples/todo-app/`): fully-populated `/docs`, validated by
  this repo's CI with the framework itself.
- Starter **templates** (`templates/`) for architecture, epics, tickets and
  decisions.
