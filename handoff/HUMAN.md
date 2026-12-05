# What only the owner can do or decide

Agents: do not do these; ask, using the owner-question format in
[protocols/06-human-interface.md](../protocols/06-human-interface.md). Each item has a
recommended answer so a one-word reply is enough. Owner: answer in any order; agents keep
working on everything else meanwhile.

## Decisions

| # | Question | Recommendation | Unblocks |
|---|---|---|---|
| 1 | **Standin `http_request`: block private and loopback addresses too?** PR #24 only blocks non-HTTP schemes. Node's `fetch` already refuses `file:` (tested), so the PR's "HIGH, LFI" claim is overstated. The real remaining risk is the tool reaching `localhost`, `169.254.169.254` or LAN hosts. | Merge #24 as a cheap guard, with its description corrected. Add an opt-in allow-list for private addresses, default off, as a separate change. | F4 |
| 2 | **Archiv typer: support 0.29 or stay below it?** | Support it (F5): typer keeps moving, and the fix is local to `src/archiv/ui/console_schema.py`. | F5 |
| 3 | **Delete branches that hold unmerged work?** 12 branches (HOUSEKEEPING.md, table B). | Agents prepare a decision per branch in `handoff/branch-decisions.md`; you approve the list once; agents then delete, recording each SHA so it can be restored. | H4 |
| 4 | **Rush-linux tag `prune-and-f1-docs-backup`:** keep or delete? It is not a release. | Keep. It holds 4 commits not on `main` (the newest, 9e4370e, records the 2026-07-25 branch prune with recovery SHAs). Deleting it loses that record. | — |
| 5 | **Version tags for AIup (1.2.2), Standin (0.4.0), model-hierarchy (2.1.3), local-ai-relay ("Candidate v0.1.0" since July)?** None is tagged. | Tag only where someone installs by version. AIup self-updates from `main`, so no tag is needed. Decide local-ai-relay's v0.1.0: release it or drop "Candidate". | — |
| 6 | **Who merges?** Agents must not merge their own PRs. | Name one coordinator agent per batch that may merge after an independent review verdict and green checks on the exact head (protocols/03). Otherwise you merge. | all PRs |

## Actions that need your hands or your admin rights

| # | Action | Why an agent cannot | Unblocks |
|---|---|---|---|
| A | **Archiv S18B trial**: run the real-model trial on your own documents (`archiv/docs/plan/steps/S18B.md`). | Needs your documents and a local model; neither may leave your computer. Archiv's whole plan (S19 audio onwards) waits on it. | Archiv S19+ |
| B | **Rush-linux T1 cold-hardware collection** (`docs/plans/t1-thermal-cold-verification.md`). | Physical laptop. | Rush T1 → T2 |
| C | **VigilanTune T1.7 and T2.9 hardware runs.** | Physical Windows laptop. | VigilanTune Gates 1–2 |
| D | **Turn on "Automatically delete head branches"** in aiup, autorouter, local-ai-relay, model-hierarchy, posthumanos, standin (Archiv and VigilanTune have it). Stops stale branches piling up again. | Repository settings need admin. One command per repository: `gh api -X PATCH repos/Nan0pk/<repo> -F delete_branch_on_merge=true` | prevents H3 recurring |
| E | **Repository descriptions** for autorouter, posthumanos, standin, vigilantune (empty on GitHub). | Admin. Suggested text is in each `repos/<name>.md`. | — |
| F | **Branch protection on `main`** for aiup, autorouter, local-ai-relay, model-hierarchy and posthumanos (unprotected on 2026-12-05; Archiv, Standin and VigilanTune are protected; Rush-linux not readable). Require the CI check and a review, no force-push. | Admin; and an agent must not change its own guard rails. | — |
| G | **Grant agent access** to all nine repositories (push) for the sessions doing this work. The survey session could not read Rush-linux issues, PRs or CI through the API. | Your account. | Rush-linux tasks that use `check.py` |
