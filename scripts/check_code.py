"""Run every static analysis check in one go (no tests). Exit code 0 = all clean.

Usage (from the project folder, with the virtual environment active):

    python scripts/check_code.py          # check only
    python scripts/check_code.py --fix    # first let Ruff fix what it safely can, then check

Checks:
    1. ruff check          - conventions, bugs, security, complexity, type hints (pyproject.toml)
    2. ruff format --check - code formatting (PEP 8 layout, quotes, line length 110)
    3. manage.py check     - Django's own system checks (settings, models, URLs, admin)
    4. makemigrations      - no model change is missing a database migration
"""

import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PYTHON = sys.executable

CHECKS = [
    ("Code conventions (ruff check)", [PYTHON, "-m", "ruff", "check", "."]),
    ("Formatting (ruff format --check)", [PYTHON, "-m", "ruff", "format", "--check", "."]),
    ("Django system check", [PYTHON, "manage.py", "check"]),
    ("Missing migrations", [PYTHON, "manage.py", "makemigrations", "--check", "--dry-run"]),
]
FIXES = [
    [PYTHON, "-m", "ruff", "check", ".", "--fix"],
    [PYTHON, "-m", "ruff", "format", "."],
]


def run(command: list[str]) -> int:
    return subprocess.call(command, cwd=PROJECT_DIR)


def main(argv: list[str]) -> int:
    if "--fix" in argv:
        print("Applying safe automatic fixes...", flush=True)
        for command in FIXES:
            run(command)

    failed = []
    for title, command in CHECKS:
        print(f"\n=== {title}", flush=True)
        if run(command) != 0:
            failed.append(title)

    print()
    if failed:
        print("FAILED: " + ", ".join(failed))
        return 1
    print(f"All {len(CHECKS)} static checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
