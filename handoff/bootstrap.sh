#!/usr/bin/env bash
# Set up (or check) a workspace holding every Nan0pk repository next to Agent-Protocols,
# plus the tools the handoff checks use. Safe to run again: it never discards local work.
#
# Usage: bash Agent-Protocols/handoff/bootstrap.sh [--verify] [--no-tools] [--workspace DIR]
#   (default)    clone missing repositories, fast-forward clean default branches,
#                install missing Python check tools, then report.
#   --verify     change nothing; exit 1 if anything the handoff needs is missing.
#   --no-tools   skip the tool checks and installs (repositories only).
#
# Environment (mainly for tests and partial work):
#   WORKSPACE          folder that holds the checkouts (default: parent of Agent-Protocols)
#   HANDOFF_REPOS      space-separated subset of repositories to handle
#   HANDOFF_GIT_BASE   where to clone from (default: https://github.com/Nan0pk)

set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
WORKSPACE="${WORKSPACE:-$(cd "$HERE/../.." && pwd)}"
GIT_BASE="${HANDOFF_GIT_BASE:-https://github.com/Nan0pk}"
read -r -a REPOS <<< "${HANDOFF_REPOS:-aiup archiv autorouter local-ai-relay model-hierarchy posthumanos rush-linux standin vigilantune}"
VERIFY=false
TOOLS=true

while [[ $# -gt 0 ]]; do
    case "$1" in
        --verify) VERIFY=true; shift ;;
        --no-tools) TOOLS=false; shift ;;
        --workspace) WORKSPACE="$2"; shift 2 ;;
        -h|--help) sed -n '2,16p' "$0"; exit 0 ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
done

PROBLEMS=0
problem() { echo "  PROBLEM: $*"; PROBLEMS=$((PROBLEMS + 1)); }
note() { echo "  note: $*"; }

# Find a checkout by exact name, then case-insensitively (GitHub names are mixed case).
find_repo_dir() {
    local name="$1" found
    if [[ -d "$WORKSPACE/$name/.git" ]]; then
        echo "$WORKSPACE/$name"; return 0
    fi
    found="$(find "$WORKSPACE" -maxdepth 1 -mindepth 1 -type d -iname "$name" 2>/dev/null | head -n 1)"
    if [[ -n "$found" && -d "$found/.git" ]]; then
        echo "$found"; return 0
    fi
    return 1
}

echo "Workspace: $WORKSPACE"
mkdir -p "$WORKSPACE" || { echo "fatal: cannot create $WORKSPACE" >&2; exit 1; }

echo
echo "== Repositories"
for repo in "${REPOS[@]}"; do
    dir="$(find_repo_dir "$repo")" || dir=""
    if [[ -z "$dir" ]]; then
        if $VERIFY; then
            problem "$repo: no checkout in $WORKSPACE"
            continue
        fi
        echo "- $repo: cloning (full history, file contents fetched on demand)"
        # Full history matters: Rush-linux validators read old commits, and a shallow
        # clone makes them fail for reasons that are not real (LESSONS F4).
        if ! (cd "$WORKSPACE" && git clone -q --filter=blob:none "$GIT_BASE/$repo.git" "$repo" 2>&1); then
            if ! (cd "$WORKSPACE" && git clone -q "$GIT_BASE/$repo.git" "$repo" 2>&1); then
                problem "$repo: clone from $GIT_BASE/$repo.git failed"
                continue
            fi
        fi
        dir="$WORKSPACE/$repo"
    fi
    if [[ "$dir" != "$WORKSPACE/$repo" && ! -e "$WORKSPACE/$repo" ]]; then
        if $VERIFY; then
            problem "$repo: found as $(basename "$dir"); the queue expects $WORKSPACE/$repo (run without --verify to add a link)"
        else
            ln -s "$(basename "$dir")" "$WORKSPACE/$repo" && note "$repo: linked $repo -> $(basename "$dir")"
        fi
    fi

    $VERIFY || git -C "$dir" fetch -q --prune origin 2>/dev/null || note "$repo: fetch failed; using what is on disk"
    default="$(git -C "$dir" symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#^origin/##')"
    default="${default:-main}"
    branch="$(git -C "$dir" rev-parse --abbrev-ref HEAD 2>/dev/null)"
    dirty="$(git -C "$dir" status --porcelain 2>/dev/null | head -n 1)"
    if ! $VERIFY && [[ "$branch" == "$default" && -z "$dirty" ]]; then
        git -C "$dir" merge -q --ff-only "origin/$default" 2>/dev/null || note "$repo: $default cannot fast-forward; left as is"
    fi
    head="$(git -C "$dir" rev-parse --short HEAD 2>/dev/null)"
    behind="$(git -C "$dir" rev-list --count "HEAD..origin/$default" 2>/dev/null || echo "?")"
    state="clean"; [[ -n "$dirty" ]] && state="has local changes"
    echo "- $repo: $dir on $branch at $head ($state; $behind behind origin/$default)"
    if [[ "$(git -C "$dir" rev-parse --is-shallow-repository 2>/dev/null)" == "true" ]]; then
        if [[ "$repo" == "rush-linux" ]]; then
            problem "rush-linux is a shallow clone; its checks need full history. Re-clone: git clone --filter=blob:none $GIT_BASE/rush-linux.git"
        else
            note "$repo is a shallow clone; branch clean-up needs full history (git fetch --unshallow)"
        fi
    fi
done

need_tool() {
    local tool="$1" why="$2" required="$3"
    if command -v "$tool" >/dev/null 2>&1; then
        echo "- $tool: $("$tool" --version 2>&1 | head -n 1)"
    elif [[ "$required" == "required" ]]; then
        problem "$tool missing ($why)"
    else
        note "$tool missing ($why) — optional"
    fi
}

has_repo() { [[ " ${REPOS[*]} " == *" $1 "* ]]; }

if $TOOLS; then
    echo
    echo "== Tools"
    if ! $VERIFY; then
        missing=()
        for tool in pytest ruff shellcheck pip-audit; do
            command -v "$tool" >/dev/null 2>&1 || missing+=("$tool")
        done
        if [[ ${#missing[@]} -gt 0 ]]; then
            pkgs=()
            for tool in "${missing[@]}"; do
                case "$tool" in shellcheck) pkgs+=(shellcheck-py) ;; *) pkgs+=("$tool") ;; esac
            done
            echo "- installing ${pkgs[*]}"
            python3 -m pip install --quiet "${pkgs[@]}" 2>/dev/null \
                || python3 -m pip install --quiet --user "${pkgs[@]}" 2>/dev/null \
                || note "pip install failed; install ${pkgs[*]} yourself (a virtual environment works)"
        fi
    fi
    need_tool git "everything" required
    need_tool python3 "tools and Python repositories (3.12 or newer)" required
    python3 -c 'import sys; sys.exit(sys.version_info < (3, 12))' || problem "python3 is older than 3.12"
    need_tool pytest "Agent-Protocols and Python repositories" required
    need_tool ruff "lint checks" required
    need_tool shellcheck "shell checks (AIup, Rush-linux)" required
    need_tool pip-audit "Python dependency audits" optional
    if has_repo standin || has_repo local-ai-relay || has_repo model-hierarchy; then
        need_tool node "Standin, local-ai-relay, model-hierarchy (22 or newer)" required
        need_tool npm "Node dependency installs and audits" required
        if command -v node >/dev/null 2>&1; then
            node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 22 ? 1 : 0)' || problem "node is older than 22"
        fi
    fi
    if has_repo rush-linux; then
        need_tool cargo "Rush-linux Rust workspace" required
    fi
    need_tool gh "GitHub checks and pull requests (handoff/check.py falls back to the REST API)" optional
    need_tool pwsh "PowerShell entry points (AIup, local-ai-relay, Rush-linux); CI covers them" optional
    if has_repo vigilantune; then
        note "VigilanTune builds only on Windows (MSVC, CMake, vcpkg): use its GitHub Actions Windows job"
    fi
fi

echo
if [[ $PROBLEMS -gt 0 ]]; then
    echo "NOT READY: $PROBLEMS problem(s) above."
    exit 1
fi
echo "READY. Next: cd \"$WORKSPACE\" && python3 Agent-Protocols/tools/plan_status.py --root . --queue Agent-Protocols/handoff/queue.json"
