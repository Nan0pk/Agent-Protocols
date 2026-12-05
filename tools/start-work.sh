#!/usr/bin/env bash
# Start a work session on a clean branch without mutating the default branch.
#
# Origin: Rush Linux (tools/start-work.sh), generalised.
#
#   bash tools/start-work.sh "short task description"
#
# Quick checks: the command in $CHECKS_QUICK_CMD, else `bash tools/checks.sh --quick`
# when that file exists, else none (said plainly). Full checks run at finish time.

set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

TASK="${*:-}"
if [[ -z "$TASK" ]]; then
    echo 'Usage: bash tools/start-work.sh "short task description"' >&2
    exit 2
fi

echo "Start work: $TASK"

if [[ -n "$(git status --porcelain)" ]]; then
    echo
    echo "BLOCKED: the checkout already contains uncommitted work."
    echo "Risk: starting a second task could mix with or overwrite someone else's work."
    echo "Root: one task per branch; never overwrite work you did not create."
    echo "Ways forward: continue the existing work, commit it on its branch, or use a clean checkout."
    git status --short
    exit 1
fi

BRANCH="$(git branch --show-current)"
DEFAULT_BRANCH="${DEFAULT_BRANCH:-main}"
if [[ -z "$BRANCH" || "$BRANCH" == "$DEFAULT_BRANCH" || "$BRANCH" == "main" || "$BRANCH" == "master" ]]; then
    SLUG="$(printf '%s' "$TASK" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/^-//; s/-$//' | cut -c1-48)"
    BRANCH="work/$(date -u +%Y%m%d)-${SLUG:-task}"
    git switch -c "$BRANCH"
fi

echo "Branch: $BRANCH"
echo "Base: $(git rev-parse HEAD)"
echo

if [[ -n "${CHECKS_QUICK_CMD:-}" ]]; then
    echo "Quick checks: $CHECKS_QUICK_CMD"
    bash -c "$CHECKS_QUICK_CMD"
elif [[ -f tools/checks.sh ]]; then
    echo "Quick checks: bash tools/checks.sh --quick"
    bash tools/checks.sh --quick
else
    echo "Quick checks: none configured (set CHECKS_QUICK_CMD or add tools/checks.sh)."
fi

echo
echo "Ready. Make the smallest coherent change, then run:"
echo "  bash tools/finish-work.sh --dry-run"
