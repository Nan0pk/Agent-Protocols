"""The complexity gate keeps high-risk prompts at `complex` and stays within its error budget."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
from classify import classify

GATE = Path(__file__).resolve().parents[1] / "tools" / "complexity_gate"


@pytest.mark.parametrize(
    ("prompt", "family"),
    [
        ("fix security bug", "security"),
        ("drop the users table", "data_loss"),
        ("rename it across the codebase", "broad_scope"),
    ],
)
def test_short_high_risk_prompts_are_never_trivial(prompt: str, family: str) -> None:
    result = classify(prompt)
    assert result["class"] == "complex" and family in result["overrides"]


def test_trivial_prompt_stays_on_main_model() -> None:
    assert classify("fix the typo in the README")["route"] == "main"


def test_definitional_question_is_not_broad_scope() -> None:
    assert "broad_scope" not in classify("what is a monorepo")["overrides"]


def test_calibration_budget_holds_on_the_test_split() -> None:
    completed = subprocess.run(
        [sys.executable, str(GATE / "calibrate_gate.py"), "--split", "test"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
