# Contributing

Thanks for helping build the SpecMyDoc standard and tooling.

## Development setup

```bash
git clone https://github.com/mathpielhoff/spec-my-docs
cd spec-my-docs
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

Run the checks CI runs:

```bash
pytest              # unit tests + dogfooding (the example validates itself)
ruff check src tests
```

## Repo invariants

- `spec/schemas/` and `templates/` are the canonical, human-facing copies;
  the package ships identical copies in `src/specmydoc/schemas/` and
  `src/specmydoc/templates/`. A test (`tests/test_repo_integrity.py`) fails if
  they drift — change both together.
- `examples/todo-app/docs` must always pass `specmydoc validate`.

## Changing the standard

The standard (`spec/standard.md`) is a versioned contract that other tools
depend on. Changes to it — new fields, new statuses, layout rules — go
through an **RFC issue** first
([template](.github/ISSUE_TEMPLATE/rfc.md)), so implementers can weigh in
before anything lands. Editorial fixes (typos, clarifications) can go
straight to a PR.

An accepted standard change ships as: standard text + schema update (both
copies) + validator support + tests + CHANGELOG entry + version bump.

## Changing the CLI / library

Regular PRs. Please include:

- Tests for the change (we keep the tricky cases: broken frontmatter,
  colliding ids, archive edge cases).
- Error messages that say **what to fix**, not just what is wrong.
- No new runtime dependencies without prior discussion — the dependency
  budget is `pyyaml`, `jsonschema`, `click`.

## Releases (maintainers)

1. Update `CHANGELOG.md` and the version in `pyproject.toml` +
   `src/specmydoc/__init__.py` (SemVer: the SaaS and other tools declare which
   standard version they support).
2. Tag `vX.Y.Z`, create a GitHub Release with notes.
3. Publish to PyPI (`python -m build && twine upload dist/*`).
