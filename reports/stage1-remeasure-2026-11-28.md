# Stage-1 re-measurement for `steps/21-table-passage-window.md` (2026-11-28)

Read-only. Nothing in `corpus.py`, `generation/` or the index was changed; the proposed policy was
implemented in a throwaway script and applied in process only.

## What was re-measured

The Stage-1 table and the prose around it in `steps/21-table-passage-window.md`, against the stored
step-20 run (`eval/runs/2026-11-27-step20-first-letter/run.jsonl`, 55 records, 44/55).

## Method

For each of the 55 questions the run's own `retrieved` list (`file`, `page`) was re-read through
`corpus.page_text` and rendered with the shipped `corpus.context_for(page_text, tokens(search_question))`.
`gold_quote` coverage is `eval.score.norm_space(gold_quote) in norm_space(passage)` for any of the
question's passages; "answerable" is `answerable: true` with a `gold_quote` (48 questions).
Passage characters are the sum of a question's rendered passages.

The proposed policy was implemented exactly as the step file's tasks 1-2 state: `NUMBERS_HEAD_CHARS
300`, `NUMBERS_WINDOW_CHARS 900`, `NUMERIC_WINDOW_CHARS 450`, `NUMERIC_MIN_CHARS 1500`;
`numeric_window` = the contiguous 450-character window with the most digits, earliest start on a
tie; `numbers=True` returns head + term window + numeric window when **the two windows do not
overlap** and head + term window when they do; pages of 1,500 characters or fewer are unchanged.
It is applied to the **table route only**; every other question is asserted byte-identical.

## Result — reproduced

The draft's **current** row is exact: **coverage 37/48, mean 8,055 chars, max 10,715**, with the
same 11 misses (q012, q013, q015, q026, q027, q028, q030, q036, q039, q045, q050), 6 of them
failures in the run (q015, q026, q027, q028, q030, q045).

The **coverage** claim is also exact. Under the spec as written the new policy gives **42/48**,
gaining **exactly q026, q027, q028, q030, q050** and losing nothing.

## Result — three figures in the draft do not hold

| | draft | re-measured, spec as written |
|---|---|---|
| coverage, current -> new | 37/48 -> 42/48 | **37/48 -> 42/48 (agrees)** |
| mean passage chars | 8,055 -> **7,976** | 8,055 -> **7,778** |
| max question chars | 10,715 -> **9,936** | 10,715 -> **9,483** |
| q047 delta | **-1,433** | **-1,886** |
| q046 delta | -2,138 | -2,138 (agrees) |
| q030 delta | +174 | +174 (agrees) |
| table-route deltas | "negative on 10 of 12" | **12 negative of 13** |

Three separate causes, each measured:

1. **The mean and max come from a prototype that always appends the numeric window**, even when it
   duplicates text already inside the term window. Re-running that variant reproduces the draft's
   numbers exactly (mean **7,976**, max **9,936**). It contradicts the draft's own task 2 ("when the
   two windows do not overlap") and its own task 6 test ("an overlapping numeric window is not
   repeated"). The spec-conforming figures are 7,778 and 9,483 — lower, so the step is *more*
   conservative than the draft claims, not less.
2. **The q047 figure comes from a third rule.** -1,433 is what "skip the numeric window if it is
   already textually covered" gives; "always append" gives -980 and the spec's interval-overlap test
   gives -1,886. So the draft's column mixes implementations. -1,886 is the spec's answer.
3. **There are 13 table-route questions, not 12** (q025, q026, q027, q028, q029, q030, q031, q041,
   q042, q046, q047, q050, q053 — read from the run's own `route` field). Under the spec 12 of the
   13 shrink and one grows: **q030 +174**, the same page the draft already flags.

## One method caveat the draft does not state

q036 and q050 are list questions (`generation.router.route` returns `list: True` for both), so the
pipeline passes `cover=True` when it places their window — and the draft's reconstruction ignores
`cover` on both rows. Measuring what the pipeline actually serves:

| convention | current | new | gained |
|---|---|---|---|
| cover ignored (the draft's method) | 37/48 | 42/48 | q026, q027, q028, q030, q050 |
| **cover honoured (what the run served)** | **38/48** | **43/48** | q026, q027, q028, q030, q050 |

q036 already sees its quote once `cover` is honoured (so the real current coverage is 38/48, not
37/48); it is a `normal`-route question, so the numbers policy cannot touch it. **q050's gain
survives cover-honouring** (measured directly: q050's quote is absent from its covered passages
today and present under the new policy). The gain set is identical either way.

## Effect on the step's definition of done

- "Stage-1 coverage rises from 37/48 to at least 41/48 with no question losing coverage" — still
  **met** on the corrected figures (37 -> 42, or 38 -> 43 with `cover` honoured), no question loses
  coverage. Only the two numbers in the sentence would change.
- "No table-route question's passage budget grows: total chars at or below the current policy on the
  55-question set" — **met on the total** (436,484 -> 422,885; 436,740 -> 423,141 with `cover`), but
  **q030 grows by 174 characters** on its own, which the word "total" allows and a per-question
  reading would not.
- The tasks and the other boxes are unaffected; nothing in this report has been used to tick one.

## Not measured

- q015 and q045 still have no gold page in the top 5, so the window cannot reach them — unchanged
  from the draft.
- The full 55-question generation run. This is a passage-content measurement only; whether the model
  answers q026-q030 correctly once the rows are in front of it is exactly what step 21's full run is
  for.
- `prompt_tokens` after the change. D-073 measured the table prompt at the 4,096-token limit; the
  passages here are shorter in total, but the token count itself was not recomputed.
