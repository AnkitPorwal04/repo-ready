"""Generate starter files for a repository, without overwriting anything."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

GITIGNORE_ENTRIES = [
    "__pycache__/",
    "*.py[cod]",
    ".venv/",
    "venv/",
    "dist/",
    "build/",
    "*.egg-info/",
    ".env",
    ".DS_Store",
]


@dataclass
class Action:
    """One file operation performed (or planned, in dry-run mode)."""

    kind: str  # "create" | "update" | "skip"
    path: str  # path relative to the repo root
    detail: str = ""


def _templates(project_name: str) -> dict[str, str]:
    return {
        "README.md": f"""# {project_name}

One or two sentences: what this project does and who it is for.

## Installation

```bash
# replace with your real install command
```

## Usage

```bash
# replace with a copy-pasteable example
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

See [LICENSE](LICENSE).
""",
        "CONTRIBUTING.md": f"""# Contributing to {project_name}

Thanks for your interest! Contributions of all sizes are welcome.

## Getting started

1. Fork this repository and clone your fork.
2. Create a branch for your change.
3. Make your change and add or update tests.
4. Run the test suite and make sure it passes.
5. Open a pull request describing what changed and why.

## Reporting bugs

Please use the bug report issue template and include steps to reproduce.

## Code of conduct

By participating you agree to follow our [Code of Conduct](CODE_OF_CONDUCT.md).
""",
        "CODE_OF_CONDUCT.md": """# Code of Conduct

Be kind, be constructive, and assume good faith.

- Harassment, discrimination, and personal attacks are not tolerated.
- Critique ideas and code, not people.
- Maintainers may edit, hide, or remove contributions that violate this
  code, and may ban repeat offenders.

Report problems to the maintainers through a private channel (for example,
the contact listed in SECURITY.md) rather than in a public issue.
""",
        "SECURITY.md": """# Security Policy

## Reporting a vulnerability

Please do **not** open a public issue for security problems.

Instead, contact the maintainers privately (replace this line with a real
email address or enable GitHub private vulnerability reporting under
Settings -> Security).

Include: what the issue is, how to reproduce it, and its impact.
We aim to acknowledge reports within a few days.
""",
        "CHANGELOG.md": """# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - YYYY-MM-DD

### Added

- Initial release.
""",
        ".github/ISSUE_TEMPLATE/bug_report.md": """---
name: Bug report
about: Something is broken
title: "[bug] "
labels: bug
---

## What happened

## Steps to reproduce

1.
2.
3.

## Expected behaviour

## Environment

- OS:
- Version:
""",
        ".github/ISSUE_TEMPLATE/feature_request.md": """---
name: Feature request
about: Suggest an improvement
title: "[feature] "
labels: enhancement
---

## Problem

What are you trying to do that is hard or impossible today?

## Proposed solution

## Alternatives considered
""",
        ".github/pull_request_template.md": """## What does this change?

## Why?

## Checklist

- [ ] Tests added or updated
- [ ] Documentation updated (if needed)
- [ ] Changelog updated (if user-visible)
""",
    }


def init_repo(path: str | Path, dry_run: bool = False) -> list[Action]:
    """Create missing starter files under *path*.

    Existing files are never overwritten. An existing ``.gitignore`` is
    only appended to, and only with entries it does not already contain.
    A LICENSE file is deliberately not generated: choosing a license and
    naming the copyright holder is a decision for the project owner.
    """
    root = Path(path).expanduser().resolve()
    project_name = root.name or "my-project"
    actions: list[Action] = []

    if not dry_run:
        root.mkdir(parents=True, exist_ok=True)

    for relative, content in _templates(project_name).items():
        target = root / relative
        if target.exists():
            actions.append(Action("skip", relative, "already exists"))
            continue
        actions.append(Action("create", relative))
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")

    gitignore = root / ".gitignore"
    if gitignore.is_file():
        existing = gitignore.read_text(encoding="utf-8", errors="replace")
        present = {line.strip() for line in existing.splitlines()}
        missing = [entry for entry in GITIGNORE_ENTRIES if entry not in present]
        if missing:
            actions.append(
                Action("update", ".gitignore", f"append {len(missing)} entries")
            )
            if not dry_run:
                separator = "" if existing.endswith("\n") or not existing else "\n"
                addition = "\n".join(missing) + "\n"
                gitignore.write_text(existing + separator + addition, encoding="utf-8")
        else:
            actions.append(Action("skip", ".gitignore", "already covers the defaults"))
    else:
        actions.append(Action("create", ".gitignore"))
        if not dry_run:
            gitignore.write_text("\n".join(GITIGNORE_ENTRIES) + "\n", encoding="utf-8")

    return actions


def render_actions(actions: list[Action], dry_run: bool = False) -> str:
    verb = {"create": "would create" if dry_run else "created",
            "update": "would update" if dry_run else "updated",
            "skip": "skipped"}
    lines = []
    for action in actions:
        suffix = f" ({action.detail})" if action.detail else ""
        lines.append(f"  {verb[action.kind]}: {action.path}{suffix}")
    changed = sum(1 for a in actions if a.kind != "skip")
    if dry_run:
        lines.append(f"Dry run: {changed} file(s) would change. Nothing was written.")
    else:
        lines.append(f"Done: {changed} file(s) changed.")
        lines.append("Note: no LICENSE was generated. Pick a license and add it yourself.")
    return "\n".join(lines)
