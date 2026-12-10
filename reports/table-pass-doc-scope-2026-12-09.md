# Step 25: restricting the table pass to documents the route already retrieved

Written for Step 25 (D-105 option 2). **Task 1 only so far** - the headroom measurement,
with no code change and no model call. The post-change screen (task 5) and its comparison
against the step-23/step-24 screens are not in this file yet.

## Task 1: headroom, measured 2026-12-10

**Question:** of the 26 pages the table pass adds across the 13 table-route questions, how
many belong to a document the route itself already returned? A zero would mean the
restriction leaves nothing to add and `merge()` must not be changed (task 2).

**Method (no code change, no model):** one inline reader over the live index, run from the
repository root with `.venv/Scripts/python.exe`:

- the 13 questions are the ones `generation.router.route()` sends to `table`;
- the route's own hits are `corpus.search(index, question, k=route["k"],
  cover=route["list"], numbers=corpus.numbers_enabled())` - the screen's call, with the
  shipped numeric-window default;
- the additions are `retrieval.tables.merge(..., k=route["k"])` with `CHAT_TABLE_RETRIEVAL=1`
  set for the call exactly as `scripts/screen-table-pass.py` does;
- an added page is **same-document** when `hit["doc"]` is among the `doc`s of the route's
  own hits, and **questionnaire** when it is page 94 of
  `2003_A_Study_on_the_Economics_of_Tobacco_in_Nepal_73b44278_13cf_5efc_8ce4.pdf`.

The added pages reproduce the step-24 screen **exactly**: **26 additions, 26 displacements**
and the same pages per question (`reports/table-distinct-terms-stage1-2026-12-09.md`).

### Result

| Measure | Count |
|---|---|
| Table-route questions | 13 |
| Pages added | **26** |
| Added pages whose **document** is among the route's own hits | **2 of 26 (7.7%)** |
| Added pages that introduce a document the route never returned | **24 of 26** |
| Added pages that are the `A 2003 p94` questionnaire | **7 of 26** |

**The headroom is not zero, so tasks 3-4 are in scope** - but it is two pages, and both are
the same paper's later page (q026 and q027 each get `Das 1970 p3`). Every other addition in
the step-24 screen is a new document.

### Per question

| id | route `k` | added | same-document additions | the other addition(s) |
|---|---|---|---|---|
| q025 | 6 | 2 | 0 | A 2003 p94, Unknown 1951 p9 |
| q026 | 6 | 2 | 1 (`Das 1970 p3`) | A 2003 p94 |
| q027 | 6 | 2 | 1 (`Das 1970 p3`) | A 2003 p94 |
| q028 | 6 | 2 | 0 | A 2003 p94, nepal 2023 p56 |
| q029 | 6 | 2 | 0 | A 2003 p94, nepal 2023 p76 |
| q030 | 6 | 2 | 0 | nepal 2023 p20, nepal 2023 p56 |
| q031 | 6 | 2 | 0 | Adhikari 1970 p6, nepal 2023 p73 |
| q041 | 6 | 2 | 0 | A 2003 p94, nepal 2023 p20 |
| q042 | 6 | 2 | 0 | A 2003 p94, PROCEEDINGS 2024 p68 |
| q046 | 6 | 2 | 0 | Ghimire 2007 p8, A 2003 p90 |
| q047 | 6 | 2 | 0 | Nepal 2003 p26, Ghimire 2007 p8 |
| q050 | 6 | 2 | 0 | Devkota 1970 p6, Unknown 1959 p2 |
| q053 | 6 | 2 | 0 | nepal 2023 p64, Unknown 1951 p5 |

Notes on the two exceptions and the questionnaire:

- **q026 / q027** are the only questions that would keep an addition: both already read six
  pages of `1970_Das_…_bamboos_…`, so `Das 1970 p3` is a seventh page of a document the
  route chose. This is the shape the step file wants ("a different page of a document it is
  already reading").
- **The questionnaire is not an edge case**: 7 of the 13 questions add `A 2003 p94`, and its
  document is in the route's hits for **only q030 and q053** - and in those two the pass adds
  `nepal 2023` / `Unknown` pages instead, not the questionnaire. So the restriction removes
  the distractor in all seven questions where it appears.
- **Limitation, stated plainly:** this measures the *current* 26 additions. It does not
  predict the post-change set, because `merge()` keeps scanning ranked chunks and may fall
  through to lower-ranked chunks of retrieved documents once the new predicate rejects the
  rest. That set is what task 5's screen must measure; no post-change number is claimed here.

### Decision point (task 2)

Headroom **2 of 26**, not zero: do **not** stop. Task 3 (the `merge()` predicate), task 4
(the two tests) and task 5 (the screen after) still apply. The flag stays off and no model
will be called, so no `EVAL.md` row and no full run is due.
