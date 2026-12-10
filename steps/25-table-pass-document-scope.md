# Step 25: restrict the table pass to documents the route already retrieved (D-105 option 2)

**Goal:** measure D-105's second candidate fix - a table chunk may only add a page whose
**document** the route already retrieved - with the no-model screen, and stop early if the
restriction leaves nothing to add.

**Needs approval to start:** yes - **no start line yet.** `APPROVALS.md` has no step-25 row, so
**no task below may be started.** Add `2026-12-09 | start | step 25 | owner` to `APPROVALS.md`
(committed with an `OWNER:` message) before the first task, or say so in chat and the line can be
drafted for you.

## Why

Steps 23 and 24 measured the table pass twice without a model and it did not move: the pass still
adds **26** pages, displaces **26**, keeps the gold page **11/12**, and drops `gold_quote` coverage
**12/13 -> 11/13**; the step-24 change fixed the duplicate-term scoring (D-106) and left the same
`2003_A_Study_on_the_Economics_of_Tobacco_in_Nepal…` p. 94 questionnaire as the **first** addition
for **7 of the 13** table-route questions. D-105 named the surviving cause: `merge()` ranks
**chunks** but adds **pages**, and it only refuses pages it already has - so a chunk ranked 6th of
1,129 (or 604th) becomes a new page from a document the route never asked for.

D-105's option 2 is the shape D-070's original diagnosis supported: give the model a **different
page of a document it is already reading**, not a page of a new document. That is a narrow change
to one predicate in `merge()` and it is measurable in minutes. What it cannot do is invent
evidence: if no document the route retrieved has a matching table chunk, the pass adds nothing, and
that outcome is just as informative as a gain - it would mean the page-adding idea is dead on this
corpus and `retrieval/tables.py` should be deleted rather than shipped off.

## Tasks

1. **Measure the headroom before changing anything.** For each of the 13 table-route questions,
   take the route's own hits (`corpus.search`, the same `k` the screen already uses) and record,
   for each of the 26 pages the step-24 screen adds, whether its `file` is a document already in
   those hits. Report the count per question and the total, plus how many of the 26 are the
   questionnaire page. No code change in this task; an inline reader over `index/chunks.jsonl` plus
   the existing screen output is enough, and the numbers go in the report.
2. **Decision point.** If the headroom is **zero** (no addition comes from an already-retrieved
   document), stop here: record the measurement, do not change `merge()`, and propose deleting the
   pass under D-104. Tasks 3-4 are then not done and the step says so.
3. **If the headroom is not zero:** in `retrieval/tables.py`, make `merge()` refuse a chunk whose
   `file` is not among the `doc`s of `hits`, with the reason in the docstring (D-105 option 2: the
   pass may re-read a document the route chose, never introduce a new one). Keep everything else -
   distinct terms, the `SLOTS` budget, the page-level `present` check, the flag - unchanged. The
   flag stays off; the live pipeline is still step 22's.
4. **Test** in `retrieval/test_tables.py`: a chunk on a document **not** in `hits` is never added,
   even when it scores highest; a chunk on a second page of a document that **is** in `hits` is
   added; the result is still at most `k` long and unchanged when the flag is off. Assert ordering
   and membership, not score constants.
5. **Screen after**, with the same unchanged command
   (`python scripts/screen-table-pass.py --out reports/table-pass-doc-scope-2026-12-09.md`), and
   compare question by question against both `reports/table-chunk-stage1-2026-12-09.md` (step 23)
   and `reports/table-distinct-terms-stage1-2026-12-09.md` (step 24). Report pages added and
   displaced, gold page kept, quote coverage, and - the new column this step needs - **how many
   added pages share a document with a page they displaced**, because replacing a document's page
   with another of its pages is not the same result as adding a document.
6. **Docs:** `STATUS.md` (step row, log line, measured facts), `TRACKER.md`, and a PROPOSED D-107
   recording the measured effect. **No `EVAL.md` row**: no model is called in this step.

## Definition of done

- [x] The headroom is measured per question and reported: of the 26 added pages, how many belong
      to a document the route already retrieved
- [x] Either `merge()` refuses chunks from unretrieved documents, documented at the predicate, or
      the step records that the headroom was zero and no change was made
- [x] `retrieval/test_tables.py` passes with a case for an unretrieved-document chunk and one for a
      second page of a retrieved document
- [ ] The screen is run after the change with the command in the report, and the numbers are
      compared against the step-23 and step-24 screens question by question
- [ ] The report states whether the gold page and the `gold_quote` survive where they did before,
      and how many additions displaced a page of their own document
- [ ] `STATUS.md` and `TRACKER.md` are updated and PROPOSED D-107 records the measured effect
- [ ] No full run is claimed and no `EVAL.md` row is claimed; the flag is still off

## What this step does NOT decide

Whether the table pass ships. Step 23 measured it at **47/55** against **48/55** with
`not-found (a)` falling **5/6 -> 4/6**, and `eval/gate.py` exited 1; D-104 proposes closing it. This
step asks one narrower question: **does restricting the pass to documents the route already
retrieved leave it anything to add, and does that survive the gold page and the `gold_quote`?** A
gain here would still need its own full run and its own approval before the flag could be turned
on. A zero is a reason to delete, and deleting is the owner's decision, not this step's.

## Context to read

`AGENTS.md`, `STATUS.md` (steps 23-25 entries), `DECISIONS.md` D-069, D-070, D-103, D-104, D-105,
D-106, `reports/table-chunk-stage1-2026-12-09.md`,
`reports/table-distinct-terms-stage1-2026-12-09.md`,
`reports/table-pass-distractor-2026-12-09.md`, `retrieval/tables.py`, `retrieval/test_tables.py`,
`scripts/screen-table-pass.py`, `corpus.py` (`search`, `BM25.score`, `tokens`, `context_for`).

## Expected output

```
>>> # before: merge() adds a page from a document the route never returned
>>> [hit["doc"] for hit in hits]                      # the Das paper's pages only
['2005_Das_…', '2005_Das_…', '2005_Das_…']
>>> [hit["doc"] for hit in merged[-2:]]               # today's additions
['2003_A_Study_on_the_Economics_of_Tobacco_in_Nepal…', '1959_Ecology_…']
>>> # after: a chunk whose document is not in hits is skipped
>>> [hit["doc"] for hit in merged[len(hits) - len(added):]]
['2005_Das_…']                                        # a later page of the same paper
```

The numbers above are illustrative of the shape, **not measurements**; task 1 produces the real
ones.

## Risks

- **The headroom may be zero.** Then the pass adds nothing at all and the honest conclusion is that
  D-104's rejection stands and the module should go. That is a result, not a failure; it must not be
  worked around by loosening the predicate to "document in the top 20" or by keeping a new document
  when nothing else is found.
- **A same-document swap can still lose a gold page.** Replacing a document's page 5 with its page
  9 keeps the document but can drop the answer page, which is step 23's q046 failure in a new
  disguise. The report's displaced-page column is what catches it, so it is not optional.
- **Silent no-op.** If the restriction removes all additions, `merge()` returns its input unchanged
  and every eval would look exactly like the baseline - which is why the flag stays off and the
  screen, not a run, is the evidence here.
- **Scope creep.** Do not re-tune `corpus.BM25`, the numeric window (step 21), the prompt, the
  corpus or the index; none of them is in question, and the first would move 20 recorded runs.
