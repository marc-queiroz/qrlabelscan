# Contributing to qrlabelscan

## Development setup
1. Create and activate a Python 3.12 virtualenv.
2. Install project and tooling:
   ```bash
   make install
   ```

## Local checks
Run before opening a PR:
```bash
make format
make lint
make typecheck
make test
```

## Commit guidelines
- Keep PRs focused and small.
- Add or update tests for behavior changes.
- Update README or docs when CLI behavior changes.

## Code style
- Type hints are required in `src/`.
- Prefer clear, maintainable code over clever optimizations.
- Use structured logging where useful for debugging.

## Pre-commit
Pre-commit is installed by `make install`. To run manually:
```bash
pre-commit run --all-files
```
