# Step 29: case L5, before and after (2026-12-13)

D-095 case L5, "Name the districts where the beneficiary-based survey was carried out." The
corpus does not answer it. The question was asked through `generation.answer` with the cache off
on the shipped pipeline (prompt `s6-10`, `qwen3.5:4b`, Ollama 0.40.22, temperature 0, seed 0).

## The answer the model gives, on both rules

```
- 14 districts [1]
Not found in the indexed documents.
```

One list item carrying a `[1]` marker, then the prompt's exact refusal line, citing nothing.

## What the two rules make of it (no model call)

```
old rule (step 27): False  -> the answer stayed unverified
new rule (step 29): True   -> form list_then_line
```

## The live record after the change

```
status   : not_found
attempts : 2
gate     : {'floor': 15.0, 'top': 24.66, 'refused': False, 'decision': 'not_found',
            'reason': "the model wrote one list item and then the prompt's exact line, so it
                       refused rather than answered (Step 29)",
            'refusal_form': 'list_then_line'}
problems : []
```

Before the change the same answer was `unverified`, with the shape complaint and the citation
complaint on it: a malformed half-answer shown to the reader instead of a clean refusal.

## Why the eval cannot show this

Measured over all 27 stored runs, 1,505 rows: **261 rows carry the exact refusal line** and **not
one of them has a `- ` item before it**, so the new form fires on no eval answer. The full run is
therefore evidence of *no regression*, not of the gain:

- `eval/runs/2026-12-13-step29-list-refusal/`: **48/55 (dev 41/45, held-out 7/10)**, citation
  44/48, numeric 41/43, not-found (a) 5/6, (b) 47/48, MRR 0.839, recall@5 45/48 - every metric
  identical to step 27, **all 55 answers byte-identical, no status and no attempt count moved**.
- `eval/gate.py` dev vs step 27: pass. Dev vs `2026-11-24-repro-a` with the recorded D-090 q027
  explanation: pass. `--milestone` vs `repro-a`: pass.

## One note on the shipped code against the stored run

`gate.resolve` gained the `refusal_form` key **after** the full run was written, so the stored
records carry no such key. It adds a label and changes no decision: `generation/test_gate.py`
12/12 and the L5 ask above show the key on all three forms. No answer, status or score depends
on it.
