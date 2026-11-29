# Generation run: step21-table-window

- Model: `qwen3.5:4b` (digest `d8b0f5e9760c`), prompt `s6-7`, temperature 0, num_ctx 4096, think False
- Corpus: **186 documents, 2669 pages** (222 OCR pages)
- Questions: 55 (55 in the set), cache off

## End-to-end latency (seconds per question, retries and condense included)

| n | p50 | p95 | min | max | mean | over 20 s | over 30 s |
|---|---|---|---|---|---|---|---|
| 55 | 16.3 | 58.4 | 4.8 | 732.3 | 33.2 | 21 | 8 |

Target: about 20 s for a short follow-up, 30 s+ acceptable for a deep or long question. Measured p50 **16.3 s**, p95 **58.4 s**.

Slowest questions: `q048` 732.3 s, `q044` 69.1 s, `q013` 68.0 s. A single stalled question moves the mean, not the p50/p95.

## How the questions were handled

| | count |
|---|---|
| status `not_found` | 7 |
| status `unverified` | 7 |
| status `verified` | 41 |
| route `followup` | 2 |
| route `normal` | 40 |
| route `table` | 13 |
| attempts 1 | 42 |
| attempts 2 | 13 |

## Scores (from eval/score.py on the same run.jsonl)

- citation: 41/48
- numeric: 41/43
- not-found (a): 5/6
- not-found (b): 47/48
- passed: 45/55

| id | split | type | seconds | route | attempts | citations | status |
|---|---|---|---|---|---|---|---|
| q001 | dev | fact | 11.6 | normal | 1 | 1 | verified |
| q002 | dev | fact | 17.6 | normal | 1 | 1 | verified |
| q003 | dev | fact | 23.3 | normal | 1 | 2 | verified |
| q004 | dev | fact | 13.7 | normal | 1 | 1 | verified |
| q005 | heldout | fact | 12.3 | normal | 1 | 1 | verified |
| q006 | dev | fact | 11.4 | normal | 1 | 1 | verified |
| q007 | heldout | fact | 12.6 | normal | 1 | 1 | verified |
| q008 | dev | exact | 15.3 | normal | 1 | 1 | verified |
| q009 | dev | exact | 12.2 | normal | 1 | 1 | verified |
| q010 | heldout | exact | 11.2 | normal | 1 | 1 | verified |
| q011 | dev | exact | 14.5 | normal | 1 | 1 | verified |
| q012 | heldout | exact | 28.8 | normal | 1 | 3 | verified |
| q013 | dev | summary | 68.0 | normal | 2 | 4 | verified |
| q014 | dev | summary | 23.1 | normal | 1 | 1 | verified |
| q015 | heldout | summary | 5.4 | normal | 1 | 0 | not_found |
| q016 | dev | comparison | 20.6 | normal | 1 | 1 | verified |
| q017 | dev | comparison | 24.8 | normal | 1 | 2 | verified |
| q018 | heldout | comparison | 19.0 | normal | 1 | 1 | verified |
| q019 | dev | notfound | 5.3 | normal | 1 | 0 | not_found |
| q020 | dev | notfound | 24.6 | normal | 2 | 1 | verified |
| q021 | dev | notfound | 6.8 | normal | 1 | 0 | not_found |
| q022 | heldout | notfound | 4.8 | normal | 1 | 0 | not_found |
| q023 | dev | followup | 16.3 | followup | 1 | 1 | verified |
| q024 | heldout | followup | 20.3 | followup | 1 | 1 | verified |
| q025 | dev | table | 25.8 | table | 2 | 0 | unverified |
| q026 | dev | table | 15.3 | table | 1 | 1 | verified |
| q027 | dev | table | 12.7 | table | 1 | 1 | verified |
| q028 | dev | table | 14.8 | table | 1 | 1 | verified |
| q029 | heldout | table | 18.0 | table | 1 | 1 | verified |
| q030 | heldout | table | 16.1 | table | 1 | 1 | verified |
| q031 | dev | number | 13.9 | table | 1 | 1 | verified |
| q032 | dev | number | 12.3 | normal | 1 | 1 | verified |
| q033 | dev | number | 17.0 | normal | 1 | 1 | verified |
| q034 | dev | exact | 11.6 | normal | 1 | 1 | verified |
| q035 | dev | number | 12.4 | normal | 1 | 1 | verified |
| q036 | dev | list | 25.7 | normal | 2 | 1 | verified |
| q037 | dev | number | 11.1 | normal | 1 | 1 | verified |
| q038 | dev | comparison | 19.4 | normal | 1 | 1 | verified |
| q039 | dev | exact | 53.6 | normal | 2 | 3 | unverified |
| q040 | dev | number | 36.6 | normal | 2 | 2 | verified |
| q041 | dev | exact | 15.3 | table | 1 | 1 | verified |
| q042 | dev | fact | 20.5 | table | 2 | 1 | unverified |
| q043 | dev | fact | 11.3 | normal | 1 | 1 | verified |
| q044 | dev | fact | 69.1 | normal | 2 | 4 | unverified |
| q045 | dev | number | 54.3 | normal | 2 | 3 | unverified |
| q046 | dev | table | 16.4 | table | 1 | 1 | verified |
| q047 | dev | table | 23.2 | table | 2 | 0 | unverified |
| q048 | dev | fact | 732.3 | normal | 2 | 0 | unverified |
| q049 | dev | fact | 29.4 | normal | 1 | 2 | verified |
| q050 | dev | list | 39.3 | table | 2 | 1 | verified |
| q051 | dev | fact | 20.2 | normal | 1 | 1 | verified |
| q052 | dev | summary | 34.3 | normal | 2 | 2 | verified |
| q053 | dev | notfound | 6.9 | table | 1 | 0 | not_found |
| q054 | dev | notfound | 4.9 | normal | 1 | 0 | not_found |
| q055 | dev | notfound | 6.9 | normal | 1 | 0 | not_found |
