<!-- Copy to .github/pull_request_template.md. Fill in honestly; delete sections that do not apply. -->

## Outcome

What changed, why it matters, and what a user or developer can now do.

## Effects

- Reads:
- Writes:
- Must not change:
- Network use:

## Risk

The affected boundary and the concrete failure this change could cause
(`low` docs/refactor · `medium` runtime behaviour · `high` security, privileged writes,
data, release claims).

## Evidence

- How it was verified (each command and its actual result):
- Test that enters through the real entry point (when behaviour changed):
- What was **not** verified, and why:
- Remaining gap against the definition of done, if any:

## Checklist

- [ ] Checks run locally, each on its own, exit codes read.
- [ ] Tests cover failure as well as success.
- [ ] README and docs match the change.
- [ ] No private documents, personal data, credentials, model files or sensitive logs.
- [ ] Completion is not self-certified (`candidate`, not `completed`, for planned packages).

## Review

A separate reviewer records a verdict (`MERGE` / `FIX FIRST`) against the exact head and
base SHAs. The builder does not approve or merge this PR.

## Agent coordination

Delete only when no autonomous or concurrent worker is involved.

- Canonical work:
- Claim issue:
- Builder/session:
- Overlapping work checked:
- Coordination state:

When the head is ready, post the `Agent handoff v1` block as a top-level comment. Do not put
a guessed or stale SHA here.
