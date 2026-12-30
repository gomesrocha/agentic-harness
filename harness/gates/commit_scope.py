"""Validate candidate diff against a trusted base and allowed paths."""
from pathlib import Path
import os
import subprocess
import sys


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], stderr=subprocess.PIPE
    )


def check(repo, base, allowed):
    if not allowed or any(
        not p or p.startswith("/") or ".." in Path(p).parts
        or p in (".", "./") or "\\" in p for p in allowed
    ):
        return 2, "Invalid allowlist"
    try:
        if git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
            return 1, "Working tree is not clean"
        git(repo, "merge-base", "--is-ancestor", base, "HEAD")
        raw = git(repo, "diff", "--name-only", "-z", "--no-renames", base, "HEAD", "--")
        paths = [os.fsdecode(p) for p in raw.split(b"\0") if p]
    except (subprocess.CalledProcessError, OSError) as exc:
        return 2, f"Git error: {exc}"
    outside = [p for p in paths if not any(
        p == a.rstrip("/") or p.startswith(a.rstrip("/") + "/")
        for a in allowed
    )]
    if not paths or outside:
        return 1, f"Invalid scope: {outside or 'empty diff'}"
    return 0, f"Scope OK: {paths}"


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: commit_scope.py BASE ALLOWED [...]")
        sys.exit(2)
    code, message = check(Path.cwd(), sys.argv[1], sys.argv[2:])
    print(message)
    sys.exit(code)
