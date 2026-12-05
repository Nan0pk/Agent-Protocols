# Branch decisions and deletion log

Rules: [HOUSEKEEPING.md](HOUSEKEEPING.md#safety-rules-read-before-deleting-or-merging-anything).
Every deletion gets a row in the log with the full SHA, so it can be restored:
`gh api -X POST repos/Nan0pk/REPO/git/refs -f ref=refs/heads/BRANCH -f sha=SHA`.

## Branches holding work not on main (task H4)

Replace `undecided` with `recover (PR #n)`, `keep: <reason>` or `delete` plus the evidence
(e.g. "`git cherry` shows all commits in main"). Deletions need the owner's yes (HUMAN.md 3);
note it here.

| Repository | Branch | Decision | Evidence | Owner yes |
|---|---|---|---|---|
| archiv | work/20260912-owner-truthfulness-rule | undecided | | |
| archiv | work/20260921-s13-index-freshness | undecided | | |
| archiv | arena/476a6970-archiv | undecided | | |
| archiv | fix/spreadsheet-padded-budget | undecided | | |
| archiv | codex/pr-304-help-test | undecided | | |
| local-ai-relay | codex/fix-signin-composer | undecided | | |
| local-ai-relay | arena/019f9ad5-local-ai-relay | undecided | | |
| rush-linux | work/20260912-runtime-pm-fail-closed-gate | undecided | | |
| rush-linux | chatgpt/impact-based-verification-freshness | undecided | | |
| rush-linux | deps/consolidated-20260726 | undecided | | |
| rush-linux | graphify-data | undecided | | |
| vigilantune | vigilantune | keep: source for PLAN.md T3.9 (port the ECU engine) | 8 commits not on main, 2026-05-23 | not needed |

## Deletion log (tasks H3, H4)

| Date | Repository | Branch | Full SHA | Reason |
|---|---|---|---|---|
