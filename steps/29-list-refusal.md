# Step 29: a one-item list that ends in the refusal line is a refusal

**Status: DRAFT by agent 2026-12-13, NOT APPROVED in `APPROVALS.md`.** Built on the owner's chat
instruction "go" (2026-12-13) that continued the daily list. Only the owner writes approval lines.

**Goal:** make `generation/verify.py`'s refusal shortcut accept the L5 shape - a list question
whose retry answers with **one** `- ` item and then the exact refusal line - as `not_found`
instead of `unverified`.

**Estimate:** about 3 hours of agent time; the full 55-question run is unattended.

## Why

D-095 recorded the case L5, "Name the districts where the beneficiary-based survey was carried
out." The corpus does not answer it. The model wrote prose plus the refusal line, the shape check
(D-094) rejected the prose, and the retry produced:

```
- 14 districts [1]
Not found in the indexed documents.
```

One list item, ending in the exact line, citing nothing. `refused_with_line` rejected it because
the item carries a `[1]` marker, so the answer was marked `unverified` and a reader sees a
malformed half-answer instead of a clean refusal. D-095 offered options (a), (b) and (c) and
recommended (b): "the exact refusal line as the last line **and** fewer than two list items".

Measured read-only on 2026-12-13 over all 27 stored runs (261 rows carry the exact refusal line,
17 questions): **no stored answer has a `- ` item before the line** - the count of list items is 0
in every row. So this step changes **no eval question**. It fixes a live behaviour that the eval
set does not contain, and the honest evidence is a re-ask of L5, not a score.

## Tasks

1. `generation/verify.py`: in `refused_with_line`, accept a third form `list_then_line` when the
   answer has **exactly one** `- ` item, the exact line is the **last** non-empty line, and any
   `[n]` markers sit in that item. Any other answer with markers stays an answer attempt, so
   q026/q028 (markers, no list item) are untouched. `verify_answer` already allows text around an
   accepted wide form; add the new form to that set. **Estimate: 45 min.**
2. `generation/test_verify.py`: new cases - the L5 answer is a refusal; the same answer with
   **two** items is not; a marker on the item is allowed but a marker in a separate sentence is
   not; q021/q055 (`exact_line_with_prose`) and q026/q028 (answer attempts) are unchanged.
   **Estimate: 45 min.**
3. `generation/prompt.py`: `PROMPT_VERSION` `s6-9` -> **`s6-10`**, because the cache key does not
   include the verifier (D-017) and a cached answer judged under the old rule must not be
   replayed. **Estimate: 10 min.**
4. Stage 1, **no model call**: recompute the refusal verdict for every stored `eval/runs/*/run.jsonl`
   answer under the old and the new rule and report every change. Expected: **none**, because no
   stored answer has a list item. **Estimate: 30 min.**
5. Full 55-question run, cache off, `eval/runs/2026-12-13-step29-list-refusal/`; score; compare
   question by question with the step-27 run. **Estimate: 40 min, unattended.**
6. `eval/gate.py`: dev against the step-27 run (start of step), dev against the step-22 run and
   `--milestone` against `2026-11-24-repro-a`. Record every exit code. Not-found (a) must not drop.
7. The L5 question re-asked through `generation.answer` with the same pipeline, before and after,
   so the fix is shown on the case it is for. **Estimate: 20 min.**
8. Docs: `EVAL.md` row, `STATUS.md` (step row, measured facts, log line), `TRACKER.md`, and a
   PROPOSED decision with the measured numbers.

## Measured 2026-12-13 (agent, on the owner's chat "go")

Built as tasks 1-3 describe. `generation/verify.py` accepts the third form `list_then_line`: the
answer has **exactly one** `- ` item, the exact refusal line is its **last** non-empty line, and
every `[n]` marker in the answer sits inside that item. `verify_answer` treats the form as a wide
refusal (text around the line is allowed), and `gate.resolve` now returns `refusal_form` in its
decision so the record names the rule that fired. `PROMPT_VERSION` `s6-9` -> **`s6-10`**.

**Tests:** `generation/test_verify.py` **52/52** (four new), `test_gate.py` **12/12** (one new),
`test_answer.py` 6/6, `test_prompt.py` 10/10.

**Stage 1, no model** (`scripts/screen-list-refusal.py`, report
`reports/list-refusal-stage1-2026-12-13.md`): **1,505 rows over 27 runs, 261 rows carry the exact
refusal line, and 0 rows move.** No stored answer has a `- ` item, so the new form cannot fire on
the eval set. That is stated plainly: the full run proves *no regression*, and the L5 re-ask is
the only positive evidence.

**Full run** `eval/runs/2026-12-13-step29-list-refusal/` (prompt `s6-10`, Ollama 0.40.22, cache
off): **48/55 (dev 41/45, held-out 7/10)**, citation 44/48, numeric 41/43, not-found (a) 5/6,
(b) 47/48, MRR 0.839, recall@5 45/48 - **every metric identical to step 27**, **all 55 answers
byte-identical**, and **no status or attempt count moved**. Gates: dev vs step 27 **exit 0**, dev
vs `repro-a` with the recorded D-090 q027 explanation **exit 0**, `--milestone` **exit 0**.

**L5 re-asked** on the live pipeline (`reports/list-refusal-l5-2026-12-13.md`): the model writes
`- 14 districts [1]` then the exact line, and the record is now **`not_found`, form
`list_then_line`, 0 problems**. Replayed under the old rule the same answer is not a refusal, so
it would have stayed `unverified`.

**Note:** `gate.resolve` gained the `refusal_form` key after the run was written; it adds a label
and moves no decision (`test_gate.py` 12/12).

## Definition of done

- [x] The L5 shape is accepted as a refusal, with the form recorded as `list_then_line`
- [x] An answer with two list items, or with a marker outside the one item, is still an answer attempt
- [x] Stage 1, no model: no stored run changes
- [x] The full run is at least the step-27 **48/55**, with no question lost
- [x] Both dev gate comparisons and `--milestone` exit 0; not-found (a) does not drop
- [x] L5 re-asks as `not_found` on the live pipeline
- [x] `EVAL.md` row, `STATUS.md`, `TRACKER.md` and the PROPOSED decision exist

## Context to read

`AGENTS.md`, `STATUS.md` (step 22 and step 27 rows), `DECISIONS.md` D-090, D-095, D-109,
`generation/verify.py` (`refused_with_line`, `verify_answer`, `list_shape_problems`),
`generation/test_verify.py`, `generation/answer.py` (the retry decision), `generation/gate.py`,
`reports/live-list-questions-2026-11-25.md`, `eval/gate.py`, `EVAL.md` (Regression gate).

## Expected output

```
>>> verify.refused_with_line(
...     '- 14 districts [1]\nNot found in the indexed documents.')
{'accepted': True, 'form': 'list_then_line', 'markers': 1, 'reason': '...'}
>>> verify.refused_with_line(
...     '- 14 districts [1]\n- 22 districts [1]\nNot found in the indexed documents.')['accepted']
False
>>> verify.refused_with_line('No Table 2 here. [3] Das 1970, p. 4: "x"')['accepted']
False
```

## Risks

- **A real one-item answer is swallowed.** An answer that lists one item and then writes the exact
  refusal line now ends `not_found`. That is the intent: one item cannot answer a list question,
  and the model itself wrote the prompt's refusal line.
- **The prompt version moves.** Every cached answer is invalidated once (D-017).
- **The eval cannot see this change.** No eval answer has the shape, so the full run proves *no
  regression*; the L5 re-ask is the only positive evidence and is reported as such.
