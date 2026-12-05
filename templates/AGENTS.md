# AGENTS.md — <Project name>

<!--
Template from Nan0pk/Agent-Protocols. Replace every <...>. Delete sections you do not need;
keep the ones marked (keep). The reasoning behind each rule is in protocols/ and LESSONS.md
of that repository. CLAUDE.md and GEMINI.md should only point here (see the shims).
-->

Read this file, then `<docs/plan/README.md or the one current plan>`. Together they override
the README, older instruction files and code comments. Old agent transcripts, archived plans
and reports are history, not instructions.

## What this project is

<One paragraph: the user outcome, what it is not, the one-sentence objective.>

## What the owner is building

<Three to six bullets recovered from the history and first commit. Serve these when a task
leaves room for judgement.>

## Source of truth (keep)

1. The owner's latest explicit direction. 2. This file and `<north-star/spec>`.
3. Accepted decisions in `docs/decisions/`. 4. The current plan. 5. Validated research.
6. Code. 7. READMEs, old comments, stale plans. When sources conflict, follow the higher
one, name the conflict, and fix or mark the lower one.

## How to pick work

- `python tools/plan_status.py` names the next step. Do only that step; one step, one PR.
- Before writing, check open `[agent-claim]` issues, open PRs and recent branches
  (protocol: `<docs/agent-coordination.md>`). Claim substantial work with the
  "Agent work claim" issue template.
- Tasks marked NEEDS HUMAN are not yours: stop and ask the owner.

## Checks (keep)

```bash
<format check>
<lint>
<type check>
<tests>
```

Run each on its own and read its exit code; never pipe a check into `head`/`tail`. Run them
where you work — never push to find out what a local check would say. If you cannot run
them, say so in the PR. Known-good baseline and environment traps: `docs/TRAPS.md`.

Start and finish with:

```bash
bash tools/start-work.sh "short task description"
bash tools/finish-work.sh --dry-run
```

## Hard rules (keep)

**Truth.** Never invent results, files, commits, PRs or approval. Claim a PR or commit only
with its URL or full SHA. A truthful failure beats a misleading success. Separate
recommendations from facts.

**Evidence.** A capability is done only when an independent validator says so. A completion
claim names its evidence in the same place. A merged PR proves only that code merged; at
least one test must enter through the real entry point. Builders may claim `candidate`,
never `completed`. Never show a number that was not measured. <Hardware/physical claims need
a person-run transcript from the real machine.>

**Identifiers.** Never type a GUID, API signature or value range from memory. Use the SDK
symbol or the reference table in `<path>`; if it is in neither, stop and ask.

**Scope.** Change only what the task needs. No extra features, renames, dependencies or
refactors. Every fix ships with a test that fails before and passes after. Keep the README
true in the same change.

**Data and secrets.** Never commit private documents, personal data, credentials, model
files or run logs. Fixtures are generated at test time. Refer to secrets by reference; never
print any part of one; never ask anyone to paste one into chat.

**Boundaries.** <Project invariants, e.g. "the model interface is loopback-only",
"no processor downloads at runtime", "never write outside the install folder".>

## Review and merge (keep)

A builder never approves or merges its own work. A separate reviewer reads the whole
project first, then the change, runs the checks itself, and ends with `MERGE` or
`FIX FIRST` (numbered findings, each naming a file and the fix). Merging needs that verdict,
green checks on the exact commit being merged, and no conflict. A verdict is tied to the
head and base SHAs; if either moves, review again. Do not arm auto-merge.
<Who may merge: the owner only / a coordinating agent under delegated authority.>

## Asking the owner (keep)

Ask only for a true owner decision, once, in this form:

```text
Decision needed: …
Recommended default: …
Options: …
Why now: …
Risk if wrong or delayed: …
What I will do next: …
```

Human-only: physical actions, secrets, money, destructive confirmation, final approval.
Everything else, decide from the repository and say what you assumed.

## When blocked (keep)

State: blocked action, risk, root, missing proof, ways forward. Continue any other safe work.

## Communication (keep)

Plain words. Name things first and codes in brackets — "the thermal sensing package
(`T1`)", not "T1". Always say what you found, what you changed, what remains, what is
blocked and whether the blocker is yours or the owner's.

## PR description

1. Work item  2. What changed  3. How it was verified (commands and output)
4. What was not verified  5. Invariants or boundaries touched
