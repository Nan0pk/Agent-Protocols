# Handoff: fixes and housekeeping across the Nan0pk repositories

Start here. Any agent, any harness. This folder is everything needed to carry on the work
found by the survey of 2026-12-05. Nothing below has to be re-discovered, and nothing in it
is a claim you have to trust: every task carries a command that proves whether it is done.

| File | What it is |
|---|---|
| [queue.json](queue.json) | 24 tasks in order, each with a done-check. Progress is read from the checks, never written down. |
| [repos/](repos/) | One brief per repository: how to set it up, how to check it, what is wrong, what to do. |
| [HOUSEKEEPING.md](HOUSEKEEPING.md) | Branches, dependency PRs, licences, versions, READMEs: what to prune and merge, and the safety rules. |
| [HUMAN.md](HUMAN.md) | What only the owner can do or decide, with a recommended answer for each. |
| [bootstrap.sh](bootstrap.sh) | Sets up the workspace and tools; `--verify` checks it. |
| [check.py](check.py) | Done-checks on GitHub state (PR merged, issue closed, branch gone, default branch green). |

## 1. Set up the environment

You need a **workspace folder** with `Agent-Protocols` and the nine repositories side by side:

```text
workspace/
  Agent-Protocols/  aiup/  archiv/  autorouter/  local-ai-relay/  model-hierarchy/
  posthumanos/  rush-linux/  standin/  vigilantune/
```

All nine repositories are public, so cloning needs no token. Pushing branches, opening PRs and
deleting branches needs push access; changing repository settings needs admin (see HUMAN.md).

```bash
git clone https://github.com/Nan0pk/Agent-Protocols.git
```

```bash
bash Agent-Protocols/handoff/bootstrap.sh
```

```bash
bash Agent-Protocols/handoff/bootstrap.sh --verify
```

Bootstrap clones what is missing (full history, file contents on demand), fast-forwards clean
default branches, never touches local changes, and installs missing Python check tools
(`pytest`, `ruff`, `shellcheck-py`, `pip-audit`). It reports what else is missing.

**Toolchains.** Python 3.12 or newer, Node 22 or newer with npm, Rust stable with cargo
(Rush-linux), git. Optional: `gh` (GitHub checks fall back to the REST API without it),
`pwsh` (PowerShell entry points; CI covers them).

**Windows-only work.** VigilanTune builds only with MSVC, CMake and vcpkg. Do not try on Linux:
push a branch and use its GitHub Actions Windows job as the build machine. Read the job log
with `gh api repos/Nan0pk/vigilantune/actions/jobs/<job id>/logs`.

**Network.** github.com, api.github.com, codeload.github.com, the npm, PyPI and crates.io
registries, and for model-hierarchy's Arena source `huggingface.co` and
`datasets-server.huggingface.co`. Standin's `npm ci` also tries to download Chromium for
Playwright; that failing does not fail the install.

### Per harness

- **Claude Code in the cloud.** Start the session with Agent-Protocols and the nine
  repositories attached; they are cloned next to each other, so the workspace is the parent
  folder of `Agent-Protocols`. Use this as the environment's setup script so tools are ready:
  `bash Agent-Protocols/handoff/bootstrap.sh || true`. Allow the hosts above.
- **Claude Code on a computer, Codex CLI, Gemini CLI, Copilot agent, Jules, OpenCode.** Clone
  Agent-Protocols into an empty folder, run bootstrap, then give the agent the kickoff prompt
  below. These harnesses read `AGENTS.md`; each repository has its own and it comes first.
- **A person.** The same steps; `queue.json` is readable as a checklist.

### Kickoff prompt (paste into any agent)

```text
You are continuing maintenance work on the Nan0pk repositories. The workspace is the folder
that holds Agent-Protocols and the nine repositories. Read Agent-Protocols/handoff/README.md
and follow it exactly. Run bash Agent-Protocols/handoff/bootstrap.sh --verify first. Take the
next task with plan_status (lane: <repository name, or "any">), read its brief, read that
repository's AGENTS.md or CLAUDE.md, do only that task, and report with the handoff format.
Never merge your own pull request. Stop and say so if a task needs the owner.
```

## 2. Pick a task

From the workspace folder:

```bash
python3 Agent-Protocols/tools/plan_status.py --root . --queue Agent-Protocols/handoff/queue.json
```

It runs every done-check and names the first task that does not pass. `--list` shows them
all; `--step F5` checks one; `--json` is for scripts.

**Several agents at once: one repository each.** Tasks are tagged `[repository]` in the title,
and tasks in different repositories do not depend on each other (except E1 first). Before
starting, check nobody else has: look for an open PR whose title starts with the task ID
(e.g. `F5:`) in that repository. Open a draft PR with that title as soon as you push, so
others see the claim. Archiv uses its own claim issues (`[agent-claim]`, see its
`docs/agent-coordination.md`); follow them there.

Priority: E, then F (security and broken things), then C, H, D. Within a phase any order.

## 3. Do the task

1. Read the task's brief in `repos/` (or `HOUSEKEEPING.md`) and the repository's own
   `AGENTS.md`/`CLAUDE.md`. **The repository's own rules win** over anything here.
2. Branch from the latest default branch. One task, one PR, unless the brief says the task
   is GitHub-only (deleting branches, closing PRs).
3. Run that repository's checks (listed in its brief) and read each exit code yourself.
4. Open the PR with the repository's template; say what you verified and what you did not.
5. Get an independent review (the `distinguished-reviewer` agent in this kit, or the
   repository's own reviewer). **Do not merge your own PR.** The owner merges, or a
   coordinator the owner named.
6. After merge, re-run the task's done-check. It passing is the only "done".

Rules that apply everywhere ([protocols/](../protocols/), summarised):

- Say what you ran and what it printed. "Should work" is not a result.
- A green check on an old commit proves nothing about a new one.
- Never weaken a test, a check or branch protection to get green.
- No secrets in files, logs, PR text or chat. No personal paths or names in commits.
- Anything destructive or hard to undo (deleting a branch with unmerged work, a tag, a
  release; repository settings) follows HOUSEKEEPING.md's rules or waits for the owner.
- Blocked? Say what is blocked, the risk, the root cause, what proof is missing, and the
  ways forward. Then take the next task you can do.

## 4. Report

Use [templates/agents/handoff.md](../templates/agents/handoff.md): what changed (PR links),
what you ran and saw, what you could not verify, what is next, what needs the owner.

## What this survey found

Checked on 2026-12-05 against the default branch of each repository (SHAs in `queue.json`):

| Repository | State | Main problems |
|---|---|---|
| Archiv | CI green on main | typer 0.29 breaks the console schema (PR #294); 7 green dependency PRs waiting; next planned step S18B needs the owner |
| Rush-linux | 848 Rust tests pass; checks pass in changed-files mode | 65 CI trust findings; full-mode checks fail in a fresh clone (fixture bug, lint debt); 37 stale docs; 2 dependency PRs |
| local-ai-relay | tests pass (384 + 62 e2e) | `npm audit` fails: 2 critical, 5 high in production dependencies; CI not run since August |
| Standin | 29 tests pass | **no CI**; 3 automated PRs never tested (2 duplicates); critical `cross-spawn` advisory |
| model-hierarchy | tests green | Arena source failing (issue #23): `/filter` gave HTTP 500 in the daily run and timed out after 60 s when re-tested |
| VigilanTune | main green (Windows) | T1.1 draft PR #6 fails 4 tests by design (stub); stale release notes |
| AutoRouter | all checks pass | 4 CI trust findings |
| AIup | 22 smoke tests pass | no CI; truncated LICENSE; 4 shellcheck warnings |
| PostHumanOS | documents only, no broken links | nothing to fix |

Branches: 56 safe to delete, 12 to decide. Dependency bumps: 8 open Dependabot PRs in Archiv
(7 green), 2 Dependabot branches in Rush-linux (both pass its Rust tests locally).

Not covered by this survey: Rush-linux issues, PRs and CI runs (no API access from the survey
session; read them first), anything needing physical hardware, and the owner's local machines.
