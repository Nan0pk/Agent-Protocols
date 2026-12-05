# Environment traps

<!-- Template (from Archiv docs/plan/TRAPS.md). Things that already cost time. Read before
debugging anything that looks broken. Add a trap the moment one costs you more than a few
minutes; delete one only when the cause is gone, and say so. -->

## <Short name of the trap>

**Symptom:** <what you see, with the exact error text or number>
**Cause:** <why it happens>
**Fix:** <the command or setting>
**Do not:** <the tempting wrong fix — e.g. "do not change product code to make this pass">

<!-- Example from Archiv: "pyright reports ~2,949 'type of X is unknown' errors" — cause:
the venv was not resolved; fix: `pyright --pythonpath .venv/bin/python` (0 errors). -->

## Known-good baseline

Measured on `<full commit SHA>` (<date>, <machine/container description>). Each check was
run on its own and its exit code read.

| Check | Result |
|---|---:|
| `<format check>` | <e.g. 311 files already formatted> |
| `<lint>` | <e.g. all checks passed> |
| `<tests>` | <e.g. 906 passed, 0 failed, 7 skipped (named below)> |

Skips, and what was unavailable: <list>. There are no expected failures: treat every
failure as real. If your numbers differ materially, something you did caused it. Update this
table with the commit when it changes.
