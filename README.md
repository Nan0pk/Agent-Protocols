# Agent-Protocols

Reusable rules, tools and Claude Code agents for getting honest, verifiable work out of AI
coding agents. Everything here was taken from Nan0pk's own projects (Archiv, Rush-linux,
AutoRouter, local-ai-relay, model-hierarchy, AIup, Standin, VigilanTune, PostHumanOS),
generalised, and tested. [CATALOG.md](CATALOG.md) says what came from where and what was
left behind.

The core idea: **models propose, validators decide.** Progress is shown by checks that
run, not by status lines anyone can write.

## What is here

| Folder | What it holds |
|---|---|
| [LESSONS.md](LESSONS.md) | About 35 lessons from real incidents: what happened, the rule it led to, and which file here enforces it |
| [protocols/](protocols/) | The rules, one topic per file: [constitution](protocols/01-constitution.md), [evidence](protocols/02-evidence.md), [review and merge](protocols/03-review-and-merge.md), [coordination](protocols/04-coordination.md), [research and decisions](protocols/05-research-and-decisions.md), [human interface](protocols/06-human-interface.md), [CI trust](protocols/07-ci-trust.md), [work queue](protocols/08-work-queue.md) |
| [tools/](tools/) | Standalone scripts (Python standard library, bash) — see below |
| [templates/](templates/) | Fill-in files to copy into a project: `AGENTS.md` + `CLAUDE.md`/`GEMINI.md` shims, PR template, agent-claim issue form, plan queue, docs (traps, decisions, lessons, verification), worker briefing and handoff |
| [agents/](agents/) | Claude Code subagents: `distinguished-reviewer`, `forensic-auditor`, `cold-verifier` |
| [skills/](skills/) | Claude Code skills: `simplest-thing`, `honest-report`, `agent-handoff`, `adopt-agent-protocols` |

## Tools

| Tool | What it does |
|---|---|
| `tools/plan_status.py` | Reads `docs/plan/queue.json`, runs each step's acceptance check, prints the first step that does not pass. A regression moves "next" backwards. |
| `tools/audit_status_claims.py` | Fails if a doc says `Status: done/verified` without pointing at a test, script or artefact that exists. |
| `tools/audit_ci_trust.py` | Checks GitHub workflows: no `pull_request_target`, explicit permissions, actions pinned to a commit SHA, checkout without stored credentials, no secrets in PR jobs, PR runs cancel each other. |
| `tools/check_no_self_merge.py` | Fails if workflows or scripts contain merge or auto-merge commands. |
| `tools/start-work.sh`, `tools/finish-work.sh` | Start a branch from the latest default branch; finish by running the checks, refusing secret files, pushing and opening a draft PR. Never merges. |
| `tools/path_safety.py` | Path containment helpers that fail closed: safe names, strictly-under checks, symlink and reparse-point rejection, safe copy. |
| `tools/complexity_gate/` | Decides whether a prompt needs a stronger model. Security, data-loss and broad-scope prompts always escalate. Includes 162 labelled prompts and a calibration script. |

The command-line Python tools accept `--help`. `path_safety.py` is an importable helper, not a command-line tool. The shell scripts document their invocation in their headers: `start-work.sh` treats its arguments as a task description, and `finish-work.sh` accepts `--dry-run` or a commit message. Do not pass `--help` to these scripts: it is not a help flag and could be treated as work to publish. Examples:

```bash
python3 tools/plan_status.py --root /path/to/project
```

```bash
python3 tools/audit_ci_trust.py --root /path/to/project
```

```bash
python3 tools/complexity_gate/classify.py --json "fix the security bug in login"
```

## Use it

**As a Claude Code plugin** (installs the agents and skills):

```text
/plugin marketplace add Nan0pk/Agent-Protocols
/plugin install agent-protocols@agent-protocols
```

Then ask Claude to "adopt agent protocols in this repository": the `adopt-agent-protocols`
skill copies only the pieces the project needs.

**By hand:** copy `templates/AGENTS.md` (and the shims) into the project root and fill in
every `<…>`; copy the tools you want into the project's `tools/`; add the checks to CI.

## Checks for this repository

CI (`.github/workflows/ci.yml`) runs these; run them locally before a PR:

```bash
pip install pytest ruff shellcheck-py
```

```bash
ruff check tools tests && shellcheck tools/*.sh && python3 -m pytest -q
```

```bash
python3 tools/audit_ci_trust.py && python3 tools/audit_status_claims.py --docs protocols && python3 tools/check_no_self_merge.py && python3 tools/complexity_gate/calibrate_gate.py --split test
```

## Adding a lesson or tool

Every entry names where it came from (repository and path) and what enforces it. A rule
with no check behind it is advice; say so. Keep tools standard-library only, generalise
hard-coded paths into arguments, and add a test that would fail if the tool stopped working.

## License

Apache-2.0 ([LICENSE](LICENSE)). `tools/complexity_gate/` comes from AutoRouter and keeps
its MIT notice ([tools/complexity_gate/LICENSE](tools/complexity_gate/LICENSE)).
