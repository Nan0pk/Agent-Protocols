# local-ai-relay

Local dashboard that exposes AI web chats and local models as an OpenAI-compatible endpoint
(TypeScript, Node 22+, Fastify). Apache-2.0. **Read `AGENTS.md` first** (one source of truth,
deliverable format with branch, full SHA, PR URL and checks). Observed at `26bf4ab` on
2026-12-05. The last CI run on `main` was 2026-08-03 (green); nothing has been pushed since.

## Set up and check (the CI steps, in order)

```bash
cd local-ai-relay && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci
```

```bash
npm audit --omit=dev --audit-level=high && npm run typecheck && npm test && npm run test:e2e && npm run build && npm run test:delivery && node scripts/validate-release.mjs
```

On 2026-12-05 locally: typecheck, unit tests (384 pass, 10 skipped), e2e (62 pass), build
and delivery tests all pass. **`npm audit` fails**, so the next CI run on any PR goes red.

## F1 — production dependency advisories

11 advisories in production dependencies: **critical** `cross-spawn` (command injection on
Windows) and `proxy-addr` (IP spoofing through IPv4-mapped IPv6 trust subnets); **high**
`@modelcontextprotocol/sdk` (direct), `fastify` (direct; schema-validation bypass and
`X-Forwarded-*` spoofing under `trustProxy`), `body-parser`, `fast-uri`, `zod`; moderate
`hono`, `@hono/node-server`, `ip-address`, `qs`. All report a non-breaking fix:
`npm audit fix`, then the full check list above. The relay is a local server that handles
sign-in sessions, so the `fastify` and `proxy-addr` items matter even on localhost: confirm
whether `trustProxy` is enabled, and say so in the PR.

## C2 — CI trust boundary

`audit_ci_trust.py` findings: 3 `actions/checkout` steps without `persist-credentials: false`,
no PR cancellation. Actions are already pinned. Add a `concurrency` group with
`cancel-in-progress: true` for pull requests, set `persist-credentials: false`, add
`.github/dependabot.yml` (`github-actions` and `npm`). Keep the Windows and PowerShell jobs.

## Housekeeping

11 merged branches to delete; 2 to decide (HOUSEKEEPING.md A, B). Release status
"Candidate v0.1.0" since July is an owner decision (HUMAN.md 5).
