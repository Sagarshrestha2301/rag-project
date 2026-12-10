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

## Task 3: the predicate, measured 2026-12-10

`retrieval.tables.merge()` now builds `docs = {hit["doc"] for hit in hits}` before the
ranking loop and skips any table chunk whose `file` is not in it:

```python
chunk = chunks[position]
if chunk["file"] not in docs:
    continue          # Step 25 / D-105 option 2: re-read a chosen document, never add one
key = (chunk["file"], int(chunk["page_start"]))
if key in present:
    continue
```

Everything else is untouched: distinct query terms (Step 24), the `SLOTS` budget, the
page-level `present` check, the `by_page`/empty-text skips and the flag. The reason is in
the function docstring, and the module docstring says the pass never introduces a document.

**The live pipeline is unchanged:** the flag check still runs before any chunk is read, so
`merge()` with `CHAT_TABLE_RETRIEVAL` off returns its input untouched, and the shipped
pipeline remains step 22's.

## Task 4: the tests, measured 2026-12-10

`retrieval/test_tables.py` is **14/14** (was 12/12). Two cases were added:

- `a_chunk_from_an_unretrieved_document_is_never_added` - the highest-scoring table chunk
  (the page the questionnaire case adds) is refused when its document is not in `hits`;
  the result is the input list, unchanged.
- `a_second_page_of_a_retrieved_document_is_added` - a chunk on page 6 of the Das paper is
  added when the route's hits are a different page of the same paper.

Three existing cases were re-fixtured so they still test what they claim under the new
predicate, not the predicate by accident: `a matching table chunk adds its page` and `a page
with no indexed text is skipped` now take a hits list from the chunk's own document, and the
distinct-terms case gives its two candidate documents a later page each in `hits` so the
scoring rule - not the scope - is what decides between them. `the list stays at k` and
`the hit is copied, not mutated` were already compatible and are unchanged.

```
python retrieval/test_tables.py
  PASS  flag off leaves the hits alone
  PASS  a matching table chunk adds its page
  PASS  a page already in the list is not duplicated
  PASS  the merged list stays at k
  PASS  a page with no indexed text is skipped
  PASS  a chunk from an unretrieved document is never added
  PASS  a second page of a retrieved document is added
  PASS  a repeated question word cannot promote a chunk
  PASS  a missing chunk file changes nothing
  PASS  the content flag off leaves the passages alone
  PASS  a page with a table gains its rows
  PASS  a page without a table is unchanged
  PASS  the rows are capped
  PASS  the hit is copied, not mutated

all 14 cases pass
```

## Task 5: the screen after the change, measured 2026-12-10

The unchanged command from the step file, with no model:

```
python scripts/screen-table-pass.py --out reports/table-pass-doc-scope-2026-12-09.md
table route: 13 questions
pages added: 17   displaced: 17   gold page kept: 11/12
quote covered 12 -> 11 of 13
added pages whose gold quote needs the numeric window: 0 of 17
wrote reports/table-pass-doc-scope-2026-12-09.md
```

### Totals, before and after

| Measure | Step 23 screen | Step 24 screen | **After (Step 25)** |
|---|---|---|---|
| Pages added | 26 | 26 | **17** |
| Pages displaced | 26 | 26 | **17** |
| Gold page present before / after | 12 / 11 | 12 / 11 | 12 / 11 |
| Gold page kept when present | 11/12 | 11/12 | **11/12** |
| `gold_quote` before / after | 12 / 11 | 12 / 11 | 12 / 11 |
| Gains | none | none | **none** |
| Losses | q046 | q046 | **q046** |
| Passage chars, mean | 8,647 | 8,409 | **8,709** |
| Passage chars, max | 9,483 | 9,024 | **9,277** |
| Added pages needing the numeric window | 0 | 0 | 0 |

### Question by question, against the step-24 screen

Every one of the 13 questions changes its added pages, because the chunks that used to come
from unrelated documents are now skipped and `merge()` keeps scanning to lower-ranked chunks
of the documents the route chose.

| id | added, step 24 | added, after | displaced, step 24 | displaced, after | swap of the same document? |
|---|---|---|---|---|---|
| q025 | A 2003 p94, Unknown 1951 p9 | Das 1970 p3 | Das 1970 p7, p9 | Das 1970 p9 | yes |
| q026 | A 2003 p94, Das 1970 p3 | Das 1970 p3 | Das 1970 p2, p5 | Das 1970 p5 | yes |
| q027 | A 2003 p94, Das 1970 p3 | Das 1970 p3 | Das 1970 p2, p5 | Das 1970 p5 | yes |
| q028 | A 2003 p94, nepal 2023 p56 | Das 1970 p3 | Das 1970 p5, p4 | Das 1970 p4 | yes |
| q029 | A 2003 p94, nepal 2023 p76 | Das 1970 p2 | Das 1970 p5, p3 | Das 1970 p3 | yes |
| q030 | nepal 2023 p20, p56 | A 2003 p87, p90 | Das 1970 p4, A 2003 p94 | Das 1970 p4, A 2003 p94 | yes (both) |
| q031 | Adhikari 1970 p6, nepal 2023 p73 | Bajracharya 1970 p2 | Marahatta 1970 p3, p5 | Marahatta 1970 p5 | **no** |
| q041 | A 2003 p94, nepal 2023 p20 | Das 1970 p3 | Das 1970 p4, p9 | Das 1970 p9 | yes |
| q042 | A 2003 p94, PROCEEDINGS 2024 p68 | Das 1970 p3, p9 | Das 1970 p5, Sah 2019 p6 | Das 1970 p5, Sah 2019 p6 | yes (one of two) |
| q046 | Ghimire 2007 p8, A 2003 p90 | Das 1970 p9 | Das 1970 p7, p2 (**gold**) | Das 1970 p2 (**gold**) | yes |
| q047 | Nepal 2003 p26, Ghimire 2007 p8 | Das 1970 p3 | Das 1970 p1, p4 | Das 1970 p4 | yes |
| q050 | Devkota 1970 p6, Unknown 1959 p2 | Das 1970 p2, p6 | Adhikari 1970 p1, Das 1970 p4 | Adhikari 1970 p1, Das 1970 p4 | yes (one of two) |
| q053 | nepal 2023 p64, Unknown 1951 p5 | A 2003 p90, p40 | A 2003 p38, Das 1970 p3 | A 2003 p38, Das 1970 p3 | yes (one of two) |

The step-23 screen differs from the step-24 one on four questions only (q028, q030, q042,
q046 - D-106); against the step-23 screen the "before" column for those four is
`A 2003 p94 + nepal 2023 p53` (q028), `A 2003 p87 + nepal 2023 p80` (q030),
`A 2003 p94 + Bhujel 2019 p1` (q042) and `A 2003 p90 + Nepal 2003 p26` (q046). The after
column is the same for all three comparisons.

### The step file's new column: additions that displaced their own document

**16 of 17** added pages replace a page of their **own** document. The exception is
**q031**, whose single addition is `Bajracharya 1970 p2` - a page of a document the route
returned (p3) - while the displaced page, `Marahatta 1970 p5`, is a different document. So
the pass now behaves as D-105 option 2 intended on 12 of 13 questions: same document, new
page.

### What survived and what did not

- **The questionnaire distractor is gone.** `A 2003 p94` no longer appears in any table
  question's additions; the two `A 2003` additions that remain (q030 p87/p90, q053 p40/p90)
  are pages of a document those questions' routes did return.
- **The gold page and the `gold_quote` do not move:** **11/12 kept** and **12 -> 11 of 13**,
  exactly as in steps 23 and 24, with **q046** the only loss in both.
- **No gain either:** no question's `gold_quote` enters the passages that did not have it.
- **The step file's second risk is real and visible:** q046's swap is a **same-document
  swap that displaces its own gold page** (`Das 1970 p2`). It failed this way before, so
  nothing new is lost - but it shows that restricting the pass cannot repair q046, because
  the route's own sixth hit is the gold page and the pass always displaces the tail.
- **Passages are longer again:** mean **8,709** vs the step-24 screen's 8,409 (pre-change
  8,647), max **9,277** vs 9,024. Nothing was truncated (max stays under the 9,483
  pre-change figure), but the pass no longer shrinks the prompt.

### What this does and does not say

This screen is **not** a score. It says the restriction does exactly what it was asked to
do - no new documents, no distractor, same-document swaps on 12 of 13 questions - and that
it moves no gold page and no gold quote relative to the step-23/24 screens. Whether reading
17 pages of chosen documents answers better than 26 pages of which 24 were unrelated is a
model question and needs its own approved full run; the flag stays off until then.
