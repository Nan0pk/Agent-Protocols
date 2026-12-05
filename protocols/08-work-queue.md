# 08 — A self-verifying work queue

From Archiv (`docs/plan/README.md`, `scripts/plan_status.py`) and VigilanTune
(`docs/PLAN.md`). The tool is [`tools/plan_status.py`](../tools/plan_status.py); a starter
queue is in [`templates/plan/`](../templates/plan/). Incident: LESSONS A1.

## Why

A plan whose progress is written as prose can be marked finished while nothing was
measured. So each step declares an acceptance check, and progress is **derived by running
the checks**, never by reading a status line. A forgotten checkbox is harmless, and if a
finished step breaks, the reported next step moves *backwards* to it.

It also lets a session with no memory of earlier work find the current state by running
one command, do exactly one step, and stop.

## Files

| File | What it is |
|---|---|
| `docs/plan/queue.json` | The single source of truth: ordered steps, dependencies, each step's acceptance check. |
| `docs/plan/QUEUE.md` | Optional human view; if kept, test that it matches `queue.json`. |
| `docs/plan/steps/S<NN>.md` | One file per step: reads, writes, must-not-change, network, evidence, validator, done-when. |
| `docs/plan/DECISIONS.md` | Settled decisions. Do not re-litigate. |
| `docs/plan/TRAPS.md` | Environment gotchas that already cost time, plus the known-good baseline. |

Acceptance kinds: `pytest` (node ids must pass), `artifact` (paths must exist; `.json`
must parse), `command` (shell commands must exit 0).

## Procedure

1. `python tools/plan_status.py` — prints every step's state and names the next incomplete
   one with its failing targets.
2. Read that step's file. If it is a **stub**, expanding it into a full declaration is
   itself a legitimate small piece of work: do that, commit, then implement. (Detail written
   months ahead is usually wrong, so far-off steps stay stubs.)
3. Do **only that step**. Adjacent tidying makes the PR unreviewable and breaks clean resume.
4. Run the checks, each on its own, reading its exit code.
5. Open one PR for the step.
6. Do not hand-edit status anywhere — there is no status field. If an acceptance check is
   wrong, fix the check and say so in the PR.

## Sizing

Every step must be finishable in one session. A step too large is one a dying session
leaves half-done. If it turns out bigger, split it in `queue.json`, note the split, carry on.
Splitting is expected, not failure.

## Ordering

Order is deliberate: the riskiest boundary gets pinned by tests *before* anything touches it;
cheap honesty fixes (stop overclaiming) come before deep work. `depends_on` is
authoritative; moving work between phases is a recorded decision.

## Gates and owner-only tasks (VigilanTune variant)

For a plan kept as a table instead of a queue file: take the lowest-numbered `todo`; do not
start a phase until the previous **gate** is `passed`; tasks marked **NEEDS HUMAN** are not
the agent's; "done" means CI green, the task's *done when* met, no invariant weakened, and
the task's row updated in the same PR. Every PR description has five lines: task id, what
changed, how it was verified (commands and output), what was not verified, invariants
touched.
