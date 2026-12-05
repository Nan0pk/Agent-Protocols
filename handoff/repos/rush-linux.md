# Rush-linux

Adaptive Linux OS project: the `optid` Rust daemon, image builders (mkosi), LiveDev tooling,
release evidence. Apache-2.0. **Read `AGENTS.md` first** (constitution: truthfulness,
source-of-truth order, human-effort rule, blockers), then `docs/agent-protocol.md` (reviewed
merges). What to build next is chosen only by `docs/plans/current-work.md` and
`docs/plans/optid-package-status.toml`. Observed at `e001e83` on 2026-12-05.

**Not seen by the survey:** issues, pull requests and CI results (the survey session had no
API access to this repository). Read them first: `gh api 'repos/Nan0pk/rush-linux/pulls?state=open'`,
`.../issues?state=open`, `.../actions/runs?branch=main`.

## Set up and check

**Full history is required.** Validators read old commits (verification receipts, evidence
`source_commit`). In a shallow clone, `validate-optid-packages.py` and the `good-laptop`
evidence fixture fail for reasons that are not real (LESSONS F4). Bootstrap clones with
`--filter=blob:none`: full history, file contents on demand.

```bash
cd rush-linux && bash tools/checks.sh
```

That is change-aware (only what differs from `origin/main`) and is what CI runs. With no
changes it checks almost nothing. `--all` checks everything; `--section NAME` one area
(integrity docs optid evidence policy workflow shell powershell python rust). Rust: stable
cargo. PowerShell checks skip locally without `pwsh`.

Results on 2026-12-05 with `--all`, full history:

| Section | Result |
|---|---|
| integrity, docs, evidence, optid, policy, workflow | pass (docs: 0 errors, 37 warnings) |
| rust | pass: `cargo fmt --check`, 848 tests in 27 groups |
| python | **fail**: 134 ruff findings; 2 fixture tests (F7) |
| shell | **fail**: shellcheck warnings in 12 scripts |

In changed-files mode these debts only bite the first PR that touches those files.

## F7 — fixture tests break on a stray `__pycache__`

`tools/checks.sh --all --section python` first runs `python3 -m py_compile` on every tool,
including `tools/test-fixtures/hwtest/generate-fixtures.py`. That writes
`tools/test-fixtures/hwtest/__pycache__/`, and then `tools/test-validate-hwtest-evidence.py`
counts it as a twelfth fixture: `test_there_are_11_fixtures` and
`test_every_fixture_has_expected_json` fail. (`PYTHONDONTWRITEBYTECODE` does not stop
`py_compile`.) The validator itself already skips it ("SKIP __pycache__: no expected.json");
the tests' `_fixtures()` helper does not.

Fix: fixtures are directories that contain `expected.json` (or: ignore names starting with `_`
or `.`). Apply the same rule in the test helper and the validator, and add a test that creates
a `__pycache__` folder and still sees 11 fixtures.

## C5 — CI trust boundary (65 findings)

43 actions not pinned to a commit SHA, 17 checkouts keep credentials, 3 PR workflows without
cancellation, and `release-drafter.yml` asks for `contents: write` and references a secret on
`pull_request`. The last is low risk (GitHub gives fork PRs a read-only token) but still a
finding: run the drafter on `push` to `main` only, and do PR labelling, if wanted, in a
read-only job. Dependabot already covers `github-actions`, so pinned SHAs will be kept
current. Rush-linux has its own workflow-safety checks (`tools/check-workflow-safety.py`,
`checks.sh --section workflow`); keep them passing. Several workflows build and publish images
and releases: change triggers and permissions one workflow at a time, each in its own commit.

## D1 — full-mode Python and shell checks

After F7: fix the 134 ruff findings (99 auto-fixable: mostly unused imports and f-strings
without placeholders, plus 16 ambiguous names `l`) and the shellcheck warnings in 12 scripts
(SC2229, SC2115-style guards, unused variables, `set -o pipefail` in POSIX sh). Run
`ruff check --fix` and review the diff; do not use `--unsafe-fixes` blindly. CI installs the
newest `ruff`, so pin a version in `ci.yml` and `pyproject.toml` in the same PR.

## D2 — stale documentation (37 warnings)

`python3 tools/validate-doc-sync.py`: 37 documents in `docs/docmap.toml` were last verified
more than 90 days ago. For each: read it against the code, correct it, then update its date
(`tools/update-docmap-dates.py`). Updating a date without reading the document is the false
claim this check exists to stop.

## H2 — Dependabot cargo bumps

`dependabot/cargo/signal-hook-0.4.6` and `dependabot/cargo/toml-1.2.1spec-1.1.0` both pass the
full Rust test suite locally (24 test groups each, 0 failures, 2026-12-05). Check their PRs'
CI, then merge per HOUSEKEEPING.md rule 5.

## Housekeeping

4 branches safe to delete, 4 to decide (one, `work/20260912-runtime-pm-fail-closed-gate`,
relates to the active safety package D1). The tag `prune-and-f1-docs-backup` holds recovery
records: keep (HUMAN.md 4).

## After this

`docs/plans/current-work.md`: general lane T1 needs the owner's cold-hardware collection
(HUMAN.md B); safety lane D1 is next; D2, R1, R2, R3 can run in parallel. Builders move a
package only to `candidate`; `completed` needs a separate cold verifier (`agents/cold-verifier.md`).
