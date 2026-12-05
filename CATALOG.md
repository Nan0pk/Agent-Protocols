# Catalog — what came from where

Survey of every original (non-fork) Nan0pk repository, read at the default-branch commit
listed, on 2026-12-05. Forks (android_device_xiaomi_alioth, rea, public-apis,
build-your-own-x, spiderfoot, laptop-auto-brightness) were excluded as asked.

Legend: **Extracted** = now in this repository (generalised where noted). **Pointer** =
reusable, left in place; path given so it can be lifted when a second project needs it
(the simplicity rule: name the real consumer first). **Project-specific** = not reusable.

---

## Archiv — `b028dfa` (Apache-2.0)
Local-first, evidence-backed document archive (Python). The most complete statement of the
evidence-first method.

| Item | Status |
|---|---|
| `scripts/plan_status.py` — derive progress by running acceptance checks | **Extracted** → `tools/plan_status.py` (queue path and root are arguments) |
| `docs/plan/` queue + steps + DECISIONS + TRAPS structure | **Extracted** → `templates/plan/`, `templates/docs/`, `protocols/08-work-queue.md` |
| `scripts/audit_status_claims.py` — "Status: done" needs an artefact | **Extracted** → `tools/audit_status_claims.py` (configurable docs dirs and artefact patterns) |
| `scripts/audit_ci_trust.py` + `docs/github-governance.md` | **Extracted** → `tools/audit_ci_trust.py`, `protocols/07-ci-trust.md` |
| `CLAUDE.md` distinguished reviewer, merge requirements, plain-language rule | **Extracted** → `agents/distinguished-reviewer.md`, `protocols/03-review-and-merge.md`, `protocols/01-constitution.md` |
| `docs/agent-coordination.md` + `agent_claim.yml` | **Extracted** → `protocols/04-coordination.md`, `templates/github/ISSUE_TEMPLATE/agent_claim.yml` |
| `docs/definition-of-done.md`, `docs/execution-contract.md`, decision "models propose, validators decide" | **Extracted** → `protocols/02-evidence.md` |
| `docs/public-repository-policy.md` | **Extracted** → `protocols/07-ci-trust.md` |
| `.github/pull_request_template.md` | **Extracted** (merged with Rush-linux's) → `templates/github/pull_request_template.md` |
| `scripts/generate_readme_blocks.py` + `tests/test_readme_matches_code.py` — README blocks generated from code, test fails on drift | **Pointer** — pattern is reusable; the generator reads Archiv's own command tree |
| `scripts/fixture_corpus/` — fixtures generated at test time, never committed | **Pointer** — generator is format-specific (Office/PDF) |
| `tests/privacy_scan_support.py`, `tests/test_privacy_and_artifacts.py` — no home paths or private data in tracked files | **Pointer** — worth lifting next; Archiv-specific allow-lists |
| `docs/institutional-memory-design.md` | Project-specific (design for Archiv's memory feature) |
| `integrations/cowork-os/SKILL.md` | Project-specific (Archiv MCP workflow skill) |

## Rush-linux — `e001e83` (Apache-2.0)
Adaptive Linux OS project (Rust daemon + images). The fullest agent "constitution" and the
evidence-audit machinery born from agents claiming unverified results.

| Item | Status |
|---|---|
| `AGENTS.md` (prime directive, source-of-truth order, human-effort rule, blockers, communication, names-not-codes, batches, simplicity check, completion contract) | **Extracted** → `protocols/01-constitution.md`, `templates/AGENTS.md` |
| ADR 0028 agent truthfulness and owner decisions | **Extracted** → `protocols/01-constitution.md` §2, §4 |
| `docs/agent-protocol.md` (delegated reviewed merges, project-to-change review order) | **Extracted** → `protocols/03-review-and-merge.md` |
| `docs/automation-human-interface.md` (human-only actions, prompt log) | **Extracted** → `protocols/06-human-interface.md` |
| `docs/project-workflow.md` (smallest honest path, check ledger) | **Extracted** → `protocols/05-research-and-decisions.md` |
| `tools/start-work.sh`, `tools/finish-work.sh` | **Extracted** → `tools/` (checks via `CHECKS_CMD`, secret-file guard added, no hard-coded repo URL) |
| `tools/check-workflow-safety.py` | **Extracted** → `tools/check_no_self_merge.py` (configurable paths) |
| `tools/rush_path_safety.py` | **Extracted** → `tools/path_safety.py` (behaviour unchanged; one docstring overclaim corrected) |
| Dragnet protocol + `LESSONS.md` + `docs/templates/VERIFICATION.md` + agent decision log | **Extracted** → `LESSONS.md` (A2, A9, B5), `templates/docs/LESSONS.md`, `templates/docs/VERIFICATION.md`, `templates/docs/agent-decision.md` |
| `.claudeignore` excluding build output, unsorted inbox, keys | **Pointer** — copy the idea: keep unsorted drafts out of agent context |
| `tools/check-docs-impact.py` — user-facing change without docs fails (label bypass) | **Pointer** — path lists are Rush-specific; easy to generalise when needed |
| `tools/check-repo-hygiene.py` — no build output, binaries, private-key markers in tracked files | **Pointer** — strong candidate for the next extraction |
| `tools/validate-doc-sync.py` + `docs/docmap.toml` — docs map, freshness dates, link checks | **Pointer** — heavier; worth it for doc-heavy projects |
| `tools/dragnet.py`, `tools/validate-evidence.py` | **Pointer** — tied to `release/milestones.toml`; the method is in `protocols/02-evidence.md` §10 |
| `.github/workflows/reassess.yml` — scheduled/N-merge "zoom-out" snapshot | **Pointer** — described in `protocols/05`; note the `set -e`/heredoc fixes (LESSONS F1, F2) |
| `docs/HISTORY.md` "ready reckoner" (eras, truth anchors, document graveyard) | **Pointer** — good format for onboarding a new agent to an old repo |
| optid daemon, image builders, LiveDev, benchmarks | Project-specific |

## AutoRouter — `db8c1de` (MIT)
Quota-aware, capability-tiered model routing methodology + toolkit (Hermes, OpenCode).

| Item | Status |
|---|---|
| `scripts/classify.py`, `scripts/calibrate_gate.py`, `tests/gate/labeled_prompts.csv` — complexity gate with risk overrides and separate under/over-routing budgets | **Extracted** → `tools/complexity_gate/` (harness hook removed; same calibration results: 0/162 under, 27/162 over, 26/26 risk prompts kept complex) |
| `docs/enforcement.md` + `tests/test_docs_claims.py` — enforced vs advisory ledger, test that docs agree | **Extracted** (as a rule) → `protocols/02-evidence.md` §7, LESSONS A11 |
| `templates/orchestrator.md`, `templates/subagent.md` — delegation orchestrator prompt | **Pointer** — useful starting prompt for a model-pool orchestrator; advisory only |
| `scripts/score_models.py` — benchmark provenance required, "insufficient evidence" instead of a tier | **Pointer** — the provenance rule is in LESSONS A10/D2 |
| `eval/` harness (task set, isolation, pinned models) | **Pointer** — reusable eval skeleton for comparing routing arms |
| Hermes/OpenCode integrations, setup command | Project-specific |

## local-ai-relay — `26bf4ab` (Apache-2.0)
Local dashboard that exposes AI web chats as an OpenAI-compatible endpoint (TypeScript).

| Item | Status |
|---|---|
| `AGENTS.md` — one source of truth, deliverable format (branch, full SHA, PR URL, checks), parallel workers under one coordinator, readiness ≠ mock/login | **Extracted** → `protocols/01`, `protocols/04`, `skills/honest-report` |
| `.agents/*/BRIEFING.md`, `handoff.md` — worker brief with succession, five-part handoff report | **Extracted** → `templates/agents/BRIEFING.md`, `templates/agents/handoff.md` |
| `.agents/forensic_auditor/` — audit-only, hypotheses tested/rejected | **Extracted** → `agents/forensic-auditor.md` |
| `.agents/implementer_1/ponytail_skill.md` — simplest-solution ladder | **Extracted** → `skills/simplest-thing/` (its original author is not recorded in the repo) |
| `docs/retry-policy.md` — failure-class taxonomy (retryable vs not), backoff with jitter, cancellation | **Pointer** — good reference for any agent that calls flaky providers |
| `docs/adr/0002-provider-policy-gate.md` — terms-of-service review before calling a browser provider stable | **Pointer** |
| `src/browser/serial-queue.ts`, `src/capabilities/evidence-store.ts` (capability states `installed → authenticated → reachable → ready → degraded → disabled`) | **Pointer** — small, reusable TypeScript pieces |
| Browser drivers, extension, release tooling | Project-specific |

Note: the `.agents/` files contain an absolute local home path; nothing from them was copied verbatim.

## model-hierarchy — `96b8ff4` (MIT)
"Model Atlas": AI model rankings with evidence attached, daily refresh, static dashboard.

| Item | Status |
|---|---|
| Fetch contract: return a snapshot or raise with instructions; a failing source never fails the run; last good snapshot kept without refreshing dates; reject truncated rosters and date regression | **Extracted** (as rules) → LESSONS A10, D2; `protocols/02-evidence.md` §8 |
| `output/atlas.json`, `output/subscriptions.json` | **Pointer** — live data an agent or router can read to choose models (pairs with the complexity gate) |
| `hierarchy/fetch/` adapters, dashboard | Project-specific |

## AIup — `bc28e38` (MIT)
One command to update AI CLIs and desktop apps and clean caches (bash + PowerShell).

| Item | Status |
|---|---|
| Honest-run rules: drain piped output, real exit codes, durations after work finishes, exit 1 on any failure, check-only mode skips tools with no check mode | **Extracted** (as rules) → LESSONS F3 |
| `bin/aiup` `stream_progress()` (lines ~577–680) — one rolling progress line with elapsed time and "quiet for Ns" | **Pointer** — depends on AIup globals; lift when a second script needs it |
| Summary dashboard table, self-update-then-resume, `jq` → Python JSON fallback | **Pointer** |
| `tests/smoke.sh`, `tests/smoke.ps1` | **Pointer** — cross-shell smoke-test pattern |

## Standin — `98ffee8` (MIT)
Browser automation + credential vault MCP server, packaged as a Claude plugin marketplace.

| Item | Status |
|---|---|
| `skills/credential-plumbing/SKILL.md` — never leak a secret; get credentials without asking; ask for exactly one thing | **Extracted** (secret rules) → `protocols/01` §9, `protocols/06`; the skill itself is tied to Standin's tools |
| `.jules/sentinel.md` — path traversal and prototype pollution fixes | **Extracted** (as lessons) → LESSONS E1, E2; `tools/path_safety.py` |
| `.jules/bolt.md` — cached length-ordered redaction regex | **Extracted** (as lesson) → LESSONS E3 |
| `.claude-plugin/marketplace.json` layout | **Reused** — this repository's plugin manifests follow it |
| Vault, MCP server, runner | Project-specific |

## VigilanTune — `82eea4c` (MIT)
Windows power/thermal tuning agent (C++).

| Item | Status |
|---|---|
| `AGENTS.md` — one task one PR, never type GUIDs from memory, no hardware claims without a pasted transcript, stop and report instead of improvising, five-line PR description | **Extracted** → `protocols/01`, `protocols/08`, `templates/AGENTS.md`, LESSONS A6, A7 |
| `CLAUDE.md`/`GEMINI.md` as `@AGENTS.md` shims | **Extracted** → `templates/CLAUDE.md`, `templates/GEMINI.md` |
| `docs/PLAN.md` — "What the owner is building", status table with gates and NEEDS HUMAN | **Extracted** → `protocols/05`, `protocols/08` |
| Agent, watchdog, controller code | Project-specific |

## PostHumanOS — `aed1265` (MIT)
OS research programme (documents only).

| Item | Status |
|---|---|
| ADR 0001 "no dismissal" + `AGENTS.md` decomposition rules | **Extracted** → `protocols/05-research-and-decisions.md`, LESSONS C8 |
| `.github/ISSUE_TEMPLATE/research_claim.yml`, `prototype_task.yml` | **Pointer** — issue forms for research claims with evidence fields |
| Architectural invariants ("no autonomy without admissibility", …) | Project-specific wording; the pattern (a few named invariants every change is checked against) is in `templates/AGENTS.md` "Boundaries" |

---

## Cross-repository findings from running the extracted tools

`tools/audit_ci_trust.py` run against each repository on 2026-12-05:

| Repository | Findings | Main issues |
|---|---:|---|
| Archiv | 0 | — |
| Rush-linux | 65 | 43 actions not pinned to a commit SHA; 17 checkouts keep credentials; `release-drafter.yml` asks for `contents: write` on `pull_request` (low risk: GitHub makes the token read-only for fork PRs) |
| model-hierarchy | 9 | unpinned actions, checkout credentials, no PR cancellation |
| VigilanTune | 7 | no `permissions:` block, unpinned actions |
| AutoRouter | 4 | unpinned actions, checkout credentials |
| local-ai-relay | 4 | checkout credentials, no PR cancellation |
| AIup | — | no workflows |

`tools/audit_status_claims.py` on Archiv: 0 findings. Nothing in the other repositories was
changed by this survey.
