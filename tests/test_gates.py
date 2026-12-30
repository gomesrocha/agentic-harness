import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
from gates import commit_scope, handoff_complete, preflight


class GateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        self.git("init", "-b", "main")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "user.name", "Test")
        (self.repo / "src").mkdir()
        (self.repo / "src/a.txt").write_text("base")
        (self.repo / "policy.md").write_text("protected")
        self.git("add", ".")
        self.git("commit", "-m", "base")
        self.base = self.git("rev-parse", "HEAD").strip()

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.repo), *args], text=True, stderr=subprocess.STDOUT)

    def commit(self, path, value):
        (self.repo / path).write_text(value)
        self.git("add", path)
        self.git("commit", "-m", "candidate")

    def test_allowed(self):
        self.commit("src/a.txt", "candidate")
        self.assertEqual(commit_scope.check(self.repo, self.base, ["src"])[0], 0)

    def test_forbidden(self):
        self.commit("policy.md", "modified")
        self.assertEqual(commit_scope.check(self.repo, self.base, ["src"])[0], 1)

    def test_untracked(self):
        (self.repo / "surprise.txt").write_text("pending")
        self.assertEqual(commit_scope.check(self.repo, self.base, ["src"])[0], 1)

    def test_empty_diff(self):
        self.assertEqual(commit_scope.check(self.repo, self.base, ["src"])[0], 1)

    def test_rename_outside(self):
        self.git("mv", "src/a.txt", "moved.txt")
        self.git("commit", "-m", "rename")
        self.assertEqual(commit_scope.check(self.repo, self.base, ["src"])[0], 1)

    def test_wrong_branch(self):
        self.assertEqual(preflight.check(self.repo, "other", [sys.executable])[0], 1)

    def test_clean_preflight(self):
        self.assertEqual(preflight.check(self.repo, "main", [sys.executable])[0], 0)

    def test_invalid_allowlist(self):
        self.assertEqual(commit_scope.check(self.repo, self.base, [".."])[0], 2)

    def test_handoff_good(self):
        self.assertEqual(handoff_complete.check((ROOT/"harness/gates/fixtures/good.md").read_text())[0], 0)

    def test_handoff_bad(self):
        self.assertEqual(handoff_complete.check((ROOT/"harness/gates/fixtures/bad.md").read_text())[0], 1)
