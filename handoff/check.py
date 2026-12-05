#!/usr/bin/env python3
"""Acceptance checks on GitHub state for the handoff queue.

Every handoff step is proven by a command, never by a status line (protocols/02-evidence.md).
Some steps are done only when something on GitHub changed: a pull request merged, an issue
closed, a stale branch deleted, the default branch green. This script checks those facts.

Exit 0 when the fact holds, 1 when it does not, 2 when GitHub could not be asked.

GitHub access, first that works: the `gh` CLI; else the REST API with GH_TOKEN or
GITHUB_TOKEN; else the REST API without a token (public repositories, low rate limit).

Usage (REPO is owner/name):
    check.py prs-closed REPO N [N ...]        # each PR is closed (merged or not)
    check.py pr-merged REPO N [N ...]         # each PR is merged
    check.py issue-closed REPO N [N ...]      # each issue is closed
    check.py main-green REPO [--workflow NAME ...]
        # latest completed run of each workflow on the default branch succeeded
    check.py branches-gone REPO BRANCH [BRANCH ...] [--or-open-pr]
        # each branch no longer exists (or, with --or-open-pr, has an open PR)
    check.py setting REPO KEY [VALUE]
        # repository field KEY (dotted, e.g. license.spdx_id) equals VALUE, or is non-empty
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any

Api = Callable[[str], tuple[int, Any]]


class GitHubUnavailable(RuntimeError):
    """GitHub could not be asked; the check proves nothing either way."""


def _gh_api(path: str) -> tuple[int, Any]:
    done = subprocess.run(["gh", "api", path], capture_output=True, text=True, check=False)
    if done.returncode == 0:
        return 200, json.loads(done.stdout or "null")
    if "HTTP 404" in done.stderr:
        return 404, None
    raise GitHubUnavailable(done.stderr.strip()[:300] or f"gh api exited {done.returncode}")


def _rest_api(path: str) -> tuple[int, Any]:
    request = urllib.request.Request(f"https://api.github.com/{path.lstrip('/')}")
    request.add_header("Accept", "application/vnd.github+json")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.loads(response.read().decode() or "null")
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return 404, None
        raise GitHubUnavailable(f"HTTP {error.code} for {path}") from error
    except urllib.error.URLError as error:
        raise GitHubUnavailable(str(error.reason)) from error


def default_api() -> Api:
    return _gh_api if shutil.which("gh") else _rest_api


def _get(api: Api, path: str) -> Any:
    status, body = api(path)
    if status == 404:
        raise GitHubUnavailable(f"not found: {path}")
    return body


def prs_closed(api: Api, repo: str, numbers: list[int]) -> list[str]:
    problems = []
    for number in numbers:
        pr = _get(api, f"repos/{repo}/pulls/{number}")
        if pr["state"] != "closed":
            problems.append(f"{repo}#{number} is still open: {pr['title']}")
    return problems


def pr_merged(api: Api, repo: str, numbers: list[int]) -> list[str]:
    problems = []
    for number in numbers:
        pr = _get(api, f"repos/{repo}/pulls/{number}")
        if not pr.get("merged_at"):
            problems.append(f"{repo}#{number} is not merged (state {pr['state']})")
    return problems


def issue_closed(api: Api, repo: str, numbers: list[int]) -> list[str]:
    problems = []
    for number in numbers:
        issue = _get(api, f"repos/{repo}/issues/{number}")
        if issue["state"] != "closed":
            problems.append(f"{repo}#{number} is still open: {issue['title']}")
    return problems


def main_green(api: Api, repo: str, workflows: list[str]) -> list[str]:
    default = _get(api, f"repos/{repo}")["default_branch"]
    branch = urllib.parse.quote(default, safe="")
    runs = _get(api, f"repos/{repo}/actions/runs?branch={branch}&status=completed&per_page=100")
    latest: dict[str, dict[str, Any]] = {}
    for run in runs.get("workflow_runs", []):
        if run.get("event") == "pull_request":
            continue
        name = run.get("name", "")
        if name not in latest or run["created_at"] > latest[name]["created_at"]:
            latest[name] = run
    names = workflows or sorted(latest)
    if not names:
        return [f"{repo}: no completed workflow runs on {default}"]
    problems = []
    for name in names:
        run = latest.get(name)
        if run is None:
            problems.append(f"{repo}: no completed run of {name!r} on {default}")
        elif run.get("conclusion") != "success":
            problems.append(
                f"{repo}: latest {name!r} on {default} is {run.get('conclusion')} ({run.get('html_url')})"
            )
    return problems


def branches_gone(api: Api, repo: str, branches: list[str], or_open_pr: bool) -> list[str]:
    owner = repo.split("/", 1)[0]
    problems = []
    for branch in branches:
        status, _ = api(f"repos/{repo}/branches/{urllib.parse.quote(branch, safe='')}")
        if status == 404:
            continue
        if or_open_pr:
            head = urllib.parse.quote(f"{owner}:{branch}", safe="")
            if _get(api, f"repos/{repo}/pulls?state=open&head={head}"):
                continue
        problems.append(f"{repo}: branch {branch!r} still exists")
    return problems


def setting(api: Api, repo: str, key: str, value: str | None) -> list[str]:
    current: Any = _get(api, f"repos/{repo}")
    for part in key.split("."):
        current = current.get(part) if isinstance(current, dict) else None
    if value is None:
        return [] if current else [f"{repo}: {key} is empty"]
    shown = json.dumps(current) if not isinstance(current, str) else current
    return [] if shown == value else [f"{repo}: {key} is {shown!r}, expected {value!r}"]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("prs-closed", "pr-merged", "issue-closed"):
        cmd = sub.add_parser(name)
        cmd.add_argument("repo")
        cmd.add_argument("numbers", nargs="+", type=int)
    green = sub.add_parser("main-green")
    green.add_argument("repo")
    green.add_argument("--workflow", action="append", default=[])
    gone = sub.add_parser("branches-gone")
    gone.add_argument("repo")
    gone.add_argument("branches", nargs="+")
    gone.add_argument("--or-open-pr", action="store_true")
    config = sub.add_parser("setting")
    config.add_argument("repo")
    config.add_argument("key")
    config.add_argument("value", nargs="?")
    return parser


def run(argv: list[str], api: Api | None = None) -> int:
    args = build_parser().parse_args(argv)
    api = api or default_api()
    try:
        if args.command == "prs-closed":
            problems = prs_closed(api, args.repo, args.numbers)
        elif args.command == "pr-merged":
            problems = pr_merged(api, args.repo, args.numbers)
        elif args.command == "issue-closed":
            problems = issue_closed(api, args.repo, args.numbers)
        elif args.command == "main-green":
            problems = main_green(api, args.repo, args.workflow)
        elif args.command == "branches-gone":
            problems = branches_gone(api, args.repo, args.branches, args.or_open_pr)
        else:
            problems = setting(api, args.repo, args.key, args.value)
    except GitHubUnavailable as error:
        print(f"UNKNOWN: could not ask GitHub: {error}", file=sys.stderr)
        return 2
    for problem in problems:
        print(f"NOT YET: {problem}")
    if not problems:
        print("OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
