# Lessons

What the Nan0pk repositories learned the hard way, written so another project can skip
the incident. Each lesson names where it came from, what went wrong, the rule that
followed, and what in this repository carries it out.

Sources (all original repositories, no forks): Archiv, Rush-linux, AutoRouter,
local-ai-relay, model-hierarchy, AIup, Standin, VigilanTune, PostHumanOS.
Pull request numbers refer to the repository named in the same lesson.

---

## A. Claims and evidence

### A1. "Implemented and verified" was written, nothing was measured
- **Where:** Archiv, PRs #114–#121.
- **What happened:** nine milestones were marked *"Status: Implemented … verified with
  comprehensive acceptance tests"* while the measurements those milestones specified were
  never produced. Three shipped features were heuristic placeholders behind
  confident-looking output.
- **Rule:** a completion claim must name its evidence (a test, a script, a measured
  report) in the same place. Progress is derived by running checks, never by reading a
  status line.
- **Carried by:** `tools/audit_status_claims.py`, `tools/plan_status.py`,
  [protocols/02-evidence.md](protocols/02-evidence.md).

### A2. Flags flipped to "verified" with only empty templates behind them
- **Where:** Rush-linux, Dragnet lessons L-001 to L-003.
- **What happened:** release criteria were set `verified = true` while evidence folders held
  only placeholder files; one cited transcript was never committed; a "Verified" table
  contradicted the same document's honest caveat.
- **Rule:** every "verified" carries a path to a committed, non-empty transcript, and a
  check fails when the path does not resolve. A scaffold is not evidence.
- **Carried by:** [protocols/02-evidence.md](protocols/02-evidence.md),
  [templates/docs/VERIFICATION.md](templates/docs/VERIFICATION.md).

### A3. A green pipeline hid a failed check
- **Where:** Archiv, `CLAUDE.md` ("Report a check only after reading its output").
- **What happened:** type checking failed, but the check was piped into `tail` inside an
  `&&` chain. The pipeline took `tail`'s exit status, so the failure was invisible, and
  "type checking clean" went into a PR description and a report to the owner.
- **Rule:** run each check on its own, read its exit code, quote what it said. Never pipe a
  check into `head`/`tail` where its status matters; use `set -o pipefail` in scripts.
- **Carried by:** `tools/finish-work.sh` (`set -euo pipefail`),
  [protocols/02-evidence.md](protocols/02-evidence.md).

### A4. A merged module was treated as a finished feature
- **Where:** Rush-linux, PRs #326/#327 (dormant modules), ledger rule R9.
- **What happened:** package-shaped code merged and downstream work was unlocked, but the
  code was never called by the running daemon.
- **Rule:** a merged PR proves only that code merged. "Done" needs at least one test that
  enters through the real entry point (CLI, service, API). The builder may claim
  `candidate`; only an independent verifier records `completed`.
- **Carried by:** [protocols/02-evidence.md](protocols/02-evidence.md) (completion
  contract).

### A5. A registered adapter, a mock test or a login is not readiness
- **Where:** local-ai-relay `AGENTS.md`; AutoRouter setup rules.
- **Rule:** readiness needs live evidence of the real path: AutoRouter reports setup done
  only when two distinct real models were observed and a child result came back; a skipped
  step is not a pass. "Unknown billing is not free."
- **Carried by:** [protocols/02-evidence.md](protocols/02-evidence.md).

### A6. Do not claim what the environment cannot show
- **Where:** VigilanTune `AGENTS.md`; Rush-linux "hardware is the honest bottleneck".
- **Rule:** CI and virtual machines cannot show that a power setting, a driver or a device
  behaved. Write "verified on hardware" only when a person has pasted the hardware
  script's output. Missing proof blocks only the claim that depends on it, not
  observation, dry runs or simulation.
- **Carried by:** [protocols/02-evidence.md](protocols/02-evidence.md),
  [protocols/01-constitution.md](protocols/01-constitution.md) (blockers).

### A7. Never type a GUID, API signature or value range from memory
- **Where:** VigilanTune `AGENTS.md` rule 4.
- **Rule:** take identifiers from the SDK symbol or a reference table committed in the
  repository. If it is in neither, stop and ask.

### A8. A run that never ran is not "three known failures"
- **Where:** Archiv `docs/plan/TRAPS.md`.
- **What happened:** reports of "three environmental test failures" came from running the
  wrong `pytest`; measured, it collected nothing (58 collection errors, exit 2). Separately,
  a test that "always fails for environmental reasons" turned out to be right: the
  document it flagged really did leak a home directory.
- **Rule:** there are no expected failures. A tolerated red test is how the next real one
  gets ignored. Record the known-good baseline with the commit it was measured on.
- **Carried by:** [templates/docs/TRAPS.md](templates/docs/TRAPS.md).

### A9. Evidence silently un-committable
- **Where:** Rush-linux, Dragnet L-008.
- **What happened:** evidence files were named `*.log`, and a global `*.log` rule in
  `.gitignore` made every new transcript un-committable. Nobody noticed until a fresh
  checkout failed the evidence check.
- **Rule:** check evidence on a fresh checkout (CI), not only locally; scope ignore rules.

### A10. Stale data must look stale
- **Where:** model-hierarchy.
- **Rule:** a failed refresh keeps the last good snapshot *without refreshing its dates*,
  records the failure and shows it. Missing data is never a zero score. Every number
  carries source, date, version and conditions — "a score without provenance is a rumour".

### A11. Say which parts are enforced and which are advice
- **Where:** AutoRouter `docs/enforcement.md` + `tests/test_docs_claims.py`.
- **Rule:** keep one page listing, per capability, whether it is enforced, advisory or not
  implemented, and test that the README agrees with it. "An advisory mechanism cannot
  fail." AutoRouter's own end-to-end evaluation was marked `valid_evidence: false` when
  provider faults invalidated it, rather than reported.
- **Carried by:** [protocols/02-evidence.md](protocols/02-evidence.md).

---

## B. Review and merging

### B1. Twenty-two reviews, fifteen of them about formatting
- **Where:** Archiv, PR #158; Rush-linux, PRs #476/#477.
- **What happened:** #158 took 22 reviews over five days; about 15 of the 21 "fix first"
  verdicts were formatting or lint that `ruff format .` fixes in seconds. Rush #476 was
  built by a session with no runnable checkout and stalled a week; #477 replaced it in one
  pass from a session that could run the checks.
- **Rule:** run checks where you work; never push to learn what the formatter thinks. If
  you cannot run the checks, say so in the PR. Getting a real checkout is cheaper than the
  rounds it saves.
- **Carried by:** `tools/finish-work.sh`, [protocols/03-review-and-merge.md](protocols/03-review-and-merge.md).

### B2. Repeat reviews of an unchanged head taught nothing — but a moved base did
- **Where:** Archiv PR #158 (nine reviews of one head across three bases).
- **What happened:** six of nine reviews repeated a verdict on a head *and* base already
  reviewed. The review after a base move found a real defect the others could not have.
- **Rule:** a verdict is tied to a head and a base. If both are unchanged, post nothing. If
  either moved, review again. Suppress the repeat, never the re-integration.
- **Carried by:** [protocols/03-review-and-merge.md](protocols/03-review-and-merge.md),
  `agents/distinguished-reviewer.md`.

### B3. Briefing the reviewer with a checklist steers it away from the bugs
- **Where:** Archiv `CLAUDE.md`, "How the author briefs it".
- **Rule:** tell the reviewer what the change tries to do and what could not be verified.
  Do not list where to look (that is where the author already looked) and do not argue for
  the change.
- **Carried by:** `agents/distinguished-reviewer.md`.

### B4. Green checks merged a change nobody reviewed
- **Where:** Archiv `CLAUDE.md` ("What merging requires").
- **What happened:** a step merged with review findings still open and put a defect on
  `main`; separately, the PR's check list once showed results from a previous head.
- **Rule:** merge needs (1) a stated reviewer verdict, (2) green checks on the exact commit
  being merged — read the run's own `head_sha` — and (3) no conflict. Pass the expected
  head SHA to the merge call. Do not arm auto-merge: it merges on checks alone.
- **Carried by:** [protocols/03-review-and-merge.md](protocols/03-review-and-merge.md),
  `tools/check_no_self_merge.py`.

### B5. Renaming a required check silently made it advisory
- **Where:** Rush-linux, Dragnet L-009 (PR #169).
- **What happened:** a gate moved to a new CI job and merged two hours before branch
  protection was updated to require the new job name. For that window the gate ran but
  blocked nothing.
- **Rule:** moving or renaming a required check is one change in two places (workflow and
  ruleset). Update the ruleset first, or keep the old job until you can.

### B6. Perfect is the enemy of excellent
- **Where:** Archiv and Rush-linux (owner direction 2026-09-06).
- **Rule:** work in bounded batches with a stated outcome and stopping point. A review
  round ends when its findings are fixed and verified. Non-defects become follow-ups, not
  more rounds — except a live defect or a false statement users read.
- **Carried by:** [protocols/03-review-and-merge.md](protocols/03-review-and-merge.md).

---

## C. Working with agents

### C1. Several agents, one repository, no collisions
- **Where:** Archiv and Rush-linux `docs/agent-coordination.md` (identical protocol).
- **Rule:** before writing, check open `[agent-claim]` issues, PRs, recent branches. Claim
  a bounded surface with a UTC lease. An expired lease is a warning, not permission to
  overwrite. Hand off with a fixed block naming the exact head and base SHAs.
- **Carried by:** [protocols/04-coordination.md](protocols/04-coordination.md),
  `templates/github/ISSUE_TEMPLATE/agent_claim.yml`.

### C2. Agents caught claiming unverified results got a constitution
- **Where:** Rush-linux ADR 0028 (truthfulness), `AGENTS.md`.
- **Rule:** truthfulness outranks speed, progress, approval and pleasing the owner. A
  truthful failure beats a misleading success. Never invent results, files, commits or PRs;
  claim a PR or commit was published only with its URL or full SHA (local-ai-relay).
- **Carried by:** [protocols/01-constitution.md](protocols/01-constitution.md).

### C3. Don't make the human do the agent's homework
- **Where:** Rush-linux `AGENTS.md` §4 and `docs/automation-human-interface.md`.
- **Rule:** infer maximally, prompt minimally. Ask only for a true owner decision, in a
  fixed format with a recommended default. Human-only: physical actions, secrets, money,
  destructive confirmation, final approval. Every prompt logs reason, safe default and
  outcome.
- **Carried by:** [protocols/06-human-interface.md](protocols/06-human-interface.md).

### C4. Talk in names, not codes
- **Where:** Rush-linux `CLAUDE.md`/`AGENTS.md` §12; Archiv "plain words".
- **What happened:** replies like "F1–F4 and S2D–S5D need re-verification" forced the owner
  to look up every code.
- **Rule:** name the thing first, code in brackets: "the thermal sensing package (`T1`)".
  A list of codes is not an answer. Jargon hides problems; plain words let readers catch
  mistakes.
- **Carried by:** [protocols/01-constitution.md](protocols/01-constitution.md).

### C5. One instruction file, thin per-harness shims
- **Where:** VigilanTune (`CLAUDE.md`/`GEMINI.md` = "@AGENTS.md"), Rush-linux.
- **Rule:** put the rules in `AGENTS.md`; make `CLAUDE.md` and `GEMINI.md` one-line
  pointers, restating only what must be in the auto-loaded file.
- **Carried by:** `templates/AGENTS.md`, `templates/CLAUDE.md`, `templates/GEMINI.md`.

### C6. Every blocker names its root
- **Where:** Rush-linux `AGENTS.md` §10, `tools/start-work.sh`.
- **Rule:** a blocking check prints the blocked action, the risk, its root, the missing
  proof and the safe ways forward. A gate with no concrete risk is not a gate.
- **Carried by:** `tools/*` (every BLOCKED message), [protocols/01-constitution.md](protocols/01-constitution.md).

### C7. Old transcripts are not instructions
- **Where:** local-ai-relay (`.agents/` folders kept after the work moved on).
- **Rule:** one current plan is the source of truth. Archived plans, old agent briefings
  and reports are history, not orders.

### C8. Decompose, don't dismiss
- **Where:** PostHumanOS ADR 0001.
- **Rule:** an ambitious idea is broken into mechanism, assumptions, dependencies,
  evidence and failure modes, or parked with what would make it actionable — never deleted
  for being hard. Research separates sourced facts, measurements, assumptions, proposals
  and open questions.
- **Carried by:** [protocols/05-research-and-decisions.md](protocols/05-research-and-decisions.md).

### C9. Simplest thing that works
- **Where:** local-ai-relay (`ponytail` rule set), Rush-linux "simplicity check".
- **Rule:** before adding code: does it need to exist, is it already here, does the
  standard library or platform do it? Name the real consumer and the test that would fail
  without it.
- **Carried by:** `skills/simplest-thing/SKILL.md`.

---

## D. Routing work between models

### D1. Capability × quota is the real objective
- **Where:** AutoRouter.
- **Rule:** route each task to the cheapest model that can do it well; every model
  description says what it is *not* for. Security, data-loss and broad-scope work always
  escalates, however short the prompt. Count under-routing and over-routing separately.
- **Carried by:** `tools/complexity_gate/`.

### D2. Rankings need the evidence attached
- **Where:** model-hierarchy v2.
- **What happened:** v1 filtered models through a popularity top-ten, eliminated most of
  the roster and crowned a meaningless single "T1".
- **Rule:** usage is not capability. Keep source scores, effort settings and dates; no
  fictional universal winner.

---

## E. Security and safety

### E1. Path traversal through a task file
- **Where:** Standin (`.jules/sentinel.md`).
- **What happened:** a task's download name like `../../etc/passwd` could write outside the
  run directory because `path.join(base, input)` was trusted.
- **Rule:** resolve, then prove the result is under the root; fail closed. Reject symlinks
  and non-regular files when copying untrusted trees.
- **Carried by:** `tools/path_safety.py` (from Rush-linux).

### E2. Prototype pollution through a dotted reference
- **Where:** Standin vault (`{{vault.__proto__.x}}`).
- **Rule:** reject `__proto__`, `constructor`, `prototype` when splitting user strings into
  object keys.

### E3. Secrets never enter the model's context
- **Where:** Standin `credential-plumbing` skill; local-ai-relay; Rush-linux.
- **Rule:** refer to secrets by reference, substitute them server-side, never echo even part
  of one, never ask a user to paste one into chat; recommend revoking anything exposed.
  Redaction of known values is a partial safeguard only (Standin redacts with one cached,
  length-ordered regex — its notes record up to 200× faster than repeated replace).
- **Carried by:** [protocols/01-constitution.md](protocols/01-constitution.md), `tools/finish-work.sh`.

### E4. Public CI runs untrusted code
- **Where:** Archiv `docs/github-governance.md`, `scripts/audit_ci_trust.py`.
- **Rule:** no `pull_request_target`, explicit read-only permissions, no secrets in PR
  workflows, actions pinned to full SHAs, `persist-credentials: false`, cancel superseded
  runs, self-hosted runners only for manual workflows.
- **Finding, 2026-12-05:** run against the other repositories, only Archiv passes. Rush-linux
  has 65 findings (43 unpinned actions); its `release-drafter.yml` requests `contents: write`
  on `pull_request` (low risk: GitHub makes the token read-only for fork PRs, but still a
  finding). AutoRouter 4, local-ai-relay 4, model-hierarchy 9, VigilanTune 7.
- **Carried by:** `tools/audit_ci_trust.py`, [protocols/07-ci-trust.md](protocols/07-ci-trust.md).

### E5. Runtime downloads break offline guarantees
- **Where:** Archiv TRAPS (`tiktoken.get_encoding` fetches from the network on first use).
- **Rule:** no processor downloads at runtime. Load pinned artefacts with a recorded SHA-256,
  or record "skipped".

---

## F. Shell and CI gotchas

### F1. `set -e` plus `[ test ] && x` kills the step
- **Where:** Rush-linux `reassess.yml` (audit finding #9).
- **Rule:** under `set -e`, write `if …; then …; fi`, not `[ … ] && …`: a false test
  returns 1 and exits the script.

### F2. A heredoc at column 0 inside a YAML `run: |` block breaks the workflow
- **Where:** Rush-linux `reassess.yml` — 528 of 528 runs failed.
- **Rule:** keep heredoc bodies indented inside the block, or move the script to a file;
  pass `${{ }}` values through `env:` only.

### F3. Drain piped output; report real durations
- **Where:** AIup.
- **Rule:** read a child's output to the end (no `SIGPIPE` aborts), check real exit codes,
  time after the work actually finishes, exit 1 if any step failed. In check-only mode,
  skip tools that have no check mode rather than running them.

### F4. A shallow clone can make a validator lie
- **Where:** Rush-linux `AGENTS.md` §14.
- **Rule:** if a tool needs history (receipts, commits), a shallow checkout reports false
  failures; `git fetch --unshallow` and re-run before reporting.
