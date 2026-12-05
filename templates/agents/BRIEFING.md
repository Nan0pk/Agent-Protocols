<!-- Template (from local-ai-relay .agents/*/BRIEFING.md). A worker's standing brief,
kept in its working folder and updated as it goes, so a successor can pick up cold.
Sections marked (fixed) are set by whoever spawned the worker and are not edited by it. -->

# BRIEFING — <worker name>, <UTC timestamp>

## Mission (fixed)
<One sentence.>

## Identity (fixed)
- Role: <builder | reviewer | auditor | coordinator>
- Parent: <who spawned this worker, how to reach it>
- Scope: <files/paths this worker may change; everything else is read-only>

## Constraints (fixed)
- <e.g. audit-only: do not modify implementation code>
- <e.g. no network>
- <e.g. never reuse a sub-agent after it has delivered its handoff>

## Work items
1. <item> — <pending | in progress | done | blocked>

## Decisions made
- <decision> — <reason>

## Team (coordinators only)
| Worker | Role | Work item | Status |
|---|---|---|---|

## Succession
- Spawn/turn budget: <used> / <limit> — at the limit, write handoff.md, start a successor
  with this brief, and stop.
- Successor: <not yet / who>

## Findings so far (auditors)
- Hypotheses tested: <H1: … → confirmed/rejected, how>
- Untested angles: <what could not be checked and why>
