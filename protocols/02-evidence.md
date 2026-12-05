# 02 — Evidence and the definition of done

> **Models propose. Validators decide whether work succeeded.**
> And whatever is reported, it is reported in plain words.

From Archiv (`docs/definition-of-done.md`, `docs/execution-contract.md`, decision
"models propose, validators decide"), Rush-linux (Evidence Rule, Dragnet, package
completion contract, `docs/ai-interface-policy.md` §5), AutoRouter (`docs/enforcement.md`),
model-hierarchy and VigilanTune. The incidents behind each rule are in
[LESSONS.md](../LESSONS.md) section A.

## 1. What counts as evidence

Evidence is a committed path whose contents prove the claim: a test, a command transcript
(literal command, literal output, date, host), a measured report, a validator's
machine-readable result. Match the evidence to the claim.

These are **not** evidence: a green process exit, an installation, a model's statement, an
AI summary of a transcript, a PR comment pasting output, a checkbox, a label, a CI badge
for a different commit, a scaffold or template file.

An AI may summarise a transcript, draft a PR description that quotes it, or suggest which
transcript fits which criterion. It may not mark a criterion verified, replace a transcript
with a summary, or decide a transcript is "good enough". If the verifier disagrees with the
summary, the verifier wins.

## 2. Progress is derived, never declared

Do not keep progress as prose. Each unit of work declares an acceptance check; a tool runs
the checks and reports the first one not passing. A forgotten status line is then harmless,
and a regression in finished work moves the pointer backwards. See
[08-work-queue.md](08-work-queue.md) and `tools/plan_status.py`.

A "Status: done/complete/implemented" line in documentation must name its artefact in the
same paragraph. `tools/audit_status_claims.py` fails the build when it does not.

## 3. Definition of done

A capability is done only when:

- its purpose and contract are written down, with input and output shapes;
- allowed and forbidden effects (reads, writes, network) are explicit;
- synthetic fixtures exist (generated at test time, never private data);
- unit tests exist **and** at least one test enters through the real entry point (CLI,
  service, API) — a test that calls only the new module proves the module, not the feature;
- an independent validator exists and failure states are tested;
- offline behaviour is tested where claimed;
- CI keeps enough evidence to inspect the result outside the tool;
- user documentation is updated.

## 4. Completion contract (builder vs verifier)

1. A merged PR proves only that code merged.
2. A builder may move work to `candidate`, recording the real entry point, the integration
   test and the evidence paths. A builder may not mark its own work `completed`.
3. `completed` needs an independent verifier's committed receipt, satisfied dependencies,
   production-path integration and every acceptance item.
4. Partial work is useful; call it `candidate` or `merged_incomplete`. It never unlocks
   downstream dependencies.
5. Code that is only declared, hidden behind dead-code suppressions, duplicates accepted
   shared types, or is not called by the stated runtime path is incomplete.

The verifier checks cold and does not quietly repair. Use
[`templates/docs/VERIFICATION.md`](../templates/docs/VERIFICATION.md); each criterion is
`PASS`, `FAIL` or `UNTESTABLE`, with the literal transcript.

Independent verification is required for: completing a planned package; a release or
milestone claim; a physical-hardware safety or performance claim; a security-boundary
change; anything that can write firmware, boot, storage or other hard-to-recover state; any
result the builder cannot reproduce in the review environment. It is not required for
ordinary tests, formatting, docs or low-risk bug fixes.

## 5. Terminal states for any run

Every run ends in exactly one of: `succeeded`, `failed`, `cancelled`,
`waiting_for_approval`, `partially_produced_but_invalid`, `blocked_by_policy`.
A required artefact that does not exist can never produce `succeeded`. No executor, agent,
model or interface may override a failed validator.

Keep failure classes distinct (model, transport, capability, validation, cancellation,
policy). Retries must not shrink deadlines below what was measured to be necessary.

## 6. Capability declaration

Each capability (or plan step) declares:

```yaml
name:
purpose:
input_schema:
output_schema:
reads:
writes:
forbidden_paths:
network_policy:
timeout_policy:
evidence_produced:
validator:
```

## 7. Enforced, advisory or not implemented

Keep one page that says, per capability, whether it is **enforced** (code refuses the bad
case and a test proves it), **advisory** (instructions a model may ignore — an advisory
mechanism cannot fail) or **not implemented**. Test that the README agrees with that page.

## 8. Numbers

- Never show a number that was not measured. No hard-coded confidence values.
- Every number carries source, date, version and conditions. Missing data is never zero.
- A failed refresh keeps the last good data *with its old dates*, and says it failed.
- In-sample results are labelled in-sample.
- "Unknown" stays unknown: unknown billing is not free; unknown quota is not unlimited.

## 9. What CI and virtual machines cannot show

CI proves the code runs, not that it does what the description says, and not physical
effects. Hardware, power, display and device claims need a person-run transcript from the
real machine. Missing hardware evidence blocks the claim and automatic rollout only.

## 10. Recurring evidence sweep (optional)

Rush-linux runs a read-only sweep ("Dragnet") before closing any milestone: run every
validator, summarise evidence per milestone, write a dated report, exit non-zero unless
green. Each mistake found goes into an append-only lessons log as *mistake → root cause →
countermeasure → recurrence check*; anything automatable becomes a check. Template:
[`templates/docs/LESSONS.md`](../templates/docs/LESSONS.md).
