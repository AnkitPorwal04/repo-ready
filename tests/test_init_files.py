import tempfile
import unittest
from pathlib import Path

from repo_ready.checks import evaluate
from repo_ready.init_files import init_repo


class TestInitRepo(unittest.TestCase):
    def test_creates_starter_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            actions = init_repo(root)
            created = {a.path for a in actions if a.kind == "create"}
            self.assertIn("CONTRIBUTING.md", created)
            self.assertIn("SECURITY.md", created)
            self.assertIn(".github/ISSUE_TEMPLATE/bug_report.md", created)
            self.assertIn(".github/pull_request_template.md", created)
            self.assertIn(".gitignore", created)
            for relative in created:
                self.assertTrue((root / relative).is_file(), relative)
            # No LICENSE is generated on purpose.
            self.assertFalse((root / "LICENSE").exists())

    def test_never_overwrites_existing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "CONTRIBUTING.md").write_text("mine, do not touch\n", encoding="utf-8")
            actions = init_repo(root)
            self.assertEqual(
                (root / "CONTRIBUTING.md").read_text(encoding="utf-8"),
                "mine, do not touch\n",
            )
            skipped = {a.path for a in actions if a.kind == "skip"}
            self.assertIn("CONTRIBUTING.md", skipped)

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            actions = init_repo(root, dry_run=True)
            self.assertTrue(any(a.kind == "create" for a in actions))
            self.assertFalse(root.exists())

    def test_gitignore_is_appended_not_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".gitignore").write_text("my-custom-entry\n", encoding="utf-8")
            init_repo(root)
            content = (root / ".gitignore").read_text(encoding="utf-8")
            self.assertIn("my-custom-entry", content)
            self.assertIn("__pycache__/", content)
            # A second run adds nothing new.
            actions = init_repo(root)
            gitignore_action = next(a for a in actions if a.path == ".gitignore")
            self.assertEqual(gitignore_action.kind, "skip")

    def test_init_improves_check_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            before = evaluate(root).score
            init_repo(root)
            after = evaluate(root).score
            self.assertGreater(after, before)
            # Everything except LICENSE, CI, and tests is now covered.
            self.assertEqual(after, 70)


if __name__ == "__main__":
    unittest.main()
