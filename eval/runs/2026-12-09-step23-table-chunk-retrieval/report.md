# Generation run: step23-table-chunk-retrieval

- Model: `qwen3.5:4b` (digest `d8b0f5e9760c`), prompt `s6-8`, temperature 0, num_ctx 4096, think False
- Corpus: **186 documents, 2669 pages** (222 OCR pages)
- Questions: 55 (55 in the set), cache off

## End-to-end latency (seconds per question, retries and condense included)

| n | p50 | p95 | min | max | mean | over 20 s | over 30 s |
|---|---|---|---|---|---|---|---|
| 55 | 13.2 | 54.6 | 3.0 | 69.1 | 18.0 | 15 | 6 |

Target: about 20 s for a short follow-up, 30 s+ acceptable for a deep or long question. Measured p50 **13.2 s**, p95 **54.6 s**.

Slowest questions: `q013` 69.1 s, `q044` 65.0 s, `q048` 61.6 s. A single stalled question moves the mean, not the p50/p95.

## How the questions were handled

| | count |
|---|---|
| status `not_found` | 6 |
| status `unverified` | 4 |
| status `verified` | 45 |
| route `followup` | 2 |
| route `normal` | 40 |
| route `table` | 13 |
| attempts 1 | 44 |
| attempts 2 | 11 |

## Scores (from eval/score.py on the same run.jsonl)

- citation: 43/48
- numeric: 40/43
- not-found (a): 4/6
- not-found (b): 47/48
- passed: 47/55

| id | split | type | seconds | route | attempts | citations | status |
|---|---|---|---|---|---|---|---|
| q001 | dev | fact | 13.2 | normal | 1 | 1 | verified |
| q002 | dev | fact | 18.6 | normal | 1 | 1 | verified |
| q003 | dev | fact | 20.8 | normal | 1 | 2 | verified |
| q004 | dev | fact | 16.1 | normal | 1 | 1 | verified |
| q005 | heldout | fact | 9.5 | normal | 1 | 1 | verified |
| q006 | dev | fact | 13.8 | normal | 1 | 1 | verified |
| q007 | heldout | fact | 10.8 | normal | 1 | 1 | verified |
| q008 | dev | exact | 13.8 | normal | 1 | 1 | verified |
| q009 | dev | exact | 9.7 | normal | 1 | 1 | verified |
| q010 | heldout | exact | 8.6 | normal | 1 | 1 | verified |
| q011 | dev | exact | 11.7 | normal | 1 | 1 | verified |
| q012 | heldout | exact | 27.8 | normal | 1 | 3 | verified |
| q013 | dev | summary | 69.1 | normal | 2 | 4 | verified |
| q014 | dev | summary | 19.6 | normal | 1 | 1 | verified |
| q015 | heldout | summary | 3.3 | normal | 1 | 0 | not_found |
| q016 | dev | comparison | 18.2 | normal | 1 | 1 | verified |
| q017 | dev | comparison | 23.6 | normal | 1 | 2 | verified |
| q018 | heldout | comparison | 16.4 | normal | 1 | 1 | verified |
| q019 | dev | notfound | 3.7 | normal | 1 | 0 | not_found |
| q020 | dev | notfound | 22.3 | normal | 2 | 1 | verified |
| q021 | dev | notfound | 4.9 | normal | 1 | 0 | not_found |
| q022 | heldout | notfound | 3.1 | normal | 1 | 0 | not_found |
| q023 | dev | followup | 13.5 | followup | 1 | 1 | verified |
| q024 | heldout | followup | 16.6 | followup | 1 | 1 | verified |
| q025 | dev | table | 12.4 | table | 1 | 1 | verified |
| q026 | dev | table | 11.9 | table | 1 | 1 | verified |
| q027 | dev | table | 10.0 | table | 1 | 1 | verified |
| q028 | dev | table | 11.5 | table | 1 | 1 | verified |
| q029 | heldout | table | 11.0 | table | 1 | 1 | verified |
| q030 | heldout | table | 12.9 | table | 1 | 1 | verified |
| q031 | dev | number | 10.7 | table | 1 | 1 | verified |
| q032 | dev | number | 10.9 | normal | 1 | 1 | verified |
| q033 | dev | number | 14.0 | normal | 1 | 1 | verified |
| q034 | dev | exact | 8.9 | normal | 1 | 1 | verified |
| q035 | dev | number | 10.6 | normal | 1 | 1 | verified |
| q036 | dev | list | 20.4 | normal | 2 | 1 | verified |
| q037 | dev | number | 8.9 | normal | 1 | 1 | verified |
| q038 | dev | comparison | 14.8 | normal | 1 | 1 | verified |
| q039 | dev | exact | 48.3 | normal | 2 | 3 | unverified |
| q040 | dev | number | 40.3 | normal | 2 | 2 | verified |
| q041 | dev | exact | 13.0 | table | 1 | 1 | verified |
| q042 | dev | fact | 10.0 | table | 1 | 1 | verified |
| q043 | dev | fact | 8.7 | normal | 1 | 1 | verified |
| q044 | dev | fact | 65.0 | normal | 2 | 4 | unverified |
| q045 | dev | number | 51.6 | normal | 2 | 3 | unverified |
| q046 | dev | table | 22.2 | table | 1 | 1 | verified |
| q047 | dev | table | 11.6 | table | 1 | 1 | verified |
| q048 | dev | fact | 61.6 | normal | 2 | 3 | verified |
| q049 | dev | fact | 22.5 | normal | 1 | 2 | verified |
| q050 | dev | list | 25.1 | table | 2 | 1 | verified |
| q051 | dev | fact | 14.0 | normal | 1 | 1 | verified |
| q052 | dev | summary | 23.2 | normal | 2 | 2 | verified |
| q053 | dev | notfound | 7.1 | table | 2 | 0 | unverified |
| q054 | dev | notfound | 3.0 | normal | 1 | 0 | not_found |
| q055 | dev | notfound | 4.3 | normal | 1 | 0 | not_found |
