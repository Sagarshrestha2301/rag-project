# Stage 1 screen: Step 23 table-chunk pass

Written by `scripts/screen-table-pass.py`; no model was called. The pages are the current index's, retrieved through the shipped `corpus.search` with the table route's settings (numeric window on), then merged by the shipped `retrieval.tables.merge`.

- Questions the router sends to `table`: **13** of 55
- Pages the pass adds: **26**; pages it displaces: **26**
- Gold page present before / after: **12** / **11**; kept when present: **11/12**
- `gold_quote` in the served passages before / after: **12** / **11**
- Gains: **none**; losses: **q046**
- Passage characters before / after: mean **8647** / **8391**, max **9483** / **9024**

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
| q028 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p6 | Das 1970 p6, Das 1970 p7, Das 1970 p2, Das 1970 p9, Das 1970 p5, Das 1970 p4 | A 2003 p94, nepal 2023 p53 | Das 1970 p5, Das 1970 p4 | yes | yes | yes | yes | 8574 | 8818 |
| q029 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p9 | Das 1970 p9, Das 1970 p4, Das 1970 p7, Das 1970 p6, Das 1970 p5, Das 1970 p3 | A 2003 p94, nepal 2023 p76 | Das 1970 p5, Das 1970 p3 | yes | yes | yes | yes | 8574 | 8115 |
| q030 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p6 | Das 1970 p6, Das 1970 p5, Das 1970 p2, Das 1970 p7, Das 1970 p4, A 2003 p94 | A 2003 p87, nepal 2023 p80 | Das 1970 p4, A 2003 p94 | yes | yes | yes | yes | 9483 | 7807 |
| q031 | 1970_Marahatta_Relating_Hydrological_Extremes_with_Area_A_Case_on_Extreme_F_W2121362616.pdf p2 | Marahatta 1970 p2, Bajracharya 1970 p3, Dhar 1960 p4, Adhikari 2008 p1, Marahatta 1970 p3, Marahatta 1970 p5 | Adhikari 1970 p6, nepal 2023 p73 | Marahatta 1970 p3, Marahatta 1970 p5 | yes | yes | yes | yes | 8326 | 8118 |
| q041 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p2 | Das 1970 p6, Das 1970 p2, Das 1970 p5, Das 1970 p7, Das 1970 p4, Das 1970 p9 | A 2003 p94, nepal 2023 p20 | Das 1970 p4, Das 1970 p9 | yes | yes | yes | yes | 9027 | 9024 |
| q042 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p1 | Das 1970 p1, Das 1970 p4, Adhikari 1970 p1, Das 1970 p7, Das 1970 p5, Sah 2019 p6 | A 2003 p94, Bhujel 2019 p1 | Das 1970 p5, Sah 2019 p6 | yes | yes | yes | yes | 8577 | 8672 |
| q046 | 1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf p2 | Das 1970 p5, Das 1970 p4, Das 1970 p6, Das 1970 p3, Das 1970 p7, Das 1970 p2 | A 2003 p90, Nepal 2003 p26 | Das 1970 p7, Das 1970 p2 | yes | no | yes | no | 8577 | 8571 |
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
| nepal 2023 p53 | 1903 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| nepal 2023 p76 | 1200 | 1203 | no | no |
| A 2003 p87 | 1179 | 1179 | no | no |
| nepal 2023 p80 | 457 | 457 | no | no |
| Adhikari 1970 p6 | 1200 | 1203 | no | no |
| nepal 2023 p73 | 1200 | 1200 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| nepal 2023 p20 | 1200 | 1656 | no | no |
| A 2003 p94 | 1200 | 1656 | no | no |
| Bhujel 2019 p1 | 1754 | 1656 | no | no |
| A 2003 p90 | 1200 | 1203 | no | no |
| Nepal 2003 p26 | 1200 | 1203 | no | no |
| Nepal 2003 p26 | 1200 | 1203 | no | no |
| Ghimire 2007 p8 | 1613 | 1656 | no | no |
| Devkota 1970 p6 | 1200 | 1203 | no | no |
| Unknown 1959 p2 | 1315 | 1656 | no | no |
| nepal 2023 p64 | 1129 | 1129 | no | no |
| Unknown 1951 p5 | 1230 | 830 | no | no |
