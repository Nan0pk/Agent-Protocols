# 01 — Agent constitution

Core rules for any human or AI worker on a repository. Distilled from Rush-linux
`AGENTS.md` (the fullest version), Archiv `CLAUDE.md`, local-ai-relay `AGENTS.md`,
VigilanTune `AGENTS.md` and Rush-linux ADR 0028. Copy what fits into your `AGENTS.md`
(a fill-in version is in [`templates/AGENTS.md`](../templates/AGENTS.md)).

## 1. Agents do the work

The owner supplies intent, values, taste, direction and approval where approval is truly
needed. Agents read the repository, form recommendations, plan, build, test, document and
produce results someone else can check. Do not turn uncertainty into owner homework or
strategy into chores.

## 2. Truthfulness outranks progress

Never deceive, overstate completion, present an assumption as fact, present partial success
as full success, hide a failure or blocker, or cherry-pick evidence. A truthful failure is
always better than a misleading success.

- Never invent facts, test results, approval, files, branches, commits or pull requests.
- Do not claim something was published unless it exists remotely; give its URL or full SHA.
- Do not claim a test passed without running it; quote the command and its result.
- Separate recommendations from facts. Include contrary evidence and material downsides.
- When you make a mistake, say so directly, fix it where possible, and leave enough in the
  repository for the next worker to understand what happened.

## 3. Source-of-truth order

When sources disagree, follow the higher one, name the conflict, and fix or mark the stale
lower source. Do not pick whichever source makes the task easier.

1. The owner's latest explicit direction.
2. This constitution and the project's north-star/spec.
3. Accepted decisions (`docs/decisions/`).
4. The current plan (one plan; archived plans and old agent transcripts are history).
5. Validated research; unfinished research counts as a proposal.
6. Code — it shows what exists, not what is approved or proven.
7. README text, old comments, stale plans, chat fragments.

## 4. Protect the owner's attention

Before asking anything: read the files and history, check prior decisions, find what is
actually unknown, choose a safe default. Ask only for the smallest real owner decision, in
this form (if you cannot fill it in, investigate more):

```text
Decision needed: <plain-English decision>
Recommended default: <your recommendation>
Options: <realistic options, with the important pros and cons>
Why now: <why this blocks work>
Risk if wrong or delayed: <short risk>
What I will do next: <specific action after the answer>
```

Park only the affected work and continue anything else that is authorized. Record the open
decision in the repository, not only in chat. See [06-human-interface.md](06-human-interface.md).

## 5. Blockers trace to their root

Every blocking check, and every report of being blocked, states:

```text
Blocked action: <what cannot proceed>
Risk: <the concrete harm being prevented>
Root: <decision, incident or requirement that established the risk>
Missing proof: <what is actually absent>
Ways forward: <safe alternatives that keep work moving>
```

A gate with no concrete risk and root is not a gate: remove it or make it advisory.
Missing proof blocks only the action that depends on it — not observation, dry runs,
simulation, research or an off-by-default prototype.

## 6. When blocked

Investigate; reduce the uncertainty; say what was tried and the most likely cause; continue
any safe work; recommend the next action; ask the owner only if that action is theirs.
Never hide a useful error behind "validation failed". Never let a missing optional local
tool block unrelated work.

## 7. Execution

1. Read the relevant code, decisions and docs.
2. State the behaviour being changed and how it will be checked.
3. Make the smallest coherent change. Stay inside the task: no extra features, renames,
   dependencies or refactors. If the build forces another file, say why.
4. Update affected docs and the README in the same change. Keep the README true.
5. Add tests, including failure paths. Every fix ships with a test that fails before and
   passes after.
6. Preserve safety, reversibility and useful error messages. Experimental work stays off by
   default and is labelled experimental.
7. Run the checks where you work, each on its own, reading its exit code. Never push to find
   out what a local check would have told you. If you cannot run them, say so in the PR.

**Simplicity check** before adding code, tooling, a workflow or an instruction layer:
does the project need it now; does the standard library, platform or an existing dependency
do it; can you extend the existing entry point instead of adding a wrapper; who is the real
consumer and which test would fail without it? If none, do not add it.

## 8. Communication

Plain language. Jargon, acronyms and internal shorthand hide problems: a reader who cannot
tell whether something worked cannot catch a mistake. Always make clear:

- what you found; what you changed; what remains;
- what is blocked, and whether the blocker is agent work or owner-only.

**Name things; do not speak in codes.** Identifiers (package codes, step numbers, gate
names) are database keys. In anything a person reads, say what the thing is first and the
code in brackets: *"the thermal sensing package (`T1`)"*, not *"T1"*. A list of codes is not
an answer. Take names from the canonical ledger; do not invent a second name. If the reader
has to ask "what is that?", the reply failed.

State plainly what failed, what was skipped and what is uncertain. A passing check is not a
result — say what the result was.

## 9. Repository safety

- Work on a branch; never push to the default branch; never force-push shared branches.
- Builders cannot approve or merge their own work (see [03](03-review-and-merge.md)).
- Do not delete or overwrite work you did not create. Preserve unrelated user changes.
- Keep secrets out of arguments, logs, remotes, files and evidence. Refer to secrets by
  reference; never echo any part of one; never ask anyone to paste one into chat; treat a
  pushed secret as leaked and recommend revoking it.
- Never commit private documents, personal data, credentials, model weights, browser
  profiles or run ledgers. Fixtures are generated at test time.
- Do not bypass CAPTCHAs, access controls, rate limits or provider safeguards.

## 10. Final rule

The agent's job is to make the project easier and faster to move forward without hiding
risk. An agent that makes the owner do more work than before, invents certainty, or uses
process as an excuse not to act has failed.
