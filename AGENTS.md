# Repository Guidelines

## Project Structure & Module Organization

This is a Python 3.11+ Reddit research and data-collection workspace. Run
scripts from the repository root; there is no package installation or build step.

- `scripts/`: acquisition, MongoDB loading, auditing, and reporting CLIs;
  `collection_common.py` provides shared collection metadata helpers.
- `tests/`: unit tests for archive downloading, monitoring, and progress reporting.
- `collections/<domain>/`: TOML manifests, candidate lists, catalogues, selections,
  reviewed targets, and inventories. JSON Schema references live in `collections/schemas/`.
- `docs/operations/collection-log.md`: acquisition and recovery history.
- `data/`: Git-ignored raw and derived datasets; shared captures use
  `data/raw/<subreddit>_<kind>.zst`.

## Build, Test, and Development Commands

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Dependencies are `zstandard` and `pymongo`. MongoDB is needed for loading;
`aria2c` is needed for torrent payload downloads.

- `python scripts/collect.py list`: list collections and target counts locally.
- `python scripts/collect.py status linux`: inspect local target coverage.
- `python scripts/audit_collection.py movies`: check metadata and selection gates.
- `python -m unittest discover -s tests -v`: run the unit suite.
- `python -m compileall -q scripts`: check script syntax.

Use `python scripts/<name>.py --help` for individual CLI options.

## Coding Style & Naming Conventions

Follow existing Python style: four-space indentation, `snake_case` functions and
modules, `PascalCase` classes, and `UPPER_SNAKE_CASE` constants. Use type hints,
`pathlib.Path`, and shared helpers where appropriate. Preserve sibling imports
and direct script execution. No formatter or linter is configured.

Keep canonical subreddit spelling, one name per line without `r/`; use `#`
comments for grouping. Use relative Markdown links in documentation.

## Testing Guidelines

Use standard-library `unittest`, files named `tests/test_<module>.py`, and methods
named `test_<behavior>`. Mock HTTP and MongoDB calls and use temporary directories
for filesystem tests. Cover changed behavior and failure or resume paths without
live downloads. No coverage threshold is configured.

## Commit & Pull Request Guidelines

History mostly uses imperative subjects such as `Add`, `Update`, and `Refactor`,
with occasional `feat:` prefixes. Keep commits focused. PRs should describe the
behavior change, affected scripts or collections, validation commands and results,
and relevant issues. Update workflow documentation when behavior changes.

## Collection & Data Safety

Follow `collections/WORKFLOW.md`: candidates are not acquisition targets.
Fetching requires reviewed targets, verified and selected catalogue entries,
and an active manifest. Loading requires explicit `--mongo-uri` and `--db`.
Keep raw files with their `.cursor` sidecars; use separate scratch directories
for bounded time ranges. Keep datasets and credentials out of commits.
