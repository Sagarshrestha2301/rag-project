# Full run of the restricted table pass (Step 26): aborted at q031, rejected

**Result: the run cannot finish at the pinned `num_ctx` 4096.** The restricted table pass
adds a 1,903-character page to q031's prompt, and Ollama rejects the prompt as longer than
the context. The change is **rejected**; `CHAT_TABLE_RETRIEVAL` stays off. No score and no
gate comparison exist for this configuration.

Measured 2026-12-12 on the owner's step-26 start approval.

## Pre-flight (recorded before the first question)

| Item | Value |
|---|---|
| Working tree | clean (`git status` empty) |
| Ollama | **0.40.22** - not the 0.40.19 of steps 22/23, so answer text is compared at status level only |
| Model | `qwen3.5:4b`, digest `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04` |
| Prompt / settings | `s6-8`, temperature 0, seed 0, `num_ctx` 4096, think off, cache off |
| Index | 186 documents / 2,669 pages / 11,334 chunks / 222 OCR pages |
| Questions | 55 (`eval/questions.jsonl`, sha `e679c341ae88ed8e`) |
| Flag | `CHAT_TABLE_RETRIEVAL=1` in the two commands only; no launch script, `.env` or `RUNNING.md` example sets it |

## Smoke (outside `eval/runs/`)

`logs/step26-smoke/`: q026 and q046 both answered `verified` in 20.5 s and 26.2 s. This is a
liveness check, not a score.

## The full run

`eval/run_generation.py --label 2026-12-10-step26-restricted-table-pass` with the flag on.
(`--label` already carries a date, and the script prefixes its own, so the folder was created
as `eval/runs/2026-12-12-2026-12-10-step26-restricted-table-pass`.) **30 of 55 rows** were
written: 26 `verified`, 4 `not_found`, 3 second attempts. The run stopped on **q031**.

The folder is kept out of `eval/runs/` because a 30-row run would be read by every
`eval/runs/*/run.jsonl` glob as if it were a scored run:

- `logs/step26-partial-30-of-55/run.jsonl` (30 rows), `meta.json` (`table_retrieval: true`),
  `console.log`

### Why q031 stops

| q031 | Flag off | Flag on |
|---|---|---|
| Passage characters | 8,326 | **9,277** |
| System prompt characters | 12,056 | **13,013** |
| Prompt tokens (Ollama) | **3,966**, answered `verified` | - |
| Ollama response | 200 | **400: "the prompt is longer than the context length currently available to the model"** |

The pass replaces `1970_Marahatta... p5` (952 chars) with `1970_Bajracharya... p2` (1,903
chars), one of the 17 same-document additions Step 25 measured. q031's prompt was already at
3,966 of 4,096 tokens in the step-22 run, so roughly 370 extra tokens overflow it.

**Control:** the same question with the flag off on the same daemon returns `verified` at
**3,966 prompt tokens**, the same count and the same answer as step 22. The overflow is
caused by the change under test, not by the daemon or the prompt builder.

q031 passed in step 22, so this is a **PASS -> cannot be asked** loss, which the step's own
rule treats as worse than a pass-to-fail.

## The 30 rows compared with step 22

- Status changes: **none** (26 `verified`, 4 `not_found` in both runs).
- Answers byte-identical: **26 of 30**; the four that differ are table-route answers whose
  passage changed (q025, q028, q029, q030), all still `verified` with one citation.
- The 24 non-table answers among the 30 are byte-identical to step 22.

## What was not measured

- q041, q042, q046, q047, q050 and q053 were never asked with the flag on.
- No score, no dev/held-out gate, no `EVAL.md` metric row: the run has 30 rows and no
  comparable question set.
- Whether other table questions would also overflow is not measured. Their prompt sizes were
  not turned into token counts, and this report does not guess.

## Definition of done for Step 26

| Box | State |
|---|---|
| Pre-flight facts recorded | met |
| Smoke answers q026 and q046 outside `eval/runs/` | met |
| Full run is 55/55 with `table_retrieval: true` | **not met** (30/55, aborted) |
| Scored with the shipped scorer, all metrics recorded | **not met** (not scorable) |
| Three gate comparisons with recorded exit codes | **not met** (needs a full run) |
| Per-question comparison with step 22, every change named | met, for the 30 answered questions |
| `STATUS.md`, `TRACKER.md`, `EVAL.md`, report and PROPOSED D-108; flag off | met |

## Recommendation

**Reject the restricted table pass and keep the flag off.** It cannot complete a run at the
prompt budget D-073 fixed, and the failure is in the pass's own design: it replaces a short
passage with a longer one on a question that was already near the limit. This agrees with
D-104's proposal to close the page-adding idea and delete `retrieval/tables.py`; deleting it
is a separate change and is not done here.

Turning the flag on would need a new proposal that also changes the prompt budget, which is
a different experiment from this step.
