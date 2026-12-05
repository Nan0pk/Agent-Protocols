# Complexity gate

Decides whether a prompt can stay on the current (cheap) model or needs a stronger one,
and whether delegating to a sub-agent is worth it. Standard library only.

Origin: AutoRouter (`scripts/classify.py`, `scripts/calibrate_gate.py`,
`tests/gate/labeled_prompts.csv`). Rules and thresholds are unchanged; a
harness-specific session hook was removed.

```bash
python3 tools/complexity_gate/classify.py "rename foo to bar"          # trivial -> main
python3 tools/complexity_gate/classify.py --json "fix security bug"     # complex, override: security
python3 tools/complexity_gate/calibrate_gate.py --split test            # error budget; non-zero exit if broken
```

Output classes: `trivial` (stay on the main model), `standard` (cheapest capable tier, no
delegation), `complex` (strong tier, delegation allowed).

## What makes it worth reusing

- **Three risk families always escalate**, however short the prompt: `security`,
  `data_loss`, `broad_scope`. "fix security bug" is not a three-word triviality.
- **Under-routing and over-routing are counted separately**, never as one accuracy number:
  sending hard work to a weak model and burning strong-model quota on easy work cost
  different things. Defaults: under-routing at most 5%, over-routing at most 20%, and
  every labelled high-risk prompt must stay `complex`.
- **It is deterministic and explainable**: every decision lists the rules that fired.

## Read this before quoting numbers

The labelled set (162 prompts, `dev`/`test` split) was used to tune the rules, and both
splits were looked at during tuning. The measured 0% under-routing / 16.7% over-routing is
**in-sample**, not held-out accuracy. Re-label with your own prompts before relying on it.

The gate is advice unless the harness enforces it: nothing stops a harness from ignoring
its answer. AutoRouter's `docs/enforcement.md` records which harnesses enforce it.
