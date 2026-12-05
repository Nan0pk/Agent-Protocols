# AIup

One command to update AI CLIs and desktop apps and clean caches (bash `bin/aiup`, PowerShell
`bin/aiup.ps1`, installers). `LICENSE` should be MIT (see H5). No `AGENTS.md`; follow
[the handoff rules](../README.md#3-do-the-task). Observed at `bc28e38` on 2026-12-05.

## Set up and check

```bash
cd aiup && bash tests/smoke.sh && shellcheck -S warning bin/aiup install.sh tests/smoke.sh
```

Smoke tests: 22 passed, 0 failed. They do not install or update anything for real.
`tests/smoke.ps1` covers Windows (needs `pwsh`).

## C6 — add CI (none exists)

Add `.github/workflows/ci.yml`: `pull_request` and `push` to `main`;
`permissions: contents: read`; concurrency with cancel-in-progress; actions pinned to SHAs;
`persist-credentials: false`. Jobs: Ubuntu runs `bash tests/smoke.sh` and shellcheck (the
runner image has it); macOS runs `bash tests/smoke.sh` (AIup supports it; check the README);
Windows runs `pwsh tests/smoke.ps1`. Add `.github/dependabot.yml` for `github-actions`. The
tests must never update real tools on the runner. If a test could, it is skipped in CI, and
the PR says which.

Fix the 4 shellcheck warnings in the same PR so CI starts green:

- `bin/aiup:2858` SC2115: `rm -rf "${npm_logs_dir}/"*`. The path always ends in `/_logs`, so
  the `/*` disaster cannot happen, but guard it anyway:
  `[[ -n "$npm_cache_dir" && -d "$npm_logs_dir" ]] && rm -rf "${npm_logs_dir:?}/"*`.
- `bin/aiup:934` and `:970` SC2024: `sudo -v </dev/tty >/dev/tty`. The redirect is
  deliberately the caller's terminal: add `# shellcheck disable=SC2024` with that reason.
- `bin/aiup:1720` SC2034: `card_type` is never used. Remove it.

## H5 — the licence file

`LICENSE` has 7 lines: it names MIT but omits the grant, so GitHub reports "NOASSERTION" and
users get no clear permission. Replace it with the full MIT text (copy `autorouter/LICENSE`,
same holder: Nan0pk). Done when GitHub reports MIT.

## Housekeeping

1 merged branch to delete. `VERSION="1.2.2"` lives in `bin/aiup`; self-update compares it
with `main`, so no tag is needed (HUMAN.md 5).
