# Contributing to repo-ready

Thanks for your interest! Contributions of all sizes are welcome — bug
reports, documentation fixes, new checks, and code.

## Getting started

```bash
git clone https://github.com/JackRockwellHQ/repo-ready.git
cd repo-ready
```

There are no dependencies to install: repo-ready uses only the Python
standard library (3.10+), and so do its tests.

## Running the tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Please make sure the full suite passes before opening a pull request.
CI runs the same command on Python 3.10–3.13, plus a dogfood step that
requires this repository itself to score 100/100.

## Making a change

1. Fork the repository and create a branch.
2. Make your change. If you add or change behaviour, add or update tests.
3. If the change is user-visible, add a line under `[Unreleased]` in
   [CHANGELOG.md](CHANGELOG.md).
4. Open a pull request describing what changed and why.

Commit messages following
[Conventional Commits](https://www.conventionalcommits.org/)
(`feat:`, `fix:`, `docs:`, `chore:`) are appreciated — `repo-ready
release-notes` groups them automatically.

## Reporting bugs

Please use the bug report issue template and include your OS, Python
version, the command you ran, and what you expected to happen.

## Code of conduct

By participating you agree to follow our
[Code of Conduct](CODE_OF_CONDUCT.md).
