"""audit_status_claims, audit_ci_trust and check_no_self_merge must reject known-bad input."""

from __future__ import annotations

from pathlib import Path

import audit_ci_trust
import audit_status_claims
import check_no_self_merge

ROOT = Path(__file__).resolve().parents[1]

GOOD_WORKFLOW = """name: ok
on:
  pull_request:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@0123456789abcdef0123456789abcdef01234567
        with:
          persist-credentials: false
      - run: echo ok
"""

MALICIOUS_WORKFLOW = """name: bad
on:
  pull_request_target:
  pull_request:
jobs:
  test:
    runs-on: [self-hosted]
    permissions:
      contents: write
    steps:
      - uses: actions/checkout@v4
      - run: echo ${{ secrets.TOKEN }}
"""


def _workflow(root: Path, name: str, text: str) -> None:
    directory = root / ".github" / "workflows"
    directory.mkdir(parents=True, exist_ok=True)
    (directory / name).write_text(text, encoding="utf-8")


def test_ci_trust_accepts_a_hardened_workflow(tmp_path: Path) -> None:
    _workflow(tmp_path, "ok.yml", GOOD_WORKFLOW)
    assert audit_ci_trust.audit(tmp_path) == []


def test_ci_trust_rejects_every_unsafe_pattern(tmp_path: Path) -> None:
    _workflow(tmp_path, "bad.yml", MALICIOUS_WORKFLOW)
    codes = {v.code for v in audit_ci_trust.audit(tmp_path)}
    assert codes >= {
        "pull_request_target",
        "pr_secret_reference",
        "pr_write_permission",
        "missing_pr_cancellation",
        "untrusted_self_hosted",
        "unpinned_action",
        "checkout_credentials",
    }


def test_ci_trust_requires_a_permissions_block(tmp_path: Path) -> None:
    _workflow(tmp_path, "noperm.yml", GOOD_WORKFLOW.replace("permissions:\n  contents: read\n", ""))
    assert {v.code for v in audit_ci_trust.audit(tmp_path)} == {"missing_permissions"}


def test_ci_trust_passes_on_this_repository() -> None:
    assert audit_ci_trust.audit(ROOT) == []


def test_status_claim_without_artefact_fails(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "plan.md").write_text(
        "# Plan\n\n**Status:** Implemented and verified.\n", encoding="utf-8"
    )
    violations = audit_status_claims.audit(tmp_path)
    assert len(violations) == 1 and violations[0].line == 3


def test_status_claim_with_artefact_passes(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "plan.md").write_text(
        "# Plan\n\n**Status:** Done.\nProof: tests/test_plan.py::test_end_to_end\n",
        encoding="utf-8",
    )
    assert audit_status_claims.audit(tmp_path) == []


def test_status_claim_extra_artefact_pattern(tmp_path: Path) -> None:
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "m.md").write_text(
        "Status: complete — see release/evidence/v1/transcript.log\n", encoding="utf-8"
    )
    assert audit_status_claims.audit(tmp_path)
    assert audit_status_claims.audit(tmp_path, extra_artefacts=(r"release/evidence/\S+",)) == []


def test_status_claims_pass_on_this_repository() -> None:
    assert audit_status_claims.audit(ROOT, ("docs", "protocols")) == []


def test_self_merge_commands_are_found(tmp_path: Path) -> None:
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "ship.sh").write_text("gh pr merge --squash 12\n", encoding="utf-8")
    (tmp_path / "tools" / "api.sh").write_text(
        "curl -X PUT $API/repos/o/r/pulls/${PR}/merge\n", encoding="utf-8"
    )
    (tmp_path / "tools" / "deny.py").write_text('BLOCKED = [\n    "gh pr merge",\n]\n', encoding="utf-8")
    failures = check_no_self_merge.scan(tmp_path, ("tools",), frozenset())
    assert [f.split(":")[0] for f in failures] == ["tools/api.sh", "tools/ship.sh"]


def test_no_self_merge_on_this_repository() -> None:
    assert check_no_self_merge.scan(ROOT, check_no_self_merge.DEFAULT_PATHS, frozenset()) == []
