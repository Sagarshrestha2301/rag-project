# Step 30: a list answer must state the number the question asks about

**Status: DRAFT by agent 2026-12-13, NOT APPROVED in `APPROVALS.md`.** Built on the owner's chat
instruction "go" (2026-12-13). Only the owner writes approval lines.

**Goal:** a list answer that leaves the question's own number (a range, a unit, a date) only
inside the quotation now fails the shape check, so the retry has to put it in the list body.

**Estimate:** about 3 hours of agent time; the full run is unattended.

## Why

D-095 recorded it as a smaller note: q050, "Which crops can be grown up to **11-15 m** from a
bamboo row?", is answered with five `- ` crop lines, and the distance survives only inside the
quotation. `eval/score.py` does not read the body, so the question passes while a reader gets no
distance unless they read the quote.

Measured read-only on 2026-12-13:

- **Scope:** of the two list questions in the eval set, only q050 states numbers; q036's question
  states none (the years are in the answer). **q050 drops them in 7 stored runs**, and no other
  question has the shape.
- **A prompt clause is not enough.** `scripts/probe-list-range.py` adds one in memory ("when the
  question names a number ... it must appear in the list body") and asks q050 twice with it: the
  body is still `- Ginger [1] … - Dinanath grass [1]`, no `11-15`. That matches D-092/D-093/D-094,
  where the model ignored formatting requests; the check is what worked in step 17.

## Tasks

1. `generation/verify.py`: `list_shape_problems(answer, asked_numbers=None)` adds a problem when
   the body states none of the question's numbers. `verify_answer` takes `asked_numbers` and
   passes it in. **Estimate: 45 min.**
2. `generation/answer.py`: `_verdict(text, passages, routed, question="")` passes
   `verify.stated_numbers(question)`, at both verification points. **Estimate: 20 min.**
3. `generation/prompt.py`: `PROMPT_VERSION` `s6-10` -> **`s6-11`** (D-017: the cache key does not
   include the verifier). **Estimate: 10 min.**
4. Tests: `test_verify.py` - a list that drops `11-15` fails; the one closing sentence with the
   range passes; a list that repeats the question's years passes. `test_answer.py` - the
   question's numbers reach the verifier and a non-list route does not gain the rule.
5. Stage 1, no model: which stored answers the rule would retry. Expected: **q050 in 7 runs**,
   nothing else.
6. Full 55-question run, `eval/runs/2026-12-13-step30-list-range/`; score; compare with step 29.
7. `eval/gate.py`: dev vs step 29, dev vs `repro-a` (D-090 q027 explanation), `--milestone`.
8. Docs: `EVAL.md` row, `STATUS.md`, `TRACKER.md`, PROPOSED decision.

## Definition of done

- [x] A list that drops the question's number fails the shape check, with a complaint that names it
- [x] The one closing sentence, or an item, stating the number passes
- [x] A question without numbers, and a non-list route, are unchanged
- [x] Stage 1, no model: only q050 moves
- [x] The full run is at least the step-29 **48/55**, and **q050 still passes**
- [x] Both dev gate comparisons and `--milestone` exit 0; not-found (a) does not drop
- [x] `EVAL.md` row, `STATUS.md`, `TRACKER.md` and the PROPOSED decision exist

## Context to read

`AGENTS.md`, `DECISIONS.md` D-092, D-093, D-094, D-095, `generation/verify.py`
(`list_shape_problems`, `stated_numbers`), `generation/answer.py` (`_verdict`), `generation/prompt.py`
(`LIST_RULES`), `reports/live-list-questions-2026-11-25.md`, `eval/score.py`, `eval/gate.py`.

## Expected output

```
>>> verify.list_shape_problems('- ginger [1]\n- turmeric [1]', ['11', '15'])
['the question asks about 11, 15, so the answer must state that value in the list or in the sentence after it, not only in the quotation']
>>> verify.list_shape_problems('- 11-15 m: ginger [1]\n- turmeric [1]', ['11', '15'])
[]
```

## Risks

- **A passing question can be lost.** If the model ignores the complaint on the retry, q050 ends
  `unverified` and its citation may fail, which the gate would punish: that is the measured
  signal, and a lost question means the change is reverted (D-068's precedent).
- **The rule only sees the question's numbers.** It cannot check a qualifier written in words
  ("the highest", "eastern"), so it is narrow by design.
- **The prompt version moves.** Every cached answer is invalidated once (D-017).
