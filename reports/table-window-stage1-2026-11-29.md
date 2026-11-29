# Stage 1 screen: Step 21 table passage window

Written by `scripts/screen-table-window.py`; no model was called. The retrieved
pages are `eval/runs/2026-11-27-step20-first-letter/run.jsonl`'s own, re-rendered through the
shipped `corpus.context_for` / `corpus.search`.

## Cover ignored

| policy | gold_quote coverage | mean passage chars (answerable) | max question chars |
|---|---|---|---|
| current | 37/48 | 8055 | 10715 |
| this step | **42/48** | **7778** | **9483** |

- gained: q026, q027, q028, q030, q050
- lost: (none)
- table-route questions: 13; passages shrink on 12, grow on 1 (q030 +174)
- total passage chars: 436,444 -> 422,588

## Cover honoured (what the run served)

| policy | gold_quote coverage | mean passage chars (answerable) | max question chars |
|---|---|---|---|
| current | 38/48 | 8060 | 10715 |
| this step | **43/48** | **7784** | **9483** |

- gained: q026, q027, q028, q030, q050
- lost: (none)
- table-route questions: 13; passages shrink on 12, grow on 1 (q030 +174)
- total passage chars: 436,700 -> 422,844

## Result

**PASS** - both conventions rise by five questions, nothing loses coverage, no passage list moved, and the table route's total shrinks.

The full generation run is what decides whether the model uses the rows; this
screen only says the rows are in front of it.
