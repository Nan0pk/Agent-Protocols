# 04 — Multi-agent coordination

Lets several humans and AI workers (Claude, Codex, ChatGPT, Gemini, local CLIs, bots, CI)
share one repository without colliding, and hand work over through GitHub. Archiv and
Rush-linux use this protocol word for word; this is the project-neutral version.

This is a coordination layer only. It does not change the plan, priorities, completion
state or review requirements.

## Shared rule

Assume another worker may be active unless fresh repository evidence says otherwise.
Before starting or resuming write work, check:

- the current plan item and its specification;
- open issues titled `[agent-claim] …`;
- open pull requests and their current head/base;
- recent branches and commits touching the same files or subsystem;
- review comments and CI on overlapping work.

The absence of a task in *your* tool is not evidence that the work is free.

## Work claims

Before a substantial change, open one issue with
[`templates/github/ISSUE_TEMPLATE/agent_claim.yml`](../templates/github/ISSUE_TEMPLATE/agent_claim.yml).
It names: the canonical work item; the worker/session (distinguishable by another agent);
the role (`builder`, `reviewer`, `coordinator`, `verifier`); the bounded scope and likely
files; the branch or PR; the current state; and a UTC lease expiry.

A claim is temporary ownership of a work surface, not authority over project direction.

**Leases.** Refresh the lease while working, with a visible activity note. When stopping,
set a truthful terminal or handoff state and write the exact next action. An expired lease
is a warning, **not permission to overwrite**: inspect the branch, PR, commits, comments and
CI first; take over only when clearly abandoned or handed off, and record the takeover.

## Collision rule

If another worker looks active on the same item, branch, PR, files, decision or a tightly
coupled subsystem:

1. do not start a competing implementation;
2. do not push to their branch unless it is explicitly shared;
3. pick the highest-priority non-overlapping work the plan allows;
4. otherwise hold until it is integrated, abandoned or handed off.

When ownership is ambiguous, assume it is not yours.

## Builder handoff to review

Post as a top-level PR comment when a coherent head is ready:

```text
Agent handoff v1
role: builder
worker: <worker/session>
work: <canonical work item>
claim: <issue number or none>
head: <full SHA>
base: <full SHA>
state: review-ready
unverified: <facts the builder could not verify, or none>
```

Facts only; it must not steer the reviewer toward a conclusion.

## Review claim

Before reviewing, check nobody is already reviewing the same unchanged head/base, then post:

```text
Agent review claim v1
role: reviewer
worker: <worker/session>
head: <full SHA>
base: <full SHA>
state: reviewing
```

The final review is tied to that exact head/base and ends with the project's verdict
vocabulary (see [03](03-review-and-merge.md)). If either SHA changes, the verdict is stale.

## Stopping

Before stopping substantial work, the repository (not a private chat) must show: what was
completed; branch and PR; exact head/base where relevant; actual review/CI/verification
state; blocker, if any; exact next action; whether the claim is active, handed off, blocked
or finished. Close the claim when `finished`; keep a `handed-off` claim open only until the
successor's claim exists.

## Vocabulary

`working` · `review-ready` · `reviewing` · `fix-required` · `merge-ready` · `blocked` ·
`handed-off` · `finished`

These describe coordination only. `merge-ready` or `finished` never means the work item is
*completed* in the evidence sense ([02](02-evidence.md)).

## Parallel workers under one coordinator

(from local-ai-relay `AGENTS.md`) One coordinator owns the branch, integration, acceptance
checks and the single PR. Parallel workers edit only the disjoint paths they were given;
shared files and interfaces stay with the coordinator. Workers return commits or patches;
they do not open competing PRs, merge, or pick later backlog items. If workstreams are not
independent, run them in sequence instead.

Each worker brief is self-contained — goal, context, constraints, exact expected output —
because sub-agents start with fresh context. Each worker ends with a report in the shape of
[`templates/agents/handoff.md`](../templates/agents/handoff.md): what was observed (commands
and literal output), the reasoning, caveats, the conclusion, and how to re-verify.

## Versioning

Handoff blocks are `v1`. A future change must stay readable by older agents or say how to
interpret the new version.
