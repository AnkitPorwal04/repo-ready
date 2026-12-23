"""Generate Markdown release notes from git history.

Commits following Conventional Commits (``feat:``, ``fix(scope):``, ...)
are grouped by type; everything else lands in "Other changes".
"""

from __future__ import annotations

import re
import subprocess
from collections import OrderedDict
from pathlib import Path

# Conventional-commit type -> release-notes section, in display order.
SECTIONS: "OrderedDict[str, str]" = OrderedDict(
    [
        ("feat", "Features"),
        ("fix", "Bug fixes"),
        ("docs", "Documentation"),
        ("chore", "Chores"),
        ("other", "Other changes"),
    ]
)

_CONVENTIONAL = re.compile(
    r"^(?P<type>[a-zA-Z]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s*(?P<subject>.+)$"
)


class GitError(RuntimeError):
    """Raised when git cannot produce a log for the repository."""


def classify(subject: str) -> tuple[str, str]:
    """Return (section key, display text) for one commit subject."""
    match = _CONVENTIONAL.match(subject.strip())
    if not match:
        return "other", subject.strip()
    commit_type = match.group("type").lower()
    key = commit_type if commit_type in SECTIONS else "other"
    text = match.group("subject").strip()
    scope = match.group("scope")
    if scope:
        text = f"**{scope}:** {text}"
    if match.group("breaking"):
        text = f"**BREAKING:** {text}"
    return key, text


def group_subjects(subjects: list[str]) -> "OrderedDict[str, list[str]]":
    """Group commit subjects into ordered release-notes sections."""
    groups: OrderedDict[str, list[str]] = OrderedDict(
        (key, []) for key in SECTIONS
    )
    for subject in subjects:
        if not subject.strip():
            continue
        key, text = classify(subject)
        groups[key].append(text)
    return groups


def render_notes(subjects: list[str], title: str = "Release notes") -> str:
    """Render grouped commit subjects as Markdown."""
    groups = group_subjects(subjects)
    lines = [f"# {title}", ""]
    if not any(groups.values()):
        lines.append("_No changes in this range._")
        return "\n".join(lines) + "\n"
    for key, heading in SECTIONS.items():
        entries = groups[key]
        if not entries:
            continue
        lines.append(f"## {heading}")
        lines.append("")
        lines.extend(f"- {entry}" for entry in entries)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.strip() or "git command failed"
        raise GitError(message)
    return result.stdout


def latest_tag(root: Path) -> str | None:
    try:
        tag = _git(root, "describe", "--tags", "--abbrev=0").strip()
    except GitError:
        return None
    return tag or None


def commit_subjects(
    path: str | Path, since: str | None = None, until: str = "HEAD"
) -> list[str]:
    """Return commit subjects in ``since..until`` (newest first).

    With no ``since``, the most recent tag is used if one exists;
    otherwise the full history up to ``until`` is returned.
    """
    root = Path(path).expanduser().resolve()
    if since is None:
        since = latest_tag(root)
    revision = f"{since}..{until}" if since else until
    output = _git(root, "log", "--no-merges", "--pretty=format:%s", revision)
    return [line for line in output.splitlines() if line.strip()]


def generate(path: str | Path, since: str | None = None, until: str = "HEAD") -> str:
    """Generate Markdown release notes for the repository at *path*."""
    subjects = commit_subjects(path, since=since, until=until)
    title = f"Release notes since {since}" if since else "Release notes"
    return render_notes(subjects, title=title)
