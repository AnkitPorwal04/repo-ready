import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from repo_ready.cli import main


def run_cli(*args: str) -> tuple[int, str]:
    buffer = io.StringIO()
    with redirect_stdout(buffer), redirect_stderr(io.StringIO()):
        code = main(list(args))
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def test_check_json_and_min_score_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_cli("check", tmp, "--json")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output)["score"], 0)

            code, _ = run_cli("check", tmp, "--min-score", "50")
            self.assertEqual(code, 1)

    def test_init_dry_run_via_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "demo"
            code, output = run_cli("init", str(target), "--dry-run")
            self.assertEqual(code, 0)
            self.assertIn("would create", output)
            self.assertFalse(target.exists())

    def test_release_notes_without_git_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, _ = run_cli("release-notes", tmp)
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
