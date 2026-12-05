# Standin

Browser automation and credential-vault MCP server, packaged as a Claude plugin marketplace
(Node, ES modules). Code lives in `standin/server/`. MIT.
Rules: no `AGENTS.md`; follow [the handoff rules](../README.md#3-do-the-task) and
`.jules/sentinel.md` (security lessons). Observed at `98ffee8` on 2026-12-05.

## Set up and check

```bash
cd standin/standin/server && npm ci && npm test
```

Node 22+. `npm ci` runs `playwright install chromium || true` (a download failure is
tolerated). Baseline: 29 tests, all pass.

## F2 — add CI (none exists)

Nothing tests pull requests today; three PRs sit untested. Add `.github/workflows/ci.yml`:
`pull_request` and `push` to `main`; `permissions: contents: read`; concurrency with
`cancel-in-progress: true`; `actions/checkout` and `actions/setup-node` pinned to full commit
SHAs with a version comment; `persist-credentials: false`; Node 22; `npm ci` and `npm test`
in `standin/server`; `npm audit --omit=dev --audit-level=high`. Use
[the kit's own workflow](../../.github/workflows/ci.yml) as the pattern. Add
`.github/dependabot.yml` for `github-actions` and `npm` (directory `/standin/server`).
Done when the trust audit passes and `main` is green.

## F3 — production dependency advisories

`npm audit --omit=dev` on 2026-12-05: **critical** `cross-spawn` (command and argument injection
on Windows), **high** `zod` (memory exhaustion; reached through `@browserbasehq/stagehand`),
moderate `@hono/node-server`. Every one has a non-breaking fix: `npm audit fix`, then
`npm test`. If a fix needs a major bump, say so in the PR and test the affected tool by hand.

## F4 — the three automated PRs (after F2, so they get CI)

All three come from Jules. Their tests pass on top of `main` (checked 2026-12-05).

- **#24 "SSRF" guard** in `http_request` (`src/mcp.mjs`): allows only `http:` and `https:`.
  Correct and cheap, but the description overclaims: Node's `fetch` already refuses `file:`
  ("not implemented"), so there was no local-file read; `data:` was reachable but harmless.
  The real remaining risk, requests to `localhost`, `169.254.169.254` or LAN addresses, is
  not addressed (owner decision, HUMAN.md 1). Also fix the invented date (`2023-10-25`) in its
  `.jules/sentinel.md` entry. Then merge.
- **#22 and #23** rewrite the same TOTP base32 decoder in `src/vault.mjs`. Both are correct:
  RFC 6238 test vectors pass and both match `main` on 3,000 random secrets. Keep **#22**
  (smaller, typed array); close **#23** as a duplicate. Their speed claims ("~60%", "~2x")
  were not measured: remove them or measure them. The `.jules/bolt.md` dates are invented too.
- **Add the test that would have made this review unnecessary**: RFC 6238 SHA-1 vectors
  (secret `GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ`, 8 digits, 30 s: T=59 → `94287082`,
  T=1111111109 → `07081804`, T=1234567890 → `89005924`, T=2000000000 → `69279037`,
  T=20000000000 → `65353130`). `totp()` reads `Date.now()`; stub it in the test.

## Housekeeping

- 21 merged branches to delete (HOUSEKEEPING.md A).
- README says "No license was included in the backup" but `LICENSE` (MIT) exists: say the MIT
  licence was added after recovery.
- Suggested repository description: "Claude plugin and MCP server for browser automation with
  a local credential vault, so agents can sign in without seeing secrets."
