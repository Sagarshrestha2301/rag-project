# Step 24: score table chunks over distinct query terms, measured with the step-23 screen

**Goal:** remove the defect D-105 measured - `retrieval.tables.merge()` scores its chunks by a BM25
that counts a query term once per **occurrence** - and measure the effect with the same no-model
screen step 23 used, before anything is decided about the pass itself.

**Needs approval to start:** yes - **approved 2026-12-09.** The owner's chat instruction "Open a
step that scores table chunks over distinct terms and measures it with the same no-model screen"
is the start approval; the line `2026-12-09 | start | step 24 | owner` was typed in
`APPROVALS.md` and committed with an `OWNER:` message before the change was written.

## Why

D-105 measured the distractor without a model call: across the 13 table-route questions,
`merge()` added `2003_A_Study_on_the_Economics_of_Tobacco_in_Nepal…` p. 94 - the appendix survey
questionnaire, 340 tokens against a 140.7-token average - to **seven** of them, and the cause is
two-fold. The second cause (merging pages rather than chunks) is the pass's design and is D-104's
business. **The first is a call-site defect:** `corpus.BM25.score` iterates the token *list*
`corpus.tokens()` returns, so a question that says "how many … how many" adds `how` twice and `in`
three times; on that chunk `how` has `tf=12`, and its term alone contributed 7.62 of a 24.05
score. The questionnaire wins partly because it repeats words the question repeats.

This step changes **only how the table pass calls the scorer**. It does not touch page-level BM25
(`corpus._bm25`/`search`), the prompt, the index, or the corpus, so a page answer cannot move
unless `merge()` supplies a different page.

## Tasks

1. `retrieval/tables.py`: give `merge()` its terms once, de-duplicated while keeping order
   (`list(dict.fromkeys(tokens(query)))`), and say in the docstring why - the query is a sentence,
   the scorer is term-frequency based, and a repeated word was being counted as extra evidence.
   `corpus.BM25` itself is untouched.
2. `retrieval/test_tables.py`: one new case - two table chunks, one that repeats a single question
   word many times and one that matches several distinct question words; the distinct match must
   be the page added first. The case must fail on the old call site (verify by reasoning against
   the old scoring, and state the arithmetic in the case's comment).
3. **The screen** (`scripts/screen-table-pass.py`, unchanged) run before and after the change:
   the step-23 numbers are the "before" (`reports/table-chunk-stage1-2026-12-09.md`: 26 pages
   added, 26 displaced, no gold page gained, q046's gold page lost, quote coverage 12/13 -> 11/13).
4. Record the "after" in `reports/table-distinct-terms-stage1-2026-12-09.md`: pages added and
   displaced, gold page kept, quote coverage, and the per-question added pages, compared with the
   step-23 screen question by question.
5. Docs: `STATUS.md` (step row, log line, measured facts), `TRACKER.md`, PROPOSED D-106. **No
   `EVAL.md` row**: no model is called, so no eval metric is measured, and inventing one would be
   worse than recording none.

## Definition of done

- [x] `merge()` scores each distinct query term once, documented at the call site
- [x] A test pins it: repeated question words cannot outrank a match on distinct words
- [x] `retrieval/test_tables.py` passes, with the new case
- [x] The screen is run before and after, and both numbers are recorded with the command
- [x] The report lists every page whose addition changed, and whether the gold page and the
      `gold_quote` survive where they did before
- [x] `STATUS.md` and `TRACKER.md` are updated and PROPOSED D-106 records the measured effect
- [x] No `EVAL.md` row is claimed, and no full run is claimed as evidence

## What this step does NOT decide

Whether the table pass ships. Step 23 measured it at 47/55 against 48/55 with not-found (a)
falling, so D-104 proposes closing it. This step asks a narrower question: **does the defect D-105
found actually change which pages the pass adds, and does it stop the questionnaire page from
being added for seven questions?** If the screen says the additions do not change, the defect is
real but not the cause, and that is worth knowing before any future table work. A full run would
be its own step, with its own approval.

## Context to read

`AGENTS.md`, `STATUS.md` (steps 23-24 entries), `DECISIONS.md` D-069, D-070, D-073, D-104, D-105,
`reports/table-chunk-stage1-2026-12-09.md`, `reports/table-pass-distractor-2026-12-09.md`,
`retrieval/tables.py`, `retrieval/test_tables.py`, `scripts/screen-table-pass.py`, `corpus.py`
(`BM25.score`, `tokens`).

## Expected output

```
>>> # before: the questionnaire chunk for q026, scored over the token list
>>> reader.score(tokens("how many … how many"), i)
24.052
>>> # after: the same chunk, each distinct term once
>>> merge(...)  # terms are de-duplicated before scoring
>>> # the added page for q026 is no longer necessarily the tobacco questionnaire
```

## Risks

- **The screen may barely move.** The questionnaire matches 8 distinct terms of q026's 17, so
  de-duplication lowers its score without removing its overlap. If the addition set is unchanged,
  the finding is that the merge's page-selection rule, not the duplicate counting, is the cause -
  recorded, not worked around.
- **A test that pins too much.** The case must assert an ordering, not a score constant, so a
  later legitimate change to the scorer does not break it for the wrong reason.
- **Scope creep.** Fixing `corpus.BM25` itself would move the page baseline that 20 recorded runs
  were measured on; it is out of scope here and would need its own step and re-statement.
