# Archiv

Local-first, evidence-backed document archive (Python 3.12+, Typer CLI, MCP server).
Apache-2.0. **Read `CLAUDE.md` first**: distinguished reviewer, merge requirements, plain
language, `docs/plan/` queue, `docs/agent-coordination.md` claims. Observed at `b028dfa`
on 2026-12-05: every workflow on `main` green.

## Set up and check

```bash
cd archiv && uv venv --python 3.12 .venv && uv pip install -e '.[dev]'
```

(`python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'` works too.) Required before
every PR, from `CLAUDE.md`:

```bash
ruff format --check . && ruff check . && pyright --pythonpath .venv/bin/python && pytest -q && archiv doctor --json
```

A change under `src/**` also triggers the office-validation, field-trial and offline-alpha
workflows. Archiv's own next step: `python scripts/plan_status.py`.

## F5 — support typer 0.29 (PR #294 is red)

Dependabot #294 widens `typer` to `<0.30`; its quality job fails 6 tests in
`tests/test_ui_console.py`. Reproduced locally with typer 0.29.3: same 6 failures; with
0.28.0 all 28 pass.

**Cause.** typer 0.29 bundles its own copy of click (`typer._click`) and no longer depends on
click. Its `TyperOption`/`TyperArgument` have **no `.type` attribute**. They expose
`type_descriptor` (with `.annotation`, e.g. `pathlib.Path`, `bool`, and `.parameter_info`
carrying the declared options such as file/dir constraints, ranges and choices), plus
`min`/`max`. `src/archiv/ui/console_schema.py` (`_parameter_kind`, and the range reader near
line 153) reads `parameter.type`, so every parameter falls through to `TEXT`.

**Fix.** Read the kind from `parameter.type` when present (typer ≤0.28, plain click) and from
`type_descriptor` otherwise; keep both paths tested (a test parametrised over a click-style
and a typer-0.29-style parameter object, so CI on one version still covers the other). Widen
the pin in `pyproject.toml`, then let Dependabot rebase #294 or close it as superseded.
Owner decision recorded as "support it" (HUMAN.md 2).

## H1 — seven green Dependabot PRs

#296 onnxruntime, #298 dependency-review-action, #305/#306 codeql-action, #307 reportlab,
#308 pypdf, #309 action-gh-release: all green and mergeable on 2026-12-05. Rebase the older
ones (#296, #298) first and wait for green on the new head. Follow HOUSEKEEPING.md rule 5 and
Archiv's reviewer rule. `pip-audit` on the installed environment found no known
vulnerabilities.

## H7 — the stale S19 claim (#210)

Lease expired 2026-10-22. S19 (audio) is correctly blocked: decision 12 requires the owner's
real-model trial (S18B) first, and `plan_status.py` names S18B as next ("run by the owner",
HUMAN.md A). The claim's worker reported local commits 47f193f and 9cfbad7 that were never
pushed. Comment on #210 with the current state, using the `Agent handoff v1` block from
`docs/agent-coordination.md`: lease expired, blocked on S18B, those commits presumed lost,
S19 to restart from `main` once S18B passes. Keep it open.

## Housekeeping

1 merged branch to delete; 5 branches to decide, including `codex/pr-304-help-test` with 5
fixes that look unmerged (HOUSEKEEPING.md A, B).

## After this

Archiv's own queue: S18B (owner), then S19–S27. Do not start S19 before S18B passes.
