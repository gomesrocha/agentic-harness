"""Check clean Git state, expected branch and configured executable."""
import shutil
import subprocess
from .commit_scope import git


def check(repo, branch, command):
    try:
        if git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
            return 1, "Working tree is not clean"
        actual = git(repo, "branch", "--show-current").decode().strip()
        if actual != branch:
            return 1, f"Expected {branch}; found {actual or 'detached HEAD'}"
        if not isinstance(command, list) or not command or not all(
            isinstance(arg, str) and arg for arg in command
        ):
            return 2, "Test command must be an argument list"
        if shutil.which(command[0]) is None and not (repo / command[0]).is_file():
            return 1, f"Executable unavailable: {command[0]}"
        return 0, "Preflight OK"
    except (OSError, subprocess.CalledProcessError) as exc:
        return 2, f"Preflight error: {exc}"
