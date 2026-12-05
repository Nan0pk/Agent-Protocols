<!-- Template (from local-ai-relay .agents/*/handoff.md). The report a worker returns to
its coordinator, or leaves for its successor. Facts first; no claim without its command. -->

# Handoff report — <worker/session>, <UTC timestamp>

## 1. Observation
What was run and what it actually printed.

```text
$ <command>
<literal output, trimmed only with an explicit "[… N lines …]" marker>
exit code: <n>
```

## 2. Logic chain
Why the observations support the conclusion, step by step.

## 3. Caveats
What was not run, could not be checked, or might be wrong. "None" only if truly none.

## 4. Conclusion
One or two sentences. Done / partial / blocked — and what exactly.

## 5. How to re-verify
The commands someone else runs to reproduce the conclusion.

## 6. State for the next worker
- Branch / PR: <name, URL>
- Head / base: <full SHAs>
- Claim: <issue #, state>
- Next action: <exact next step>
