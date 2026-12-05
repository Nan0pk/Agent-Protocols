#!/usr/bin/env python3
"""Keep unattended automation from merging its own pull requests.

Origin: Rush Linux (tools/check-workflow-safety.py). A collector, builder or
scheduled job that can merge its own submission skips independent review, so
this scan fails when repository automation contains a merge command.

It is a lexical scan. It does not authenticate reviewers or certify a merge;
a coordinating agent that merges through GitHub's protected interface after a
real independent review is outside its scope (see protocols/03-review-and-merge.md).

Usage:
    python tools/check_no_self_merge.py                       # .github/workflows, tools, scripts
    python tools/check_no_self_merge.py --root repo --path ci --path bin
    python tools/check_no_self_merge.py --skip tools/merge_helper_docs.py

Lines that are only a quoted string (for example a deny-list inside a safety
tool) are ignored in Python files, and files whose name starts with ``test``
are skipped, so tests can hold the forbidden text as data.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_PATHS = (".github/workflows", "tools", "scripts")
SELF_NAME = Path(__file__).name
PATTERNS = {
    "GitHub CLI merge": re.compile(r"\bgh\s+pr\s+merge\b"),
    "GitHub merge API": re.compile(r"/pulls/(?:\$\{?[^/}]+\}?|\{[^}]+\}|\d+)/merge\b"),
    "auto-merge": re.compile(r"\b(?:enable[_ -]?auto[_ -]?merge|auto[_-]merge\b)", re.I),
}
QUOTED_DATA_LINE = re.compile(r"^\s*['\"].*['\"],?\s*(?:#.*)?$")


def scan(root: Path, paths: tuple[str, ...], skip: frozenset[str]) -> list[str]:
    failures: list[str] = []
    for name in paths:
        base = root / name
        if not base.exists():
            continue
        candidates = [base] if base.is_file() else sorted(base.rglob("*"))
        for path in candidates:
            if not path.is_file():
                continue
            relative = path.relative_to(root).as_posix()
            if path.name == SELF_NAME or path.name.startswith("test") or relative in skip:
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (UnicodeDecodeError, OSError):
                continue
            for number, line in enumerate(lines, 1):
                if path.suffix == ".py" and QUOTED_DATA_LINE.match(line):
                    continue
                for label, pattern in PATTERNS.items():
                    if pattern.search(line):
                        failures.append(f"{relative}:{number}: {label}")
    return failures


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--path", action="append", default=None, help="Path to scan (repeatable).")
    parser.add_argument("--skip", action="append", default=[], help="Repo-relative file to skip.")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    paths = tuple(args.path) if args.path else DEFAULT_PATHS
    failures = scan(root, paths, frozenset(args.skip))
    if failures:
        print("BLOCKED: repository automation can merge without independent review.")
        print("Risk: unreviewed work enters the default branch and changes what the project claims.")
        print("Root: builders and unattended jobs may not approve or merge their own work.")
        print("Ways forward: open a pull request; a coordinator merges it after a recorded review.")
        for failure in failures:
            print(f"  - {failure}")
        return 1
    print(f"OK: no merge command in {', '.join(paths)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
