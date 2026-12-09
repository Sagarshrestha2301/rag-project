# Why the table-chunk pass keeps adding the same page (2026-12-09)

Read-only diagnosis of the distractor seen in step 23's stage 1: across the 13 table-route
questions, `retrieval.tables.merge()` added the same page to seven of them. No code was changed,
no model was called, and nothing in the index was touched; every number below is reproducible
from `index/pages.json`, `index/chunks.jsonl`, `eval/questions.jsonl` and the shipped modules.

## The page

`2003_A_Study_on_the_Economics_of_Tobacco_in_Nepal_…`, **p. 94** (label in the record: `A 2003`).
Its table chunk is `…:p94-94:0269`: **2,283 characters / 340 tokens**, against a chunk average of
**140.7** tokens over the 1,129 table chunks. It is not a results table - it is the **survey
questionnaire** printed in the appendix:

```
Table 1 (no caption found) (rows 1-9 of 9) | units: none
How many people usually live and eat together in this household? .................... people
2. How many males and how many females?......... Males.......... Females
3. What amount of fa…
```

Nothing in it is about bamboo, rainfall, taboos or any of the questions that retrieve it.

## Why it scores

`retrieval.tables.merge()` scores the table chunks with the same `corpus.BM25` the page list
uses, and both of that scorer's design choices matter here.

**1. It counts a query term once per occurrence, not once per question.** `BM25.score` loops over
`query`, the *token list* `corpus.tokens()` returns, so a question that says "how many … how many"
adds `how` and `many` twice. On this chunk, for q026:

| term | tf on the chunk | idf | contribution |
|---|---|---|---|
| `how` | 12 | 3.83 | **7.62** |
| `many` | 4 | 3.65 | **5.14** |
| `the` | 18 | 1.22 | 2.61 |
| `in` | 14 | 1.20 | 2.46 (×3, because `in` occurs three times in the question) |
| `not` | 1 | 2.56 | 1.56 |
| `2` | 7 | 0.82 | 1.42 |

A questionnaire is the ideal target for that: it repeats `how`, `many`, `the`, `in`, `what` and
digits by construction, so 8 of the question's distinct terms land on one page, 12 times for one
of them. The length normalisation does fire - the chunk is 2.4× the average length, so its norm
factor is 3.09 - and it is still not enough against `tf=12`.

**2. `merge()` ranks chunks, but adds *pages*, and it skips pages the route already has.** So the
pass is not competing with the gold chunk at all. For q026, the five best table chunks are all on
Das pages already in the six passages; they are skipped as "already present", and the pass then
walks down the ranking to find two pages it can add. That turns a chunk ranked **6th of 1,129**
into the first addition - and in one case, q047, the second addition is a chunk ranked
**604th**, because the scan just keeps going until it has two new pages.

## What it looks like across the 13 table questions

Rank among the 1,129 table chunks, score, and the number of the question's distinct terms the
chunk contains, for what `merge()` actually adds:

| Question | Added pages (rank / score / matched terms) |
|---|---|
| q025 | A 2003 p94 (r6 / 18.08 / 7) ; Unknown 1951 p9 (r7 / 17.39 / 8) |
| q026 | **A 2003 p94** (r6 / 24.05 / 8) ; Das 1970 p3 (r7 / 22.59 / 7) |
| q027 | **A 2003 p94** (r6 / 22.49 / 7) ; Das 1970 p3 (r7 / 17.95 / 6) |
| q028 | **A 2003 p94** (r3 / 24.95 / 7) ; nepal 2023 p53 (r7 / 18.97 / 6) |
| q029 | **A 2003 p94** (r5 / 21.25 / 8) ; nepal 2023 p76 (r6 / 18.91 / 9) |
| q030 | A 2003 p87 (r2 / 26.25 / 4) ; nepal 2023 p80 (r4 / 23.57 / 4) |
| q031 | Adhikari 1970 p6 (r42 / 19.98 / 2) ; nepal 2023 p73 (r2 / 17.52 / 4) |
| q041 | **A 2003 p94** (r3 / 23.30 / 6) ; nepal 2023 p20 (r4 / 21.18 / 5) |
| q042 | **A 2003 p94** (r1 / 19.48 / 5) ; Bhujel 2019 p1 (r2 / 17.95 / 6) |
| q046 | A 2003 p90 (r2 / 23.27 / 6) ; Nepal 2003 p26 (r3 / 22.70 / 7) |
| q047 | Nepal 2003 p26 (r6 / 15.86 / 9) ; Ghimire 2007 p8 (**r604** / 15.52 / 3) |
| q050 | Devkota 1970 p6 (r1 / 26.16 / 8) ; Unknown 1959 p2 (r2 / 23.91 / 9) |
| q053 | nepal 2023 p64 (r1 / 17.56 / 6) ; Unknown 1951 p5 (r2 / 16.07 / 5) |

Seven questions add the same page; the other additions are from the tobacco study (p87, p90),
the labour-migrant recruitment-cost survey (p20, p53, p64, p73, p76, p80), a 1951 experimental
agriculture paper and a 1959 ecological paper. Across the 13 questions the best-scoring table
chunk reaches **17.6-67.2** (35.9-67.2 for the bamboo questions), i.e. up to three times what
the additions score; the pass never adds a page because it matched *better* than the evidence the
route already had, only because the better-matching pages were already in the passage list.

## What this says about the pass, and what a future attempt would need

The mechanism is not "the table route retrieves bad tables" - the tables it retrieves are the
right ones, and they are already in the passages. It is that a **page-level rerank by chunk
similarity, with pages already present removed from the pool, is a selection of leftovers**. Any
design that keeps that shape will surface whichever unrelated table page repeats the question's
function words most often.

The candidate fixes, in the order they are cheapest to measure (none implemented, each is a
proposal, not a result):

1. **Score table chunks over the question's distinct terms** (`set(terms)`), not its token list.
   One line at the `retrieval.tables` call site; it removes the duplicated-`in`/`how`/`many`
   effect, and would be measured with the same stage 1 screen before any run.
2. **Restrict the pass to documents the route already retrieved** - a table page can then only
   add evidence from a document the question is already about, which is the case D-070's
   diagnosis actually supported ("the gold page is rank 1; the rows are missing from the
   passage"). The tobacco questionnaire would be excluded by construction.
3. **Require a rare-term match** (for example one term with idf ≥ some threshold, or a question
   digit) rather than total overlap, so `how many` cannot carry a page on its own.
4. **Skip form-like chunks**: a chunk that is mostly numbered prompts (`1. … 2. …`) is a
   questionnaire, not a table of results, and the table chunker already labels its text
   ("Table 1 (no caption found) (rows 1-9 of 9)").

Given step 23's result (D-104), the honest position is that the *page-adding* idea is dead on
this corpus and only (2) keeps the idea alive in any form; (1) is worth measuring on its own
because it is a defect in how the shared scorer is called, not in the idea.

## Provenance

Recomputed for this note with inline scripts over the current `index/` and
`eval/questions.jsonl`: chunks and their BM25 from `retrieval.tables._reader()`, documents and
pages from `corpus.build()`, the added pages from `retrieval.tables.merge()` with
`CHAT_TABLE_RETRIEVAL=1`, and the per-term contributions from `corpus.BM25.score`'s own formula.
No model was called, and no file other than this report was written.
