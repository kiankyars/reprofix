---
name: reprofix
description: Run the frozen Table 1 claim in a subprocess. Patch scoring code only. Never edit the claim or labels.
---

# ReproFix

1. Call `run_table1` or `uv run reprofix run`. Do not recompute the metric yourself.
2. If FAIL, inspect `fixtures/heldout-split/check.py`. The usual defect is reporting accuracy under the balanced_accuracy key.
3. Propose a unified diff. Call `try_patch`. If the tool says the frozen files changed, discard the diff.
4. Stop when try_patch PASSES. `apply_patch` needs a human.
5. Do not lower `expect.value`. Do not edit `data.json`.
