# Stage 1 screen: Step 24 table-chunk pass over distinct query terms

Written by `scripts/screen-table-pass.py`; no model was called. The pages are the current index's, retrieved through the shipped `corpus.search` with the table route's settings (numeric window on), then merged by the shipped `retrieval.tables.merge`.

Command (working tree = step 24's `merge()` scoring `list(dict.fromkeys(tokens(query)))`):

```
python scripts/screen-table-pass.py --out reports/table-distinct-terms-stage1-2026-12-09.md
table route: 13 questions
pages added: 26   displaced: 26   gold page kept: 11/12
quote covered 12 -> 11 of 13
added pages whose gold quote needs the numeric window: 0 of 26
```

The "before" numbers are step 23's screen over the old call site,
`reports/table-chunk-stage1-2026-12-09.md`, run with the same script and the same index.

## Compared with the step-23 screen (D-105's defect, fixed)

**What moved: 4 of the 13 questions.** Everything else is identical, question by question.

| id | added before (token list) | added after (distinct terms) | gold page | `gold_quote` |
|---|---|---|---|---|
| q028 | A 2003 p94, nepal 2023 p53 | A 2003 p94, nepal 2023 p56 | kept | kept |
| q030 | A 2003 p87, nepal 2023 p80 | nepal 2023 p20, nepal 2023 p56 | kept | kept |
| q042 | A 2003 p94, Bhujel 2019 p1 | A 2003 p94, PROCEEDINGS 2024 p68 | kept | kept |
| q046 | A 2003 p90, Nepal 2003 p26 | Ghimire 2007 p8, A 2003 p90 | **lost** (both runs) | **lost** (both runs) |
| q025, q026, q027, q029, q041 | unchanged - `A 2003 p94` still added | unchanged | kept | kept |
| q031, q047, q050, q053 | unchanged | unchanged | kept / not applicable | kept / not applicable |

- **Totals are unchanged:** 26 pages added, 26 displaced, gold page kept **11/12**,
  `gold_quote` **12 -> 11 of 13**, gains **none**, loss **q046**. Passage characters: mean
  **8,647 -> 8,409** (was 8,391), max **9,483 -> 9,024** (unchanged).
- **The distractor page is not removed.** `A 2003 p94` (the tobacco appendix questionnaire) is
  still added to **7** of the 13 table questions - q025, q026, q027, q028, q029, q041, q042 -
  exactly as before, and still as the first addition on each. Its **distinct**-term overlap with
  q026 is 8 of the question's 17 terms, so it wins on vocabulary even with each term counted once.
  That is the risk the step file names: the finding is that the pass's merge rule, not the
  duplicate counting, is what adds this page.
- **The defect was real and its effect is bounded:** it changed *which* leftover page three of the
  four questions received (q028's second page, q030's pair, q042's second page) and it moved
  q046 from `A 2003 p90, Nepal 2003 p26` to `Ghimire 2007 p8, A 2003 p90`, which raises q046's
  passage length from 8,571 to 8,984 characters. No gold page and no `gold_quote` changed hands:
  q046 was already losing its gold page and its quote before the change.
- **No numeric-window seam either way:** 0 of 26 added pages have their `gold_quote` inside the
  windowed rendering but not the plain one, before and after.

This screen says nothing about the score: whether the pass ships is D-104's question (step 23's
full run was 47/55 against 48/55 with not-found (a) falling), and no model was called here.

- Questions the router sends to `table`: **13** of 55
- Pages the pass adds: **26**; pages it displaces: **26**
- Gold page present before / after: **12** / **11**; kept when present: **11/12**
- `gold_quote` in the served passages before / after: **12** / **11**
- Gains: **none**; losses: **q046**
- Passage characters before / after: mean **8647** / **8409**, max **9483** / **9024**

## Stage 1b: the added pages and the numeric window seam

- Added pages measured: **26**
- Of those, the gold quote is inside the numeric-window rendering but not the plain one (`merge()`'s call today): **0**
- Inside both: **0**; inside neither: **26**

## Per question

| id | gold page(s) | BM25 pages | added | displaced | gold before | gold after | quote before | quote after | chars before | chars after |
|---|---|---|---|---|---|---|---|---|---|---|
| q025 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p2 | Das 1970 p6, Das 1970 p2, Das 1970 p1, Das 1970 p4, Das 1970 p7, Das 1970 p9 | A 2003 p94, Unknown 1951 p9 | Das 1970 p7, Das 1970 p9 | yes | yes | yes | yes | 8407 | 7951 |
| q026 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p6 | Das 1970 p6, Das 1970 p7, Das 1970 p9, Das 1970 p4, Das 1970 p2, Das 1970 p5 | A 2003 p94, Das 1970 p3 | Das 1970 p2, Das 1970 p5 | yes | yes | yes | yes | 9027 | 8818 |
| q027 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p6 | Das 1970 p6, Das 1970 p7, Das 1970 p9, Das 1970 p4, Das 1970 p2, Das 1970 p5 | A 2003 p94, Das 1970 p3 | Das 1970 p2, Das 1970 p5 | yes | yes | yes | yes | 9027 | 8818 |
| q028 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p6 | Das 1970 p6, Das 1970 p7, Das 1970 p2, Das 1970 p9, Das 1970 p5, Das 1970 p4 | A 2003 p94, nepal 2023 p56 | Das 1970 p5, Das 1970 p4 | yes | yes | yes | yes | 8574 | 8115 |
| q029 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p9 | Das 1970 p9, Das 1970 p4, Das 1970 p7, Das 1970 p6, Das 1970 p5, Das 1970 p3 | A 2003 p94, nepal 2023 p76 | Das 1970 p5, Das 1970 p3 | yes | yes | yes | yes | 8574 | 8115 |
| q030 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p6 | Das 1970 p6, Das 1970 p5, Das 1970 p2, Das 1970 p7, Das 1970 p4, A 2003 p94 | nepal 2023 p20, nepal 2023 p56 | Das 1970 p4, A 2003 p94 | yes | yes | yes | yes | 9483 | 8571 |
| q031 | 1970_Marahatta_Relating_Hydrological_Extremes_with_Area_A_Case_on_Extreme_F_W2121362616.pdf p2 | Marahatta 1970 p2, Bajracharya 1970 p3, Dhar 1960 p4, Adhikari 2008 p1, Marahatta 1970 p3, Marahatta 1970 p5 | Adhikari 1970 p6, nepal 2023 p73 | Marahatta 1970 p3, Marahatta 1970 p5 | yes | yes | yes | yes | 8326 | 8118 |
| q041 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p2 | Das 1970 p6, Das 1970 p2, Das 1970 p5, Das 1970 p7, Das 1970 p4, Das 1970 p9 | A 2003 p94, nepal 2023 p20 | Das 1970 p4, Das 1970 p9 | yes | yes | yes | yes | 9027 | 9024 |
| q042 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p1 | Das 1970 p1, Das 1970 p4, Adhikari 1970 p1, Das 1970 p7, Das 1970 p5, Sah 2019 p6 | A 2003 p94, PROCEEDINGS 2024 p68 | Das 1970 p5, Sah 2019 p6 | yes | yes | yes | yes | 8577 | 8427 |
| q046 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p2 | Das 1970 p5, Das 1970 p4, Das 1970 p6, Das 1970 p3, Das 1970 p7, Das 1970 p2 | Ghimire 2007 p8, A 2003 p90 | Das 1970 p7, Das 1970 p2 | yes | no | yes | no | 8577 | 8984 |
| q047 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p2 | Das 1970 p6, Das 1970 p7, Das 1970 p9, Das 1970 p2, Das 1970 p1, Das 1970 p4 | Nepal 2003 p26, Ghimire 2007 p8 | Das 1970 p1, Das 1970 p4 | yes | yes | yes | yes | 8125 | 8528 |
| q050 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p3 | Das 1970 p3, Das 1970 p1, Das 1970 p9, nd_1983_IFPRI_Annual_Rep p38, Adhikari 1970 p1, Das 1970 p4 | Devkota 1970 p6, Unknown 1959 p2 | Adhikari 1970 p1, Das 1970 p4 | yes | yes | yes | yes | 9027 | 8683 |
| q053 | - | nd_1984_IFPRI_Annual_Rep p18, National 2013 p78, nd_1984_IFPRI_Annual_Rep p17, non 2012 p28, A 2003 p38, Das 1970 p3 | nepal 2023 p64, Unknown 1951 p5 | A 2003 p38, Das 1970 p3 | no | no | no | no | 7657 | 7160 |

## Added pages, both renderings

| page | plain chars | windowed chars | quote in plain | quote in windowed |
|---|---|---|---|---|
| A 2003 p94 | 1200 | 1656 | no | no |
| Unknown 1951 p9 | 1200 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| Das 1970 p3 | 1903 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| Das 1970 p3 | 1903 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| nepal 2023 p56 | 1200 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| nepal 2023 p76 | 1200 | 1203 | no | no |
| nepal 2023 p20 | 1200 | 1656 | no | no |
| nepal 2023 p56 | 1200 | 1656 | no | no |
| Adhikari 1970 p6 | 1200 | 1203 | no | no |
| nepal 2023 p73 | 1200 | 1200 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| nepal 2023 p20 | 1200 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| PROCEEDINGS 2024 p68 | 1509 | 1656 | no | no |
| Ghimire 2007 p8 | 1613 | 1656 | no | no |
| A 2003 p90 | 1200 | 1203 | no | no |
| Nepal 2003 p26 | 1200 | 1203 | no | no |
| Ghimire 2007 p8 | 1613 | 1656 | no | no |
| Devkota 1970 p6 | 1200 | 1203 | no | no |
| Unknown 1959 p2 | 1315 | 1656 | no | no |
| nepal 2023 p64 | 1129 | 1129 | no | no |
| Unknown 1951 p5 | 1230 | 830 | no | no |
