# 07 — CI trust boundary and public-repository policy

From Archiv (`docs/github-governance.md`, `docs/public-repository-policy.md`,
`scripts/audit_ci_trust.py`) and Rush-linux (Dragnet L-008, L-009). Enforced by
[`tools/audit_ci_trust.py`](../tools/audit_ci_trust.py). Incidents: LESSONS E4, B5, A9, F1, F2.

## Rules every workflow follows

- No `pull_request_target` in a workflow that runs repository code.
- An explicit `permissions:` block; pull-request workflows read-only.
- Pull-request workflows reference no repository secrets.
- Every external action is pinned to a full 40-character commit SHA (tag in a comment).
- `actions/checkout` sets `persist-credentials: false`.
- Pull-request workflows cancel superseded runs (`concurrency` with `cancel-in-progress: true`).
- Self-hosted runners only in manual (`workflow_dispatch`) workflows with no PR trigger.
  Fork PRs never run on personal machines.
- Jobs that need write access (CodeQL's `security-events: write`, release publishing) run
  only on trusted events: the default branch, schedules, manual runs.
- Pass `${{ }}` values into scripts through `env:`, not inline in script text.

```bash
python tools/audit_ci_trust.py --root .        # exit 1 with a JSON list of violations
```

The auditor is a lexical scan: it can be fooled by unusual YAML and it does not fix
anything. Pair it with the repository settings below.

## Repository settings checklist (owner UI)

Settings that live outside the repository and need the owner (record when verified, and how):

- **Pull requests:** squash merge only; delete head branches after merge.
- **Rules for the default branch:** require a PR; require the named status check(s); block
  force pushes and deletion; require conversation resolution; zero required approvals if a
  solo maintainer must still be able to merge; admin bypass for emergencies only.
- **Actions:** default workflow token read-only; Actions may not approve PRs; allow only
  GitHub-owned and reviewed actions; require full-SHA pinning where offered.
- **Security:** private vulnerability reporting; dependency graph, Dependabot alerts and
  updates; secret scanning and push protection; dependency review on PRs.

Renaming or moving a required check is one change in two places — the workflow and the
ruleset. Update the ruleset first (or keep the old job) so the gate is never silently
advisory.

## Labels and boards are coordination, not proof

Plain-language labels (`bug`, `security`, `documentation`, `feature`, `blocked`,
`needs evidence`, `release`) and a simple board (Backlog, Ready, In progress, Blocked, Done)
help people coordinate. They never prove technical completion.

## Public-repository data policy

**Allowed:** source code, public docs, generated synthetic fixtures, public-domain or
redistributable samples, redacted benchmark summaries, machine evidence with no private
prompts, credentials or source documents.

**Forbidden:** personal or organisational documents, credentials and tokens, local model
files, production databases, user archives and run ledgers, proprietary test corpora,
browser profiles and cookies, unredacted logs containing paths, prompts or document text.

Heavy or private testing (local models, desktop apps, hardware, strict offline) runs in
manual or trusted-branch workflows; results are published only after redaction.

Evidence is checked on a fresh checkout (CI), because an unscoped ignore rule (`*.log`) can
make evidence silently un-committable.

## Incident rule

If a workflow unexpectedly receives a secret, a write token or a self-hosted runner on
untrusted code: disable the workflow first; keep the run URL and logs; rotate exposed
credentials; reopen the hardening work. Deleting logs is not remediation.

## Shell inside workflows

- Under `set -e`, use `if …; then …; fi`, not `[ … ] && …` (a false test exits the step).
- Keep heredoc bodies indented inside `run: |` blocks, or move scripts to files.
- Use `set -euo pipefail`; never let `| tail` or `| head` decide a check's exit status.
