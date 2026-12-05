# Housekeeping

Branches, dependency PRs, licences, versions and READMEs across the nine repositories.
Inventory taken 2026-12-05 with the GitHub API (git for Rush-linux). Re-check before acting:
the done-checks in [queue.json](queue.json) (H1–H7) say what is still left.

## Safety rules (read before deleting or merging anything)

1. **Never delete** a default branch, a branch with an open PR, a protected branch, or a tag
   or release, unless HUMAN.md records the owner's yes.
2. **A branch is safe to delete** only if its PR was merged (squash merges leave the branch
   "ahead" of main; that is fine) **or** it has no commit missing from the default branch
   (`ahead_by` = 0 in `gh api repos/OWNER/REPO/compare/main...BRANCH`). Re-check both just
   before deleting; the inventory below can go stale.
3. **Record before deleting.** Append `repo branch full-SHA date reason` to
   `handoff/branch-decisions.md` in the same session, so anything can be restored with
   `gh api -X POST repos/OWNER/REPO/git/refs -f ref=refs/heads/BRANCH -f sha=SHA`.
4. **Delete with** `gh api -X DELETE repos/OWNER/REPO/git/refs/heads/BRANCH` (or
   `git push origin --delete BRANCH`). Branches only; no history rewrite anywhere.
5. **Dependency PRs merge** only with every required check green **on the PR's current head**,
   a review verdict (an agent other than the one merging, or the owner), and no conflict.
   Patch and minor bumps of a single package are "small". Major bumps, grouped bumps and
   anything touching build or release tooling get a full review. A red bump is a task, not a
   merge (Archiv #294 is F5).
6. Respect each repository's own rules first (Archiv: distinguished reviewer and claim issues;
   Rush-linux: `docs/agent-protocol.md`).

## A. Branches safe to delete (task H3): 56

All have a merged PR or no commit missing from main. Re-check with rule 2, record with rule 3.

| Repository | Branches |
|---|---|
| aiup (1) | `fix/update-first-progress` (#1 merged) |
| archiv (1) | `claude/affectionate-fermi-x0gf7c` (#177, #179 merged) |
| autorouter (3) | `codex/checkpoint-handoff-pilot`, `codex/fix-opencode-v2-pilot`, `codex/hermes-go-handoff` (#1–#3 merged) |
| local-ai-relay (11) | `agent/harden-auth` (#13 merged), `feat/u0-01-chatgpt-fedora`, `feat/u0-03-fault-injection-dogfood`, `feat/u0-04-publish-v0.1.0-prep`, `feat/u3-03-publish-v0.4.0-prep`, `feat/u5-01-scheduled-health-monitoring`, `agent/control-center`, `agent/use-existing-browser`, `feat/click-to-work`, `agent/startup-auto-discovery`, `feat/codex-smart-harness` (identical to main) |
| model-hierarchy (15) | every `arena/*` branch (PRs #1–#22 merged) |
| standin (21) | every branch except the three with open PRs (`bolt/totp-optimization-…`, `bolt/optimize-totp-…`, `sentinel-fix-ssrf-…`); exact names are in `queue.json` step H3 |
| rush-linux (4) | `deps/actions-node24-refresh`, `work/20260726-workspace-enablement-and-ci-audit`, `claude/serene-planck-e7jadv`, `claude/admiring-bohr-x0gf7c` (no commit missing from main) |

Afterwards ask the owner to turn on automatic head-branch deletion (HUMAN.md, D) so this
does not pile up again.

## B. Branches holding work not on main (task H4): decide each

For each: find out whether the work landed another way (`git cherry origin/main origin/BRANCH`
in a full clone: `-` lines are already in main), then **recover** (open a PR), **keep** (say
why), or **delete** (rule 3). Write the decision per branch in `handoff/branch-decisions.md`
and get the owner's yes for deletions (HUMAN.md, 3).

| Repository | Branch | Last commit | What it holds | Suggested |
|---|---|---|---|---|
| archiv | `work/20260912-owner-truthfulness-rule` | 2026-09-12 | 1 docs commit; PR #145 closed unmerged | check whether the rule is in CLAUDE.md now; delete if so |
| archiv | `work/20260921-s13-index-freshness` | 2026-09-21 | 3 commits (S13 incremental image index), no PR | S13 passes its acceptance check on main: check `git cherry`; delete if superseded |
| archiv | `arena/476a6970-archiv` | 2026-10-25 | 2 commits, design analysis; PR #219 closed | `docs/institutional-memory-design.md` may already hold it; delete if so |
| archiv | `fix/spreadsheet-padded-budget` | 2026-10-25 | 2 commits; PR #216 closed unmerged | check whether S16B/S16C (both passing) cover padded sheets; delete if so, else open a PR |
| archiv | `codex/pr-304-help-test` | 2026-12-02 | 5 fixes after PR #304 merged (plain-language add report, help panel test) | **likely real unmerged work**: rebase and open a PR |
| local-ai-relay | `codex/fix-signin-composer` | 2026-07-14 | 1 commit; PR #3 closed | check if the sign-in detection fix landed another way |
| local-ai-relay | `arena/019f9ad5-local-ai-relay` | 2026-07-25 | 1 docs commit (U0-01 audit) | keep the doc if still useful, else delete |
| rush-linux | `work/20260912-runtime-pm-fail-closed-gate` | 2026-09-12 | 5 commits on runtime PM fail-closed gating | **related to the active safety package D1**: give it to the D1 owner before deleting |
| rush-linux | `chatgpt/impact-based-verification-freshness` | 2026-09-13 | 7 commits on verification freshness | check against current validators |
| rush-linux | `deps/consolidated-20260726` | 2026-07-26 | 6 old dependency bumps | superseded by Dependabot; delete |
| rush-linux | `graphify-data` | 2026-07-23 | 1 snapshot commit, 1,559 commits behind | check whether a tool or page reads it; keep if so |
| vigilantune | `vigilantune` | 2026-05-23 | 8 commits: the ECU engine architecture, v0.5.0-gpu | **keep**: it is the source for PLAN.md task T3.9 ("port the ECU engine") |

## C. Dependency PRs

| Repository | PRs | State on 2026-12-05 | Task |
|---|---|---|---|
| archiv | #296 onnxruntime 1.32.0, #298 dependency-review-action, #305/#306 codeql-action, #307 reportlab 5.1.2, #308 pypdf 7.2.0, #309 action-gh-release 3.0.5 | all checks green, no conflicts; #298 and #296 are 1–2 weeks old, so rebase (`@dependabot rebase`) and wait for green on the new head before merging | H1 |
| archiv | #294 typer <0.30 | 6 tests fail; reproduced locally; cause found | F5 |
| rush-linux | `dependabot/cargo/signal-hook-0.4.6`, `dependabot/cargo/toml-1.2.1spec-1.1.0` | both pass Rush-linux's full Rust test suite locally (24 test groups each); CI state unknown to the survey | H2 |

No other repository has Dependabot. Adding it for `github-actions` is part of each C task, so
the SHA-pinned actions stay current. Add npm/pip/cargo ecosystems where the repository has a
lockfile.

## D. Licences (task H5)

- **AIup**: `LICENSE` is 7 lines: it names MIT but does not contain the MIT grant, so GitHub
  reports "NOASSERTION". Replace it with the full MIT text (copy `autorouter/LICENSE`;
  same holder, Nan0pk).
- **model-hierarchy**: the MIT text is complete, but a data-attribution note is appended, so
  GitHub cannot classify it. Move the note to a `NOTICE` file and link it from the README.

## E. Versions and release notes

| Repository | Version sources | Problem | Task |
|---|---|---|---|
| archiv | pyproject 0.1.0a7 = tag v0.1.0a7 = release | consistent | — |
| rush-linux | `VERSION` 0.7.0-beta.4, tags to v0.7.0-beta.4 | its own `validate-versions.py` guards this | — |
| vigilantune | CHANGELOG top 0.3.0-beta (2026-05-21); RELEASE_NOTES "nanoloop v0.3.0-beta"; CMake `project()` has no VERSION | release notes present the old name as current; no changelog entry for the rename (T0.6) or the Gate 0 work | H6 |
| local-ai-relay | package.json 0.1.0; RELEASES.md "Candidate v0.1.0" since July | owner decision | HUMAN 5 |
| standin | server and plugin 0.4.0, no tag | consistent; tagging is an owner decision | HUMAN 5 |
| aiup | `VERSION="1.2.2"` in `bin/aiup`, no tag (self-update reads main) | fine as is | — |
| model-hierarchy | pyproject = `__version__` = output `tool_version` = 2.1.3 | consistent | — |
| autorouter, posthumanos | none | nothing ships by version | — |

## F. READMEs

No README was found wrong in a way a check can prove, beyond the items above. When a task
changes behaviour, update the README in the same PR. Archiv generates README blocks from code
and fails a test on drift; keep it that way. For the others, a README review is: every
command in it runs as written; every relative link resolves; versions and names match the
table above; badges point at workflows that exist. Known items:

- **VigilanTune** README: the `nanoloop_config.ini` upgrade note is intentional; keep it.
- **Rush-linux**: 37 documents are past their 90-day verification date (task D2).
- **Standin** README says no licence was included in the backup, but `LICENSE` (MIT) exists:
  say the MIT licence was added after recovery ([repos/standin.md](repos/standin.md)).
- **Repository descriptions** are empty for autorouter, posthumanos, standin and vigilantune
  (owner action, HUMAN.md E). Suggested text is in each `repos/<name>.md`.

## G. Issues

| Repository | Issue | Action |
|---|---|---|
| archiv | #210 `[agent-claim] S19` | Lease expired 2026-10-22; S19 is blocked on the owner's S18B trial. Comment with the current state (task H7). The worker's local commits (47f193f, 9cfbad7) were never pushed; say they are presumed lost. Keep the issue open. |
| model-hierarchy | #23 daily refresh failures | Managed by the daily workflow; it closes itself when every source succeeds (task F6). |

No other repository has open issues.
