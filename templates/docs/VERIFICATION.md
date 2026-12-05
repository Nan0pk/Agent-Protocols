# Verification report

<!-- Template (from Rush-linux docs/templates/VERIFICATION.md). Written by a verifier who
did not build the change. Check cold; do not repair. A criterion is PASS only with the
literal command and literal output. -->

| Field | Value |
|---|---|
| Target PR | #<number> |
| Work item | <name (code)> |
| Head SHA | `<full SHA>` |
| Base SHA | `<full SHA>` |
| Verifier | <agent/session or person> |
| Date | <YYYY-MM-DD> |

## Environment

- Host: <OS, version>
- Hardware profile: <CI runner / VM / physical machine model>
- Cannot run here: <criteria this environment cannot test, and why>

## Criteria

### 1. <Criterion name>

**Verdict:** PASS | FAIL | UNTESTABLE

```text
$ <literal command>
<literal output>
```

### 2. <Criterion name>

**Verdict:** PASS | FAIL | UNTESTABLE

```text
$ <literal command>
<literal output>
```

## Final verdict

- [ ] **REJECTED** — a criterion failed or the build failed.
- [ ] **APPROVED** — every testable criterion passed with evidence above.
- [ ] **PARTIAL** — tested what was possible; named criteria need a person or real hardware.
