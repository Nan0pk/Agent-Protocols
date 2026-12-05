---
name: simplest-thing
description: Pick the simplest solution that actually works before writing code. Use when about to add code, a dependency, a script, a workflow, an abstraction or an instruction file, or when a design feels bigger than the problem.
---

# Simplest thing that works

Stop at the first rung that holds:

1. **Does this need to exist at all?** A speculative need means skip it; say so in one line.
2. **Is it already in this codebase?** Reuse the helper, type or pattern that lives here.
   Look before you write.
3. **Does the standard library do it?** Use it.
4. **Does the platform already provide it?** (OS feature, harness feature, GitHub setting.)
5. **Does an already-installed dependency solve it?** Use it.
6. **Can it be one line?** One line.
7. **Only then:** the minimum code that works.

## Rules

- No unrequested abstractions: no interface with one implementation, no factory for one
  product, no config for a value that never changes.
- No scaffolding "for later". Deletion over addition. Boring over clever. Fewest files.
- Extend the canonical entry point instead of adding a parallel wrapper.
- Name the real consumer and the test that would fail without the new thing. If there is
  neither, do not add it.
- Mark a deliberate shortcut with a known ceiling (global lock, O(n²) scan, naive
  heuristic) with a short comment saying so.
- Non-trivial logic leaves one runnable check behind.

Simplicity bounds scope; it never waives safety, required checks or honest reporting.

<!-- Sources: local-ai-relay ".agents/implementer_1/ponytail_skill.md" (origin of that text
not recorded there) and Rush-linux AGENTS.md "Simplicity check". -->
