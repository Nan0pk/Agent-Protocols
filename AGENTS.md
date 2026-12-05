# Agent rules for this repository

This repository collects reusable agent rules and tools. It follows its own protocols:
[protocols/01-constitution.md](protocols/01-constitution.md) and
[protocols/02-evidence.md](protocols/02-evidence.md) apply here as written.

- **Provenance on everything.** Each lesson, protocol section, tool and agent names the
  repository and path it came from. Do not add rules nobody has needed yet.
- **Enforced or advice — say which.** A rule with a check behind it names the check; a rule
  without one is advice and is labelled that way (see LESSONS A11).
- **Tools:** Python standard library or bash only; paths and project names are arguments,
  never hard-coded; each tool gets a test that fails if the tool stops working.
- **No private data.** No home-directory paths, user names, e-mail addresses or secrets in
  tracked files.
- **Before a PR**, run every check listed in [README.md](README.md#checks-for-this-repository)
  and report the real output. Update [CATALOG.md](CATALOG.md) when something new is extracted.
- Do not merge your own PR; see [protocols/03-review-and-merge.md](protocols/03-review-and-merge.md).
