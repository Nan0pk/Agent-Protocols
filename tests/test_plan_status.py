"""plan_status: progress is derived by running checks, never read from a status line.

Adapted from Archiv's tests/test_plan_status.py: synthetic queues with known outcomes,
so the guardrail proves it enforces something rather than that one tree happens to pass.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from plan_status import PlanError, evaluate, load_queue, next_step

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "plan_status.py"
EXAMPLE_QUEUE = ROOT / "templates" / "plan" / "queue.json"


def _write_queue(path: Path, steps: list[dict[str, Any]]) -> Path:
    payload = {
        "schema_version": "1",
        "plan_id": "TEST-PLAN",
        "acceptance_kinds": {"artifact": "paths", "command": "shell commands"},
        "phases": [{"id": "A", "title": "Test phase"}],
        "steps": steps,
    }
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _step(step_id: str, target: str, kind: str = "artifact", depends: list[str] | None = None):
    return {
        "id": step_id,
        "phase": "A",
        "title": f"Step {step_id}",
        "doc": f"docs/plan/steps/{step_id}.md",
        "detail": "full",
        "depends_on": depends or [],
        "acceptance": {"kind": kind, "targets": [target]},
    }


def test_reports_first_incomplete_step(tmp_path: Path) -> None:
    (tmp_path / "done.json").write_text("{}", encoding="utf-8")
    queue = _write_queue(
        tmp_path / "q.json",
        [_step("S01", "done.json"), _step("S02", "absent.json"), _step("S03", "x.json")],
    )
    _, steps = load_queue(queue)
    results = evaluate(steps, root=tmp_path)
    assert [r.outcome for r in results] == ["complete", "incomplete", "incomplete"]
    upcoming = next_step(results)
    assert upcoming is not None and upcoming.step.id == "S02"


def test_regression_moves_the_pointer_backwards(tmp_path: Path) -> None:
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    first.write_text("{}", encoding="utf-8")
    _, steps = load_queue(_write_queue(tmp_path / "q.json", [_step("S01", "a.json"), _step("S02", "b.json")]))
    assert next_step(evaluate(steps, root=tmp_path)).step.id == "S02"  # type: ignore[union-attr]
    second.write_text("{}", encoding="utf-8")
    assert next_step(evaluate(steps, root=tmp_path)) is None
    first.unlink()
    assert next_step(evaluate(steps, root=tmp_path)).step.id == "S01"  # type: ignore[union-attr]


def test_invalid_json_artifact_does_not_count(tmp_path: Path) -> None:
    (tmp_path / "bad.json").write_text("{not json", encoding="utf-8")
    _, steps = load_queue(_write_queue(tmp_path / "q.json", [_step("S01", "bad.json")]))
    assert evaluate(steps, root=tmp_path)[0].outcome == "incomplete"


def test_command_acceptance_uses_exit_status(tmp_path: Path) -> None:
    queue = _write_queue(
        tmp_path / "q.json",
        [_step("S01", "true", kind="command"), _step("S02", "false", kind="command")],
    )
    _, steps = load_queue(queue)
    assert [r.outcome for r in evaluate(steps, root=tmp_path)] == ["complete", "incomplete"]


def test_malformed_queues_are_rejected(tmp_path: Path) -> None:
    with pytest.raises(PlanError, match="duplicate step id"):
        load_queue(_write_queue(tmp_path / "d.json", [_step("S01", "a"), _step("S01", "b")]))
    with pytest.raises(PlanError, match="unknown step"):
        load_queue(_write_queue(tmp_path / "u.json", [_step("S01", "a", depends=["S99"])]))
    with pytest.raises(PlanError, match="unknown acceptance kind"):
        load_queue(_write_queue(tmp_path / "k.json", [_step("S01", "a", kind="vibes")]))
    with pytest.raises(PlanError, match="not found"):
        load_queue(tmp_path / "absent.json")


def test_cli_emits_json_relative_to_root(tmp_path: Path) -> None:
    (tmp_path / "done.json").write_text("{}", encoding="utf-8")
    queue = _write_queue(tmp_path / "q.json", [_step("S01", "done.json"), _step("S02", "nope.json")])
    out = subprocess.run(
        [sys.executable, str(SCRIPT), "--json", "--queue", str(queue), "--root", str(tmp_path)],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(out.stdout)
    assert (payload["steps_total"], payload["steps_complete"]) == (2, 1)
    assert payload["next_step"]["id"] == "S02"
    assert payload["next_step"]["failing_targets"] == ["nope.json"]


def test_example_queue_template_is_valid() -> None:
    payload, steps = load_queue(EXAMPLE_QUEUE)
    assert payload["schema_version"] == "1"
    for step in steps:
        assert (ROOT / "templates" / step.doc.removeprefix("docs/")).is_file() or step.detail == "stub"
