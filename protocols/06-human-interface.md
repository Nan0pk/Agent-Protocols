# 06 — When automation asks a human

From Rush-linux `docs/automation-human-interface.md`, `AGENTS.md` §4 and ADR 0028, and
Standin's `credential-plumbing` skill. Incident: LESSONS C3.

## Infer maximally, prompt minimally

The default is to decide from observable state — the repository, the failing test, the
evidence, CI — not to ask. Asking costs the owner's attention and hands the decision to the
person with *less* context. "Should I retry the test?" is a question the agent should have
answered by reading the output and retrying with a fix.

The opposite failure is just as bad: an agent that does not ask when a human-only action is
needed will hang, or take a destructive shortcut to avoid hanging.

## Human-only actions

Only these need a person. An action that does not clearly fall here may be inferred.

| Category | Examples |
|---|---|
| **Physical** | plugging in, rebooting real hardware, pressing a key on a device, reading a screen the agent cannot see |
| **Secrets** | entering a password, a 2FA code from a device, a hardware key, a CAPTCHA |
| **Money** | payments, plan upgrades, spending above an agreed cap |
| **Destructive** | deleting data or accounts, force-pushing shared history, resetting passwords, irreversible migrations |
| **Final approval** | release declarations, marking evidence verified, trusting new hardware, new project direction |

For secrets: check what is already available first (existing logins, a vault, a document
the user pointed to); then ask for exactly one thing, through a channel that keeps the value
out of the model's context. Never ask for a secret in chat.

## Physical prompts wait for detectable state

Where possible, a physical prompt waits until the system can *detect* that the step
happened (a device appears, a boot completes) rather than trusting "done" typed by a person.

## The question format

```text
Decision needed: <plain-English decision>
Recommended default: <recommendation>
Options: <realistic options with important pros/cons>
Why now: <what is blocked>
Risk if wrong or delayed: <short risk>
What I will do next: <specific action>
```

Ask once, with everything needed to answer. The owner should not need to read code or
decode internal names to understand the choice. Continue all other authorised work while
waiting.

## Log every prompt

Every prompt is logged, append-only (session-local, not committed; attach to a PR when it
is evidence that a boundary was respected):

```json
{
  "ts": "2026-07-04T09:14:22Z",
  "kind": "destructive",
  "action": "git push --force-with-lease origin docs/example",
  "reason": "Rebase dropped 2 commits; CI on the dropped commits was red.",
  "default": "wait",
  "outcome": "human-confirmed",
  "outcome_ts": "2026-07-04T09:15:01Z"
}
```

- `reason` references specific observable state — "need human input" is not a reason.
- `default` is one of `wait`, `proceed`, `skip`, `ask`, `abort`. For destructive and money
  actions it is `wait` or `ask`, never `proceed`.
- `outcome` is one of `human-confirmed`, `human-declined`, `human-edited`, `default-wait`,
  `default-proceed`, `default-skip`, `default-abort`, `detected`, with a timestamp.

## Do not re-ask

Authorisation already given covers its implementation. Do not turn one approval into a
prompt per PR. A stale confirmation does not cover a new destructive action.
