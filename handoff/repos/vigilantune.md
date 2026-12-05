# VigilanTune

Windows power and thermal tuning agent with a watchdog (C++, CMake, vcpkg, googletest).
MIT. **Read `AGENTS.md` first**: one task, one PR; never type GUIDs from memory; no hardware
claims without a pasted transcript; stop and report rather than improvise; five-line PR
description. The plan and status table are in `docs/PLAN.md`. Observed at `82eea4c` on
2026-12-05: `main` green.

## Set up and check

Builds only on Windows (MSVC, CMake, vcpkg). From Linux, use CI as the build machine: push a
branch, open a draft PR, read the job log
(`gh api repos/Nan0pk/vigilantune/actions/jobs/<id>/logs`). CI (`.github/workflows/build.yml`):

- Windows: `cmake -B build -A x64 -DVIGILANTUNE_DISABLE_AI=ON`, then
  `cmake --build build --config Release`, then `ctest --test-dir build -C Release --output-on-failure`.
  It records `powercfg /list` before and after, so tests that change the host's power plans fail.
- Linux: `clang-format-17 --dry-run --Werror` on `src` and `tests`. This one runs locally too.

## F8 — finish T1.1 (draft PR #6)

PR #6 (`task/T1.1-power-backend`) adds the `IPowerBackend` contract and
`tests/test_power_backend.cpp`, with the fake backend still a stub. Its Windows build fails 4
tests, as the PR says it should: `seed_setting`, `active_scheme` and `duplicate_scheme` return
120 (`ERROR_CALL_NOT_IMPLEMENTED`) where the tests expect 0. Failing tests:
`DuplicateHasIndependentSettingsAndName`, `TracksActiveAndRejectsMissingOrDuplicateSchemes`,
`EnumeratesSchemesAndGeneratesDistinctIds`, `ReadBackDoesNotProveSettingExists`.

Do T1.1 as `docs/PLAN.md` defines it: implement `FakePowerBackend` (in-memory schemes, active
scheme, per-scheme settings, names) and `Win32PowerBackend`, and inject the backend into the
actuators, per the task's own list of methods and "Done when". Keep the old GUIDs and control
rule until T1.4 (the PR says so; PLAN.md forbids splitting T1.4). Update T1.1's row in the
status table in the same PR. Do not claim anything about real hardware: that is T1.7 (owner).

## C4 — CI trust boundary

No top-level `permissions:` block, 3 unpinned actions, 2 checkouts keep credentials, no PR
cancellation. Add `permissions: contents: read`, pin actions to full SHAs, set
`persist-credentials: false`, add a concurrency group, and add `.github/dependabot.yml`
(`github-actions`). Keep the powercfg before/after guard.

## H6 — release notes and changelog

`RELEASE_NOTES.md` still presents "nanoloop v0.3.0-beta" as the current release. `CHANGELOG.md`
tops out at `[0.3.0-beta] - 2026-05-21`, with no entry for the rename to VigilanTune (T0.6)
or the Gate 0 work (T0.1–T0.7). Add an `## [Unreleased]` section recording those, and
replace `RELEASE_NOTES.md` with notes for the current state (or point it at the changelog).
Keep old entries as history: they correctly say "nanoloop", the name at the time. Do not
rename the `Nanoloop AI Optimized` plan or `Local\Nanoloop_Heartbeat` in code here: T1.4 owns
that, and installed systems depend on those names.

## Housekeeping

Keep the branch `vigilantune` (8 commits, the ECU engine): it is the source for T3.9.
Suggested repository description: "Windows power and thermal tuning agent that adjusts power
plans from live sensors, with a watchdog that restores your settings."
