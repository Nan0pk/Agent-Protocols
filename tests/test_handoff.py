"""Tests for the handoff pack: the queue is runnable, its paths exist, and its tools work."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from plan_status import load_queue

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = ROOT / "handoff"
BOOTSTRAP = HANDOFF / "bootstrap.sh"

_spec = importlib.util.spec_from_file_location("handoff_check", HANDOFF / "check.py")
assert _spec and _spec.loader
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)


# --- queue -----------------------------------------------------------------------------


def _queue() -> dict:
    return json.loads((HANDOFF / "queue.json").read_text(encoding="utf-8"))


def test_queue_loads_in_plan_status() -> None:
    _, steps = load_queue(HANDOFF / "queue.json")
    ids = [step.id for step in steps]
    assert ids[0] == "E1"
    assert len(ids) == len(set(ids)) == len(_queue()["steps"])


def test_every_step_names_an_existing_brief_and_known_dependencies() -> None:
    queue = _queue()
    ids = {step["id"] for step in queue["steps"]}
    for step in queue["steps"]:
        assert step["doc"].startswith("Agent-Protocols/"), step["id"]
        assert (ROOT / step["doc"].removeprefix("Agent-Protocols/")).is_file(), step["doc"]
        assert set(step["depends_on"]) <= ids, step["id"]
        assert step["acceptance"]["targets"], step["id"]


def test_every_kit_path_used_by_a_check_exists() -> None:
    for step in _queue()["steps"]:
        for target in step["acceptance"]["targets"]:
            for path in re.findall(r"Agent-Protocols/([\w./-]+)", target):
                assert (ROOT / path).exists(), f"{step['id']}: {path}"


def test_handoff_markdown_links_resolve() -> None:
    for page in HANDOFF.rglob("*.md"):
        for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", page.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://")):
                continue
            assert (page.parent / target).exists(), f"{page.relative_to(ROOT)}: {target}"


# --- check.py ----------------------------------------------------------------------------


def fake_api(responses: dict[str, tuple[int, object]]):
    def api(path: str) -> tuple[int, object]:
        for prefix, response in responses.items():
            if path.startswith(prefix):
                return response
        raise AssertionError(f"unexpected request {path}")

    return api


def test_prs_closed_and_merged() -> None:
    api = fake_api(
        {
            "repos/o/r/pulls/1": (200, {"state": "closed", "merged_at": "2026-12-01", "title": "a"}),
            "repos/o/r/pulls/2": (200, {"state": "closed", "merged_at": None, "title": "b"}),
            "repos/o/r/pulls/3": (200, {"state": "open", "merged_at": None, "title": "c"}),
        }
    )
    assert check.prs_closed(api, "o/r", [1, 2]) == []
    assert len(check.prs_closed(api, "o/r", [1, 3])) == 1
    assert check.pr_merged(api, "o/r", [1]) == []
    assert len(check.pr_merged(api, "o/r", [2])) == 1


def test_issue_closed() -> None:
    api = fake_api({"repos/o/r/issues/7": (200, {"state": "open", "title": "x"})})
    assert check.issue_closed(api, "o/r", [7]) == ["o/r#7 is still open: x"]


def test_main_green_uses_latest_non_pr_run_per_workflow() -> None:
    def run(name: str, event: str, conclusion: str, day: int) -> dict[str, str]:
        return {
            "name": name,
            "event": event,
            "conclusion": conclusion,
            "created_at": f"2026-12-0{day}T00:00:00Z",
        }

    runs = {
        "workflow_runs": [
            run("ci", "push", "failure", 1),
            run("ci", "push", "success", 2),
            run("ci", "pull_request", "failure", 3),
            run("daily", "schedule", "failure", 2),
        ]
    }
    api = fake_api({"repos/o/r/actions/runs": (200, runs), "repos/o/r": (200, {"default_branch": "main"})})
    assert check.main_green(api, "o/r", ["ci"]) == []
    assert len(check.main_green(api, "o/r", [])) == 1  # daily is red
    assert len(check.main_green(api, "o/r", ["missing"])) == 1


def test_branches_gone_and_open_pr_exception() -> None:
    api = fake_api(
        {
            "repos/o/r/branches/gone": (404, None),
            "repos/o/r/branches/kept": (200, {}),
            "repos/o/r/branches/in-review": (200, {}),
            "repos/o/r/pulls?state=open&head=o%3Ain-review": (200, [{"number": 9}]),
            "repos/o/r/pulls?state=open&head=o%3Akept": (200, []),
        }
    )
    assert check.branches_gone(api, "o/r", ["gone"], or_open_pr=False) == []
    assert len(check.branches_gone(api, "o/r", ["gone", "kept"], or_open_pr=False)) == 1
    assert check.branches_gone(api, "o/r", ["in-review"], or_open_pr=True) == []
    assert len(check.branches_gone(api, "o/r", ["kept"], or_open_pr=True)) == 1


def test_setting_reads_dotted_keys() -> None:
    api = fake_api({"repos/o/r": (200, {"license": {"spdx_id": "MIT"}, "description": ""})})
    assert check.setting(api, "o/r", "license.spdx_id", "MIT") == []
    assert len(check.setting(api, "o/r", "license.spdx_id", "Apache-2.0")) == 1
    assert len(check.setting(api, "o/r", "description", None)) == 1


def test_run_reports_unknown_when_github_cannot_be_asked(capsys: pytest.CaptureFixture[str]) -> None:
    def broken(path: str) -> tuple[int, object]:
        raise check.GitHubUnavailable("offline")

    assert check.run(["prs-closed", "o/r", "1"], api=broken) == 2
    assert "UNKNOWN" in capsys.readouterr().err
    ok = fake_api({"repos/o/r/pulls/1": (200, {"state": "closed", "merged_at": None, "title": "a"})})
    assert check.run(["prs-closed", "o/r", "1"], api=ok) == 0


# --- bootstrap.sh -------------------------------------------------------------------------


def _git(*args: str, cwd: Path) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def _origin(base: Path, name: str) -> None:
    work = base / f"{name}-src"
    work.mkdir(parents=True)
    _git("init", "-q", "-b", "main", cwd=work)
    for n in range(2):
        (work / f"f{n}.txt").write_text(str(n))
        _git("add", ".", cwd=work)
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
        _git(*identity, "commit", "-q", "-m", f"c{n}", cwd=work)
    _git("clone", "-q", "--bare", str(work), str(base / f"{name}.git"), cwd=base)


def _bootstrap(workspace: Path, origins: Path, repos: str, *args: str) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, WORKSPACE=str(workspace), HANDOFF_GIT_BASE=str(origins), HANDOFF_REPOS=repos)
    command = ["bash", str(BOOTSTRAP), "--no-tools", *args]
    return subprocess.run(command, env=env, capture_output=True, text=True)


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_bootstrap_clones_verifies_and_is_idempotent(tmp_path: Path) -> None:
    origins, workspace = tmp_path / "origins", tmp_path / "ws"
    origins.mkdir()
    for name in ("alpha", "rush-linux"):
        _origin(origins, name)

    assert _bootstrap(workspace, origins, "alpha rush-linux", "--verify").returncode == 1
    first = _bootstrap(workspace, origins, "alpha rush-linux")
    assert first.returncode == 0, first.stdout + first.stderr
    assert (workspace / "alpha" / "f1.txt").is_file()
    again = _bootstrap(workspace, origins, "alpha rush-linux")
    assert again.returncode == 0 and "READY" in again.stdout
    assert _bootstrap(workspace, origins, "alpha rush-linux", "--verify").returncode == 0


@pytest.mark.skipif(shutil.which("git") is None, reason="git not installed")
def test_bootstrap_rejects_shallow_rush_linux_and_links_mixed_case(tmp_path: Path) -> None:
    origins, workspace = tmp_path / "origins", tmp_path / "ws"
    origins.mkdir()
    workspace.mkdir()
    for name in ("Alpha", "rush-linux"):
        _origin(origins, name)
    _git("clone", "-q", f"file://{origins / 'Alpha.git'}", "Alpha", cwd=workspace)
    _git("clone", "-q", "--depth", "1", f"file://{origins / 'rush-linux.git'}", "rush-linux", cwd=workspace)

    result = _bootstrap(workspace, origins, "alpha rush-linux")
    assert result.returncode == 1
    assert "shallow" in result.stdout
    assert (workspace / "alpha").is_symlink()
    assert (workspace / "alpha" / "f0.txt").is_file()


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_bootstrap_node_version_check_runs() -> None:
    script = BOOTSTRAP.read_text(encoding="utf-8")
    expression = re.search(r"node -e '([^']+)'", script)
    assert expression, "node version check not found in bootstrap.sh"
    result = subprocess.run(["node", "-e", expression.group(1)], capture_output=True, text=True)
    major = int(
        subprocess.run(["node", "-p", "process.versions.node"], capture_output=True, text=True).stdout.split(
            "."
        )[0]
    )
    assert result.stderr == ""
    assert result.returncode == (1 if major < 22 else 0)
