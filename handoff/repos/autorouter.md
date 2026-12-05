# AutoRouter

Methodology and toolkit for quota-aware, capability-tiered model routing in AI coding
harnesses (Python standard library, JSON schemas, Hermes and OpenCode integrations). MIT.
**Read `AGENTS.md` first.** Observed at `db8c1de` on 2026-12-05: CI green, no open issues
or PRs.

## Set up and check

```bash
cd autorouter && bash scripts/check.sh
```

Passes locally ("OK: all checks passed"). It writes `scored.json`, `my-router.json` and
`generic.json` in the repository root; all three are in `.gitignore`. CI also validates
`scored.json` against the schema with `jsonschema`.

## C1 — CI trust boundary

4 findings in `.github/workflows/ci.yml`: `actions/checkout@v4` and `actions/setup-python@v5`
not pinned to commit SHAs, checkout keeps credentials, no PR cancellation. Pin both (full SHA
with a `# vX.Y.Z` comment), add `persist-credentials: false`, a `concurrency` group with
`cancel-in-progress: true`, `permissions: contents: read` if missing, and
`.github/dependabot.yml` for `github-actions`.

## Housekeeping

3 merged `codex/*` branches to delete (HOUSEKEEPING.md A). Suggested repository description:
"Quota-aware, capability-tiered model routing for AI coding harnesses: a complexity gate,
evidence-backed model scoring, and harness integrations."

The complexity gate also lives in `Agent-Protocols/tools/complexity_gate/` (MIT notice kept).
If AutoRouter's rules change, port the change there and re-run its calibration.
