"""Check three nonempty required sections; this is not evidence validation."""
import re
from pathlib import Path
import sys

HEADERS = ("What was done", "What was verified", "What's uncertain")


def check(text):
    sections = re.split(r"(?m)^##\s+([^\n]+)\s*$", text)
    found = sections[1::2]
    values = sections[2::2]
    if found != list(HEADERS) or any(not v.strip() for v in values):
        return 1, "Handoff incomplete: require three ordered, nonempty sections"
    return 0, "Handoff OK"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(2)
    try:
        code, msg = check(Path(sys.argv[1]).read_text(encoding="utf-8"))
    except OSError as exc:
        code, msg = 2, str(exc)
    print(msg)
    sys.exit(code)
