# 03 — Independent review and merging

From Archiv `CLAUDE.md` ("The distinguished reviewer") and Rush-linux
`docs/agent-protocol.md` (delegated reviewed merges, ADR 0027). Incidents: LESSONS B1–B6.
A ready-to-install reviewer agent is in
[`agents/distinguished-reviewer.md`](../agents/distinguished-reviewer.md).

## Roles

- **Owner** — direction, priorities, release declarations, anything destructive or physical.
- **Coordinator** — organises work, obtains independent review, integrates eligible changes,
  keeps going. May also build, but must get another agent's review before merging its own work.
- **Builder** — implements one coherent change, runs its own checks, opens a draft PR with
  accurate results and limits. Cannot approve its own work.
- **Reviewer** — a separate session that challenges the change and its claims. Does not
  silently fix what it reviews; if it changes behaviour it becomes a builder and needs its
  own reviewer.

The owner may delegate routine merges to a coordinator. That delegation covers integration
within accepted direction; it does not cover new direction, release claims, production
signing keys, trusted-hardware promotion or destructive physical actions. Apply
authorisation already given; do not turn it into repeated approval prompts.

## How a reviewer reads a change

**Wide view first, before the diff.** What is this project trying to be, and what does it
forbid? Read the constitution, decisions, known traps, definition of done, threat model and
the step's own specification. Then, before reading a line of the change, write down what
would make a change like this *wrong for this project even if the code were flawless*.

**Then zoom in, stepwise:**

1. Project purpose and present reality — what works, what is only proposed.
2. Architecture and boundaries — owners, interfaces, invariants, existing mechanisms.
3. Interactions — callers, consumers, shared state, failure propagation, recovery.
4. The issue and the change — does it address a cause or hide a symptom? Would something
   simpler or already present do?
5. Implementation and proof — read every changed file in full, then what calls it. Edge
   cases, units, missing input, concurrency, failure paths. Production-path evidence.
6. Back to a whole-system verdict — does it advance the goal and fit its neighbours?

Scale depth to impact: a typo needs a sentence, not a certification packet. The wide view
is loaded once and kept (a *standing* reviewer); later rounds get the diff and a note of
what changed in the rules since last time.

## What the reviewer must do

- Run the checks itself and report the actual output. There are no expected failures.
- Check the PR text against the code. A description that says more than the code does is a
  finding, not a wording nit.
- Try to break the change. Say where it is uncertain instead of picking a side.
- Review **accuracy** (behaviour, units, failure handling and docs agree with evidence),
  **completeness** (reaches the real entry point; acceptance items, integration, docs exist;
  no stubs or fake proof) and **risk** (tests match affected behaviour; security, rollback
  and hardware limits still hold).
- End with one verdict line: `MERGE`, or `FIX FIRST` with numbered problems each naming a
  file and the fix (Rush-linux equivalent: `ready` / `changes requested` / `inconclusive`).
  `inconclusive` is not permission to merge.
- Record the review on the PR against the full head and base SHAs.

## How the builder briefs the reviewer

Say what the change was trying to do, briefly, and stop.

- **Do not list things to look at.** A checklist shows where the author already looked —
  exactly where the defects are not.
- Do not ask it to confirm a property or argue for the change.
- **Do** state what is unverified (a job that could not run, a platform not available).
- Give facts it cannot get from the diff: the current commit, what changed in the rules,
  which steps the batch covers. Check them first; a wrong hash in a brief is the same
  carelessness as a wrong claim in a PR.

## Verdicts are tied to head *and* base

A verdict stands only while both the head and the base are unchanged. If both are
unchanged, post nothing and wait — a repeat verdict adds no information. If either moved,
review again: a moved base can change the integration result even when the head is
byte-identical. Suppress the repeat, never the re-integration. If nothing has moved and the
work looks stalled, treat it as a coordination problem and say what the builder is blocked on.

## What merging requires — all three

1. A reviewer verdict of `MERGE`, stated. Not inferred from silence or from a round whose
   findings are still open.
2. Green required checks **on the commit being merged**. Read the workflow run's own
   `head_sha`; check lists on a PR have shown results from a previous head.
3. No merge conflict and no unresolved review threads.

Then: re-fetch the PR immediately before merging, compare both SHAs, and pass the expected
head SHA to the merge call so it fails if anything new was pushed. Never use admin override,
bypass protection, force-push the default branch or weaken rules. Do not arm auto-merge — it
merges on checks alone. After merging, confirm GitHub reports it merged, record the commit,
check post-merge CI.

Unattended jobs, collectors and builders never merge their own PRs
(`tools/check_no_self_merge.py` scans automation for merge commands). Separate agents may
share one GitHub credential; record that honestly and do not call a shared-account comment
an independently authenticated approval.

## Order of work

Review first, then push once, then merge on green. Reviewing after pushing spends a CI run
on code about to change. If CI finds something the reviewer could not (it runs on a clean
machine), the fix goes back through the reviewer.

## Batches and stopping

- Take related steps together and review them as one batch.
- A round ends when its findings are fixed and verified. Do not go back for confirmation
  that the fix was fixed.
- Anything that is not a defect in shipped behaviour (a gap, a limit, a claim to narrow)
  becomes a follow-up item or a known-issue entry — not another round, not a wider change.
- The exception: a live defect, or a false statement users will read, is fixed before
  landing however many rounds it takes.

A change that is excellent and merged has moved the project; a change that is perfect and
still open has not.

## What review is not

The reviewer is another instance of the same kind of model and shares its blind spots. The
independent checks remain the tests, the acceptance criteria and CI. CI never substitutes
for review; review never substitutes for CI or acceptance evidence.
