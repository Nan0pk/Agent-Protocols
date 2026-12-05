#!/usr/bin/env bash
# Validate the work, and with a commit message commit, push the branch and open a
# draft pull request. Never merges and never pushes the default branch.
#
# Origin: Rush Linux (tools/finish-work.sh), generalised.
#
#   bash tools/finish-work.sh --dry-run                    # checks only
#   bash tools/finish-work.sh "type: plain-English change" # checks, commit, push, draft PR
#
# Checks: the command in $CHECKS_CMD, else `bash tools/checks.sh` when that file
# exists. With neither, finishing is blocked: work is not finished unchecked.

set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

DRY_RUN=false
COMMIT_MSG=""
while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run|-n) DRY_RUN=true; shift ;;
        --) shift; COMMIT_MSG="$*"; break ;;
        *) COMMIT_MSG="${COMMIT_MSG:+$COMMIT_MSG }$1"; shift ;;
    esac
done

if [[ -z "$(git status --porcelain)" ]]; then
    echo "Nothing to finish: the working tree is clean."
    exit 0
fi

BRANCH="$(git branch --show-current)"
DEFAULT_BRANCH="${DEFAULT_BRANCH:-main}"
if [[ -z "$BRANCH" || "$BRANCH" == "$DEFAULT_BRANCH" || "$BRANCH" == "main" || "$BRANCH" == "master" ]]; then
    echo "BLOCKED: work cannot be finished directly on '${BRANCH:-detached HEAD}'."
    echo "Risk: unreviewed work could enter the protected project history."
    echo "Root: all changes reach the default branch through a reviewed pull request."
    echo "Ways forward: create a work branch (bash tools/start-work.sh \"...\"), keep these changes, rerun."
    exit 1
fi

# Refuse obvious secret files before anything is staged.
SECRETS="$(git status --porcelain --untracked-files=all | awk '{print $NF}' \
    | grep -E '(^|/)(\.env(\..*)?|id_(rsa|ed25519|ecdsa)|.*\.(pem|key|p12|pfx))$' \
    | grep -vE '\.env\.example$' || true)"
if [[ -n "$SECRETS" ]]; then
    echo "BLOCKED: changed files look like secrets:"
    printf '%s\n' "$SECRETS" | sed 's/^/  /'
    echo "Risk: a credential pushed to a remote must be treated as leaked."
    echo "Ways forward: add them to .gitignore, or rename if they are harmless examples."
    exit 1
fi

echo "Finish work on $BRANCH"
if [[ -n "${CHECKS_CMD:-}" ]]; then
    echo "Checks: $CHECKS_CMD"
    bash -c "$CHECKS_CMD"
elif [[ -f tools/checks.sh ]]; then
    echo "Checks: bash tools/checks.sh"
    bash tools/checks.sh
else
    echo "BLOCKED: no checks are configured."
    echo "Risk: unverified work would be presented as ready for review."
    echo "Ways forward: set CHECKS_CMD (e.g. CHECKS_CMD='pytest -q') or add tools/checks.sh."
    exit 1
fi

if $DRY_RUN; then
    echo
    echo "Checks passed. Dry run: nothing committed or pushed."
    exit 0
fi

if [[ -z "$COMMIT_MSG" ]]; then
    echo
    echo "Checks passed. Supply a commit message to publish the branch:"
    echo '  bash tools/finish-work.sh "type: plain-English change"'
    exit 0
fi

git add -A
git commit -m "$COMMIT_MSG"
git push -u origin "$BRANCH"

if command -v gh >/dev/null 2>&1 && gh pr create --draft --base "$DEFAULT_BRANCH" --head "$BRANCH" \
        --title "$COMMIT_MSG" \
        --body "Builder checks passed. Independent review is pending; the builder does not approve or merge its own work." 2>/dev/null; then
    :
else
    REMOTE="$(git remote get-url origin | sed -E 's#^git@([^:]+):#https://\1/#; s#\.git$##')"
    echo "Branch pushed. Open a draft PR (or one exists already):"
    echo "  $REMOTE/compare/$DEFAULT_BRANCH...$BRANCH?expand=1"
fi
echo "Next: obtain an independent review of this head; do not merge your own work."
