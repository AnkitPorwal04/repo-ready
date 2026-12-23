import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from repo_ready.release_notes import classify, generate, group_subjects, render_notes


class TestGrouping(unittest.TestCase):
    def test_conventional_commits_are_grouped(self):
        groups = group_subjects(
            [
                "feat: add check command",
                "fix(cli): handle missing path",
                "docs: explain scoring",
                "chore: bump version",
                "random commit message",
                "refactor: tidy internals",
            ]
        )
        self.assertEqual(groups["feat"], ["add check command"])
        self.assertEqual(groups["fix"], ["**cli:** handle missing path"])
        self.assertEqual(groups["docs"], ["explain scoring"])
        self.assertEqual(groups["chore"], ["bump version"])
        self.assertEqual(groups["other"], ["random commit message", "tidy internals"])

    def test_breaking_change_is_flagged(self):
        key, text = classify("feat!: drop Python 3.9")
        self.assertEqual(key, "feat")
        self.assertIn("BREAKING", text)

    def test_render_notes_sections_and_empty(self):
        notes = render_notes(["feat: shiny", "fix: oops"])
        self.assertIn("## Features", notes)
        self.assertIn("- shiny", notes)
        self.assertIn("## Bug fixes", notes)
        self.assertIn("No changes", render_notes([]))


def git(root: Path, *args: str) -> None:
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    subprocess.run(["git", "-C", str(root), *args], check=True,
                   capture_output=True, text=True, env=env)


class TestGenerateFromGit(unittest.TestCase):
    def test_notes_since_tag(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            git(root, "init", "-q")
            (root / "a.txt").write_text("a\n", encoding="utf-8")
            git(root, "add", ".")
            git(root, "commit", "-q", "-m", "feat: first version")
            git(root, "tag", "v0.1.0")
            (root / "b.txt").write_text("b\n", encoding="utf-8")
            git(root, "add", ".")
            git(root, "commit", "-q", "-m", "fix: repair the thing")

            notes = generate(root, since="v0.1.0")
            self.assertIn("repair the thing", notes)
            self.assertNotIn("first version", notes)

            # Default (latest tag) behaves the same here.
            self.assertIn("repair the thing", generate(root))


if __name__ == "__main__":
    unittest.main()
