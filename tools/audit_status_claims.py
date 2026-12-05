#!/usr/bin/env python3
"""Audit documentation for a completion claim with no evidence behind it.

Origin: Archiv (scripts/audit_status_claims.py). There, pull requests #114-#121 marked
a plan "Status: Implemented ... verified with comprehensive acceptance tests" while the
measurements those milestones specified were never produced. This script makes that
class of mistake fail a check instead of sitting unnoticed in prose: any "Status:"
line in the documentation that claims a capability, milestone, or plan is finished
must have a concrete artefact — a test path, an auditor or measurement script, or a
measured report document — named nearby, in the same paragraph or blockquote.

Usage:
    python tools/audit_status_claims.py                     # docs/**/*.md + README.md
    python tools/audit_status_claims.py --root path/to/repo --docs docs --docs plans
    python tools/audit_status_claims.py --extra-artefact 'release/evidence/[^ ]+'
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

STATUS_LINE_PATTERN = re.compile(r"(?im)^\s*>?\s*\*{0,2}Status:\*{0,2}\s*(.+)$")
COMPLETION_WORD_PATTERN = re.compile(r"(?i)\b(implemented|done|complete(?:d)?|finished)\b")
DEFAULT_ARTEFACTS = (
    r"tests?/[\w./-]+\.(?:py|rs|ts|js|mjs|sh|go)(?:::[\w:.\[\]-]+)?",  # a test file or node id
    r"(?:scripts|tools)/[\w./-]+\.(?:py|sh)",  # an auditor or measurement script
    r"docs/[\w./-]*-report\.md",  # a measured report document
)


@dataclass(frozen=True, slots=True)
class Violation:
    doc: str
    line: int
    detail: str


def _markdown_files(root: Path, doc_dirs: tuple[str, ...] = ("docs",)) -> list[Path]:
    files: set[Path] = set()
    for name in doc_dirs:
        directory = root / name
        if directory.is_dir():
            files.update(directory.rglob("*.md"))
    readme = root / "README.md"
    if readme.is_file():
        files.add(readme)
    return sorted(files)


def artefact_pattern(extra: tuple[str, ...] = ()) -> re.Pattern[str]:
    return re.compile("|".join((*DEFAULT_ARTEFACTS, *extra)))


def _paragraph(lines: list[str], index: int) -> str:
    """The contiguous non-blank block containing ``lines[index]``.

    Blockquote and prose paragraphs in this repository's docs are separated by a
    blank line, so this captures a "Status:" line together with the sentences that
    justify it, without pulling in unrelated content above or below.
    """

    start = index
    while start > 0 and lines[start - 1].strip():
        start -= 1
    end = index
    while end + 1 < len(lines) and lines[end + 1].strip():
        end += 1
    return "\n".join(lines[start : end + 1])


def audit(
    root: Path, doc_dirs: tuple[str, ...] = ("docs",), extra_artefacts: tuple[str, ...] = ()
) -> list[Violation]:
    violations: list[Violation] = []
    pattern = artefact_pattern(extra_artefacts)
    docs = _markdown_files(root, doc_dirs)
    if not docs:
        return [Violation("docs", 0, "no documentation files found")]

    for doc in docs:
        relative = doc.relative_to(root).as_posix()
        lines = doc.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            match = STATUS_LINE_PATTERN.match(line)
            if not match or not COMPLETION_WORD_PATTERN.search(match.group(1)):
                continue
            paragraph = _paragraph(lines, index)
            if not pattern.search(paragraph):
                violations.append(
                    Violation(
                        relative,
                        index + 1,
                        "claims completion with no test path, script, or measured-report "
                        "artefact named in the same paragraph",
                    )
                )
    return violations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--docs", action="append", default=None, help="Docs directory to scan (repeatable)."
    )
    parser.add_argument(
        "--extra-artefact",
        action="append",
        default=[],
        help="Extra regex that counts as an evidence artefact (repeatable).",
    )
    arguments = parser.parse_args()

    root = arguments.root.resolve()
    doc_dirs = tuple(arguments.docs) if arguments.docs else ("docs",)
    violations = audit(root, doc_dirs, tuple(arguments.extra_artefact))
    payload = {
        "schema_version": "1",
        "ok": not violations,
        "violations": [asdict(item) for item in violations],
    }
    rendered = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if arguments.output:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        arguments.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    if violations:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
