"""Run the teaching example in a fresh temporary repository, without any LLM."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        repo = root / "repo"
        run = root / "evidence"
        shutil.copytree(ROOT / "examples/python", repo, ignore=shutil.ignore_patterns("__pycache__"))
        def git(*args):
            return subprocess.check_output(["git", "-C", str(repo), *args], text=True)
        def runner(*args):
            subprocess.run([sys.executable, str(ROOT/"harness/runner.py"), "--repo", str(repo),
                            "--run", str(run), *map(str,args)], check=True)
        git("init", "-b", "main")
        git("config", "user.name", "Harness Demo")
        git("config", "user.email", "demo@example.invalid")
        git("add", ".")
        git("commit", "-m", "baseline")
        runner("prepare", "--profile", ROOT/"harness/profiles/python.json",
               "--ticket", ROOT/"harness/plan.md")
        # Simulates a candidate submitted by an implementor.
        (repo/"src/normalize.py").write_text("def normalize(name: str) -> str:\n    return name.strip().lower()\n")
        (repo/"tests/test_new_behavior.py").write_text('import unittest\nfrom src.normalize import normalize\n\nclass NewTest(unittest.TestCase):\n    def test_normalize(self):\n        self.assertEqual(normalize("  ANA  "), "ana")\n')
        git("add", "src", "tests")
        git("commit", "-m", "DEMO-1: normalize names")
        handoff = root/"handoff.md"
        handoff.write_text("## What was done\n\nAdded normalization.\n\n## What was verified\n\nRegression and new behavior tests.\n\n## What's uncertain\n\nUnicode normalization not required.\n")
        runner("check", "--handoff", handoff)
        gates = run/"gate-results.json"
        # Fixture only: deliberately simulates a trusted independent evaluator.
        verdict = root/"verdict.json"
        verdict.write_text(json.dumps({"decision":"PASS", "candidate_sha":git("rev-parse","HEAD").strip(),
                                       "gate_sha256":hashlib.sha256(gates.read_bytes()).hexdigest(),
                                       "evidence":"DEMO FIXTURE: deterministic workflow demonstration, not a real independent model verdict."}))
        runner("close", "--verdict", verdict)
        print(gates.read_text())
        print("Demo final state:", (run/"state.json").read_text().strip())


if __name__ == "__main__":
    main()
