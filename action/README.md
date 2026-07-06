# Validate Docs (SpecMyDoc) — GitHub Action

Validates the specs and tickets in your `/docs` directory against the
[SpecMyDoc standard](../spec/standard.md). The job fails when any document is
invalid, with errors pointing at the file, line, and field.

## Usage

```yaml
name: Validate docs
on:
  pull_request:
    paths: ["docs/**"]
  push:
    branches: [main]
    paths: ["docs/**"]

jobs:
  validate-docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: mathpielhoff/spec-my-docs/action@v0.1.0
```

## Inputs

| Input            | Default  | Description                                              |
| ---------------- | -------- | -------------------------------------------------------- |
| `path`           | `docs`   | Path to the docs directory to validate.                  |
| `version`        | `latest` | `specmydoc` version to install from PyPI.                 |
| `python-version` | `3.12`   | Python version used to run specmydoc.                     |

## Example with a custom path

```yaml
      - uses: mathpielhoff/spec-my-docs/action@v0.1.0
        with:
          path: packages/api/docs
          version: "0.1.0"
```
