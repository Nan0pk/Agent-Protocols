---
name: adopt-agent-protocols
description: Set up a repository with the Agent-Protocols kit — AGENTS.md with CLAUDE.md/GEMINI.md shims, agent-claim issue template, PR template, plan queue with the plan_status tool, CI trust and evidence audits, start/finish work scripts. Use when the user asks to add agent rules, agent protocols, a work queue, review discipline or CI hardening to a repository.
---

# Adopt Agent-Protocols in a repository

The kit lives in this plugin's root: `${CLAUDE_PLUGIN_ROOT}` (or a clone of
`https://github.com/Nan0pk/Agent-Protocols`). Copy only what the project needs — ask
nothing you can decide; state what you chose.

## 1. Look first

Read the target repository's existing `AGENTS.md`/`CLAUDE.md`, `.github/`, CI workflows,
plan documents and test commands. Extend what exists; do not add a parallel instruction
layer. If the repository already has an equivalent, keep it and only fill the gaps.

## 2. Pick the pieces

| Need | Copy from the kit | To |
|---|---|---|
| Agent rules | `templates/AGENTS.md`, `templates/CLAUDE.md`, `templates/GEMINI.md` | repo root (fill every `<…>`) |
| Several agents at once | `templates/github/ISSUE_TEMPLATE/agent_claim.yml` | `.github/ISSUE_TEMPLATE/` |
| Honest PRs | `templates/github/pull_request_template.md` | `.github/` |
| Self-verifying plan | `templates/plan/` + `tools/plan_status.py` | `docs/plan/` + `tools/` |
| Start/finish discipline | `tools/start-work.sh`, `tools/finish-work.sh` | `tools/` (set `CHECKS_CMD` or add `tools/checks.sh`) |
| Public CI hardening | `tools/audit_ci_trust.py` | `tools/` + a CI step |
| No unbacked "Status: done" | `tools/audit_status_claims.py` | `tools/` + a CI step |
| No self-merging automation | `tools/check_no_self_merge.py` | `tools/` + a CI step |
| Untrusted paths | `tools/path_safety.py` | wherever files are written from untrusted names |
| Model routing | `tools/complexity_gate/` | wherever prompts are routed |
| Traps, decisions, lessons, verification | `templates/docs/*.md` | `docs/` |

## 3. Fill in, don't paste blindly

- Replace every `<…>` in AGENTS.md with facts from this repository: real check commands,
  real invariants, who may merge. Delete sections that do not apply.
- Measure and record the known-good baseline in `docs/TRAPS.md` with the commit SHA.
- Run each new tool against the repository once and fix or report what it finds before
  wiring it into CI as blocking. Pin any action you add to a full commit SHA.

## 4. Verify and report

Run the repository's checks and each new tool; report with the `honest-report` format,
including any findings the tools raised that you did not fix.
