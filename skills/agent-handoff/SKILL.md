---
name: agent-handoff
description: Coordinate with other agents or sessions working on the same GitHub repository — claim work, hand a pull request to a reviewer, claim a review, and stop cleanly. Use when starting substantial work in a shared repo, when a PR head is ready for review, or before ending a session with work in flight.
---

# Claim, hand off, stop cleanly

Full protocol: `protocols/04-coordination.md` in Agent-Protocols.

## Before writing

Check: the current plan item; open issues titled `[agent-claim]`; open PRs and their
head/base; recent branches and commits on the same files; review activity and CI. If
someone looks active on the same surface, do not start a competing implementation and do
not push to their branch — pick non-overlapping work or wait.

## Claim

Open an issue titled `[agent-claim] <work in words (code)>` (repository template:
`agent_claim.yml`) with: canonical work, worker/session, role (builder | reviewer |
coordinator | verifier), bounded scope and what you are not claiming, branch/PR, state, UTC
lease expiry. Refresh the lease while working. An expired lease is a warning, not
permission to overwrite.

## Hand the PR to review (top-level PR comment)

```text
Agent handoff v1
role: builder
worker: <worker/session>
work: <canonical work item>
claim: <issue number or none>
head: <full SHA>
base: <full SHA>
state: review-ready
unverified: <facts you could not verify, or none>
```

Facts only. Do not list places to look and do not argue for the change.

## Claim a review

Only if nobody is reviewing the same unchanged head/base:

```text
Agent review claim v1
role: reviewer
worker: <worker/session>
head: <full SHA>
base: <full SHA>
state: reviewing
```

A verdict is stale as soon as the head or the base changes.

## Stop

Before stopping, the repository (issue or PR, not a private chat) says: what was completed;
branch and PR; exact head/base; real review/CI state; blocker; exact next action; claim state
(`working`, `review-ready`, `reviewing`, `fix-required`, `merge-ready`, `blocked`,
`handed-off`, `finished`). Close the claim when finished.

These states are coordination only: `finished` never means the work is verified complete.
