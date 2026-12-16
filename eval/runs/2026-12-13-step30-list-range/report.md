# Generation run: step30-list-range

- Model: `qwen3.5:4b` (digest `d8b0f5e9760c`), prompt `s6-11`, temperature 0, num_ctx 4096, think False
- Corpus: **186 documents, 2669 pages** (222 OCR pages)
- Questions: 55 (55 in the set), cache off

## End-to-end latency (seconds per question, retries and condense included)

| n | p50 | p95 | min | max | mean | over 20 s | over 30 s |
|---|---|---|---|---|---|---|---|
| 55 | 14.6 | 54.8 | 4.2 | 66.5 | 18.9 | 16 | 7 |

Target: about 20 s for a short follow-up, 30 s+ acceptable for a deep or long question. Measured p50 **14.6 s**, p95 **54.8 s**.

Slowest questions: `q013` 66.5 s, `q044` 64.8 s, `q048` 63.2 s. A single stalled question moves the mean, not the p50/p95.

## How the questions were handled

| | count |
|---|---|
| status `not_found` | 7 |
| status `unverified` | 4 |
| status `verified` | 44 |
| route `followup` | 2 |
| route `normal` | 40 |
| route `table` | 13 |
| attempts 1 | 44 |
| attempts 2 | 11 |

## Scores (from eval/score.py on the same run.jsonl)

- citation: 44/48
- numeric: 41/43
- not-found (a): 5/6
- not-found (b): 47/48
- passed: 48/55

| id | split | type | seconds | route | attempts | citations | status |
|---|---|---|---|---|---|---|---|
| q001 | dev | fact | 15.3 | normal | 1 | 1 | verified |
| q002 | dev | fact | 19.9 | normal | 1 | 1 | verified |
| q003 | dev | fact | 21.9 | normal | 1 | 2 | verified |
| q004 | dev | fact | 16.4 | normal | 1 | 1 | verified |
| q005 | heldout | fact | 9.5 | normal | 1 | 1 | verified |
| q006 | dev | fact | 13.7 | normal | 1 | 1 | verified |
| q007 | heldout | fact | 11.7 | normal | 1 | 1 | verified |
| q008 | dev | exact | 13.3 | normal | 1 | 1 | verified |
| q009 | dev | exact | 10.5 | normal | 1 | 1 | verified |
| q010 | heldout | exact | 9.8 | normal | 1 | 1 | verified |
| q011 | dev | exact | 12.4 | normal | 1 | 1 | verified |
| q012 | heldout | exact | 27.2 | normal | 1 | 3 | verified |
| q013 | dev | summary | 66.5 | normal | 2 | 4 | verified |
| q014 | dev | summary | 20.5 | normal | 1 | 1 | verified |
| q015 | heldout | summary | 5.0 | normal | 1 | 0 | not_found |
| q016 | dev | comparison | 17.9 | normal | 1 | 1 | verified |
| q017 | dev | comparison | 21.8 | normal | 1 | 2 | verified |
| q018 | heldout | comparison | 17.2 | normal | 1 | 1 | verified |
| q019 | dev | notfound | 5.0 | normal | 1 | 0 | not_found |
| q020 | dev | notfound | 21.4 | normal | 2 | 1 | verified |
| q021 | dev | notfound | 6.1 | normal | 1 | 0 | not_found |
| q022 | heldout | notfound | 4.5 | normal | 1 | 0 | not_found |
| q023 | dev | followup | 14.3 | followup | 1 | 1 | verified |
| q024 | heldout | followup | 17.2 | followup | 1 | 1 | verified |
| q025 | dev | table | 13.1 | table | 1 | 1 | verified |
| q026 | dev | table | 13.6 | table | 1 | 1 | verified |
| q027 | dev | table | 11.4 | table | 1 | 1 | verified |
| q028 | dev | table | 13.1 | table | 1 | 1 | verified |
| q029 | heldout | table | 16.1 | table | 1 | 1 | verified |
| q030 | heldout | table | 13.8 | table | 1 | 1 | verified |
| q031 | dev | number | 12.0 | table | 1 | 1 | verified |
| q032 | dev | number | 10.7 | normal | 1 | 1 | verified |
| q033 | dev | number | 15.4 | normal | 1 | 1 | verified |
| q034 | dev | exact | 10.3 | normal | 1 | 1 | verified |
| q035 | dev | number | 11.0 | normal | 1 | 1 | verified |
| q036 | dev | list | 22.5 | normal | 2 | 1 | verified |
| q037 | dev | number | 9.1 | normal | 1 | 1 | verified |
| q038 | dev | comparison | 14.8 | normal | 1 | 1 | verified |
| q039 | dev | exact | 48.1 | normal | 2 | 3 | unverified |
| q040 | dev | number | 34.2 | normal | 2 | 2 | verified |
| q041 | dev | exact | 14.6 | table | 1 | 1 | verified |
| q042 | dev | fact | 11.3 | table | 1 | 1 | verified |
| q043 | dev | fact | 10.9 | normal | 1 | 1 | verified |
| q044 | dev | fact | 64.8 | normal | 2 | 4 | unverified |
| q045 | dev | number | 51.3 | normal | 2 | 3 | unverified |
| q046 | dev | table | 16.1 | table | 1 | 1 | verified |
| q047 | dev | table | 21.9 | table | 2 | 1 | verified |
| q048 | dev | fact | 63.2 | normal | 2 | 3 | verified |
| q049 | dev | fact | 23.8 | normal | 1 | 2 | verified |
| q050 | dev | list | 33.6 | table | 2 | 1 | unverified |
| q051 | dev | fact | 17.2 | normal | 1 | 1 | verified |
| q052 | dev | summary | 25.7 | normal | 2 | 2 | verified |
| q053 | dev | notfound | 6.1 | table | 1 | 0 | not_found |
| q054 | dev | notfound | 4.2 | normal | 1 | 0 | not_found |
| q055 | dev | notfound | 6.1 | normal | 1 | 0 | not_found |
