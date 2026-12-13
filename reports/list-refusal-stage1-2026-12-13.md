# Step 29 stage 1: the new refusal form against every stored answer

Runs: **30**, rows: **1512**, rows carrying the exact refusal line: **261**, rows that move: **0**. No model was called.

The old rule is reproduced in the script, so this compares the shipped step-27
behaviour with the new one.

No stored answer has a `- ` item before the refusal line, so the new form
cannot fire on any of them. The change is invisible to the eval set; the
L5 re-ask is the positive evidence.
