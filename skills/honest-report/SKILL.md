---
name: honest-report
description: How to verify and report finished, partial or blocked work so the reader can trust it. Use before telling a user or coordinator that something is done, writing a PR description, or summarising test results.
---

# Report what is true, in plain words

## Before you report

- Run each check on its own and read its exit code. Never pipe a check into `head`/`tail`
  where its status matters (the pipe takes the last command's status and hides failures).
- Do not claim a test passed without running it. Do not claim a commit, branch or PR exists
  unless you can give its full SHA or URL.
- Match the claim to the evidence. Compiling, a mocked test, a login, a registered adapter
  or a green badge on another commit are each weaker than "works through the real entry
  point". CI and VMs cannot show physical effects.
- Never show a number you did not measure. Label in-sample results as in-sample. Unknown
  stays unknown.

## The report

Lead with the outcome, then:

```text
Done: <what works now, and how you know — command → result>
Partial: <what works with limits, and the limits>
Not verified: <what you could not run, and why>
Blocked: <action, risk, root, missing proof, ways forward — and whether it is yours or the owner's>
Assumed: <defaults you picked without asking>
Next: <the exact next action>
```

For hand-offs to another agent, add: branch, PR URL, full head and base SHAs.

## Words

- Plain English. No jargon or internal shorthand in place of saying what happened.
- Name things first, codes in brackets: "the thermal sensing package (`T1`)", not "T1".
  A list of codes is not an answer.
- A passing check is not a result — say what the result was.
- State failures, skips and uncertainty as plainly as successes. A truthful partial result
  beats a misleading success.

<!-- Sources: Archiv CLAUDE.md (language, "report a check only after reading its output"),
Rush-linux AGENTS.md §11–12 and ADR 0028, local-ai-relay AGENTS.md deliverable format. -->
