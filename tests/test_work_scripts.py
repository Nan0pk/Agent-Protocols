"""start-work.sh / finish-work.sh: refuse unsafe states, never touch the default branch."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="needs git")


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "tools").mkdir(parents=True)
    for name in ("start-work.sh", "finish-work.sh"):
        shutil.copy(TOOLS / name, repo / "tools" / name)
    run = lambda *a: subprocess.run(a, cwd=repo, check=True, capture_output=True)  # noqa: E731
    run("git", "init", "-q", "-b", "main")
    run("git", "config", "user.email", "t@example.invalid")
    run("git", "config", "user.name", "t")
    run("git", "add", "-A")
    run("git", "commit", "-qm", "init")
    return repo


def _sh(repo: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    import os

    return subprocess.run(
        ["bash", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        env={**os.environ, **(env or {})},
        check=False,
    )


def test_start_work_branches_off_main(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    result = _sh(repo, "tools/start-work.sh", "Add Feature X")
    assert result.returncode == 0, result.stdout + result.stderr
    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=repo, capture_output=True, text=True
    ).stdout.strip()
    assert branch.startswith("work/") and branch.endswith("-add-feature-x")


def test_start_work_refuses_a_dirty_tree(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    (repo / "wip.txt").write_text("x", encoding="utf-8")
    result = _sh(repo, "tools/start-work.sh", "task")
    assert result.returncode == 1 and "BLOCKED" in result.stdout


def test_finish_work_refuses_main(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    (repo / "change.txt").write_text("x", encoding="utf-8")
    result = _sh(repo, "tools/finish-work.sh", "--dry-run", env={"CHECKS_CMD": "true"})
    assert result.returncode == 1 and "BLOCKED" in result.stdout


def test_finish_work_requires_checks_and_reports_their_failure(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _sh(repo, "tools/start-work.sh", "task")
    (repo / "change.txt").write_text("x", encoding="utf-8")
    no_checks = _sh(repo, "tools/finish-work.sh", "--dry-run")
    assert no_checks.returncode == 1 and "no checks are configured" in no_checks.stdout
    failing = _sh(repo, "tools/finish-work.sh", "--dry-run", env={"CHECKS_CMD": "exit 3"})
    assert failing.returncode == 3
    passing = _sh(repo, "tools/finish-work.sh", "--dry-run", env={"CHECKS_CMD": "true"})
    assert passing.returncode == 0 and "Dry run" in passing.stdout


def test_finish_work_refuses_secret_files(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _sh(repo, "tools/start-work.sh", "task")
    (repo / ".env").write_text("TOKEN=x", encoding="utf-8")
    result = _sh(repo, "tools/finish-work.sh", "--dry-run", env={"CHECKS_CMD": "true"})
    assert result.returncode == 1 and ".env" in result.stdout
