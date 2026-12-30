"""Educational, attended runner. Execute only trusted code in an isolated worktree."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

from gates import commit_scope, handoff_complete, preflight


def now():
    return datetime.now(timezone.utc).isoformat()


def write(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def head(repo):
    return commit_scope.git(repo, "rev-parse", "HEAD").decode().strip()


def tests(repo, profile, log):
    command = profile["test"]
    try:
        result = subprocess.run(
            command, cwd=repo, capture_output=True, text=True,
            timeout=profile["timeout_seconds"], check=False,
        )
        log.write_text(result.stdout + "\n" + result.stderr, encoding="utf-8")
        return result.returncode == 0
    except (subprocess.TimeoutExpired, OSError) as exc:
        log.write_text(f"Test execution failed: {exc}\n", encoding="utf-8")
        return False


def clean(repo):
    return not commit_scope.git(repo, "status", "--porcelain=v1", "-z",
                                "--untracked-files=all")


def execute(args):
    repo = args.repo.resolve()
    run = args.run.resolve()
    if run == repo or repo in run.parents:
        raise ValueError("Run directory must live outside the target repository")
    manifest = run / "manifest.json"

    if args.phase == "prepare":
        profile = read(args.profile)
        if not 0 < profile["timeout_seconds"] <= 3600:
            raise ValueError("Timeout must be between 1 and 3600 seconds")
        code, msg = preflight.check(repo, profile["branch"], profile["test"])
        if code:
            raise ValueError(msg)
        base = head(repo)
        run.mkdir(parents=True, exist_ok=False)
        (run / "ticket.md").write_bytes(args.ticket.read_bytes())
        write(manifest, {
            "repo": str(repo), "base_sha": base, "profile": profile,
            "ticket_sha256": digest(run / "ticket.md"), "created_at": now(),
        })
        baseline_ok = tests(repo, profile, run / "baseline.log")
        ready = baseline_ok and clean(repo) and head(repo) == base
        write(run / "state.json", {"status": "ready" if ready else "human"})
        return 0 if ready else 1

    data = read(manifest)
    if str(repo) != data["repo"] or digest(run / "ticket.md") != data["ticket_sha256"]:
        raise ValueError("Repository or ticket differs from the prepared run")
    state = read(run / "state.json")
    if args.phase == "check":
        if state["status"] not in ("ready", "revise"):
            raise ValueError("Run is not eligible for validation")
        candidate = head(repo)
        code, scope = commit_scope.check(repo, data["base_sha"], data["profile"]["allowed_paths"])
        hcode, handoff = handoff_complete.check(args.handoff.read_text(encoding="utf-8"))
        result = {"candidate_sha": candidate, "scope": scope, "handoff": handoff,
                  "scope_ok": code == 0, "handoff_ok": hcode == 0}
        result["tests_ok"] = False
        if code == 0 and hcode == 0:
            result["tests_ok"] = tests(repo, data["profile"], run / "candidate.log")
        result["snapshot_ok"] = clean(repo) and head(repo) == candidate
        passed = all(result[k] for k in ("scope_ok","handoff_ok","tests_ok","snapshot_ok"))
        result["handoff_sha256"] = digest(args.handoff)
        write(run / "gate-results.json", result)
        write(run / "state.json", {"status": "awaiting_evaluation" if passed else "revise"})
        return 0 if passed else 1

    if state["status"] != "awaiting_evaluation":
        raise ValueError("No approved mechanical checks for this run")
    gates = read(run / "gate-results.json")
    verdict = read(args.verdict)
    if verdict.get("candidate_sha") != gates["candidate_sha"] or head(repo) != gates["candidate_sha"] or not clean(repo):
        raise ValueError("Verdict does not match the clean, tested candidate")
    if verdict.get("gate_sha256") != digest(run / "gate-results.json"):
        raise ValueError("Verdict must reference the exact gate results")
    if verdict.get("decision") not in ("PASS", "REVISE", "HUMAN"):
        raise ValueError("Invalid decision")
    if not isinstance(verdict.get("evidence"), str) or not verdict["evidence"].strip():
        raise ValueError("Verdict needs evidence")
    write(run / "verdict.json", verdict)
    status = {"PASS":"done", "REVISE":"revise", "HUMAN":"human"}[verdict["decision"]]
    write(run / "state.json", {"status": status})
    return 0 if status == "done" else 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--run", type=Path, required=True)
    phases = p.add_subparsers(dest="phase", required=True)
    prep = phases.add_parser("prepare")
    prep.add_argument("--profile", type=Path, required=True)
    prep.add_argument("--ticket", type=Path, required=True)
    check = phases.add_parser("check")
    check.add_argument("--handoff", type=Path, required=True)
    close = phases.add_parser("close")
    close.add_argument("--verdict", type=Path, required=True)
    try:
        return execute(p.parse_args())
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
