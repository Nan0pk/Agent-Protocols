# 05 — Research, decisions and keeping ideas

From Rush-linux (`AGENTS.md` §6–7, `docs/project-workflow.md`, `docs/agent-decisions/`),
PostHumanOS (ADR 0001 "no dismissal", `AGENTS.md`), Archiv (`docs/plan/DECISIONS.md`) and
VigilanTune (`docs/PLAN.md` "What the owner is building").

## Choose the smallest honest path

Not every change needs every stage. Use the smallest path that covers the real risk.

| Change | Path |
|---|---|
| Typo or wording | understand → edit → doc check |
| Reproducible bug | understand → reproduce → fix → test → PR |
| New internal code, no new policy | understand → plan → implement → tests → PR |
| New project direction | intent → research → accepted decision → plan |
| Risky write to hardware or hard-to-undo state | research → accepted safety decision → dry-run prototype → real evidence → allow-list → rollout |
| Release or milestone claim | implementation → independent evidence → owner approval |

Research is for a genuine unknown or an expensive wrong answer, not ceremony. Do not start
with tickets or code when the direction is unclear; do not keep researching once the
decision is clear enough for a safe experiment.

## Recover the owner's intent before strategy

For strategy work: recover intent from history, research, decisions and files; name the
real tension; compare viable directions and what each preserves and sacrifices; recommend
one; only then turn it into work. A strategy answer that mostly asks the owner to make
lists or pick packages has failed.

A useful opening section for any plan (VigilanTune): **"What the owner is building"** —
read from every file, the full history and the first commit, written as a few bullets the
agents serve when a task leaves room for judgement.

Agents may recommend direction. They may not silently rewrite the north-star or mark their
recommendation as owner-approved.

## Where ideas live

| Kind | Place |
|---|---|
| Raw ideas still to sort | `docs/inbox/` (excluded from agent context until sorted) |
| Investigations, sources, experiments | `docs/research/` |
| Project direction | `docs/strategy/` |
| Choices that constrain future work | `docs/decisions/` |
| Executable work | `docs/plans/` |
| Proof | an evidence directory |

Important ideas must not be buried in chat, PR comments or vague TODOs.

## Research documents

Every research document separates: **sourced facts**, **measurements we made**,
**assumptions**, **proposals**, **open questions**. "Documented upstream" and "tested on our
hardware" are different claims. Each document has a state: Question → Investigating →
Candidate → Validated / Rejected / Superseded. Cite prior work or mark a claim as an open
gap.

## Decompose, don't dismiss

Do not delete an ambitious idea because it is hard. Separate metaphor, hypothesis,
principle, mechanism, implementation claim and evidence. Break the claim into mechanisms,
dependencies, constraints, evidence requirements, failure modes and testable steps. For
engineering proposals define success metrics, kill criteria and pivot rules.

When parking an idea, record: the idea; why it matters; why it is not actionable yet; what
would make it actionable; the next agent action. Classify, don't delete.

## Decisions

- One file per decision; short index in `DECISIONS.md`. Read it before proposing an
  alternative; do not re-litigate settled decisions.
- A decision records the option chosen after research, its reason and its consequences —
  it is not a research note. Template: [`templates/docs/DECISIONS.md`](../templates/docs/DECISIONS.md).
- Unresolved owner decisions are recorded in the repository with what is blocked, what can
  continue, the recommendation and alternatives (see [01](01-constitution.md) §4).

## Agent decision log

Commit authorship ("Claude", "Codex") is not an audit trail. For significant agent-authored
changes — new or amended decisions, public interfaces, security-relevant changes, anything
that resolves a contradiction or marks a milestone — add a short entry: date, agent, owner
sign-off (or "pending"), the request in a sentence, decisions with one-line reasons, files
touched, follow-ups. Template: [`templates/docs/agent-decision.md`](../templates/docs/agent-decision.md).

## Recurring zoom-out

Rush-linux schedules a "strategic reassessment": weekly, or after every N merges, a
workflow writes a dated snapshot with collected metrics; judgement is left to a person or
agent in a follow-up PR. The point is to catch drift between the plan and reality before it
compounds.
