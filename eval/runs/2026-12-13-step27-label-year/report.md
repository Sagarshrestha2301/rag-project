# Generation run: step27-label-year

- Model: `qwen3.5:4b` (digest `d8b0f5e9760c`), prompt `s6-9`, temperature 0, num_ctx 4096, think False
- Corpus: **186 documents, 2669 pages** (222 OCR pages)
- Questions: 55 (55 in the set), cache off

## End-to-end latency (seconds per question, retries and condense included)

| n | p50 | p95 | min | max | mean | over 20 s | over 30 s |
|---|---|---|---|---|---|---|---|
| 55 | 16.4 | 67.4 | 4.5 | 76.3 | 21.5 | 20 | 7 |

Target: about 20 s for a short follow-up, 30 s+ acceptable for a deep or long question. Measured p50 **16.4 s**, p95 **67.4 s**.

Slowest questions: `q013` 76.3 s, `q048` 74.8 s, `q044` 73.1 s. A single stalled question moves the mean, not the p50/p95.

## How the questions were handled

| | count |
|---|---|
| status `not_found` | 7 |
| status `unverified` | 3 |
| status `verified` | 45 |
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
| q001 | dev | fact | 16.4 | normal | 1 | 1 | verified |
| q002 | dev | fact | 20.0 | normal | 1 | 1 | verified |
| q003 | dev | fact | 24.1 | normal | 1 | 2 | verified |
| q004 | dev | fact | 16.9 | normal | 1 | 1 | verified |
| q005 | heldout | fact | 11.1 | normal | 1 | 1 | verified |
| q006 | dev | fact | 14.8 | normal | 1 | 1 | verified |
| q007 | heldout | fact | 11.8 | normal | 1 | 1 | verified |
| q008 | dev | exact | 17.2 | normal | 1 | 1 | verified |
| q009 | dev | exact | 11.3 | normal | 1 | 1 | verified |
| q010 | heldout | exact | 10.6 | normal | 1 | 1 | verified |
| q011 | dev | exact | 14.1 | normal | 1 | 1 | verified |
| q012 | heldout | exact | 28.6 | normal | 1 | 3 | verified |
| q013 | dev | summary | 76.3 | normal | 2 | 4 | verified |
| q014 | dev | summary | 22.1 | normal | 1 | 1 | verified |
| q015 | heldout | summary | 5.2 | normal | 1 | 0 | not_found |
| q016 | dev | comparison | 20.1 | normal | 1 | 1 | verified |
| q017 | dev | comparison | 24.4 | normal | 1 | 2 | verified |
| q018 | heldout | comparison | 18.5 | normal | 1 | 1 | verified |
| q019 | dev | notfound | 5.4 | normal | 1 | 0 | not_found |
| q020 | dev | notfound | 28.5 | normal | 2 | 1 | verified |
| q021 | dev | notfound | 6.5 | normal | 1 | 0 | not_found |
| q022 | heldout | notfound | 4.5 | normal | 1 | 0 | not_found |
| q023 | dev | followup | 17.4 | followup | 1 | 1 | verified |
| q024 | heldout | followup | 20.7 | followup | 1 | 1 | verified |
| q025 | dev | table | 13.9 | table | 1 | 1 | verified |
| q026 | dev | table | 15.0 | table | 1 | 1 | verified |
| q027 | dev | table | 11.9 | table | 1 | 1 | verified |
| q028 | dev | table | 14.3 | table | 1 | 1 | verified |
| q029 | heldout | table | 17.3 | table | 1 | 1 | verified |
| q030 | heldout | table | 16.1 | table | 1 | 1 | verified |
| q031 | dev | number | 13.7 | table | 1 | 1 | verified |
| q032 | dev | number | 12.6 | normal | 1 | 1 | verified |
| q033 | dev | number | 16.0 | normal | 1 | 1 | verified |
| q034 | dev | exact | 11.0 | normal | 1 | 1 | verified |
| q035 | dev | number | 11.8 | normal | 1 | 1 | verified |
| q036 | dev | list | 24.3 | normal | 2 | 1 | verified |
| q037 | dev | number | 10.4 | normal | 1 | 1 | verified |
| q038 | dev | comparison | 15.4 | normal | 1 | 1 | verified |
| q039 | dev | exact | 52.9 | normal | 2 | 3 | unverified |
| q040 | dev | number | 37.2 | normal | 2 | 2 | verified |
| q041 | dev | exact | 24.2 | table | 1 | 1 | verified |
| q042 | dev | fact | 16.2 | table | 1 | 1 | verified |
| q043 | dev | fact | 11.9 | normal | 1 | 1 | verified |
| q044 | dev | fact | 73.1 | normal | 2 | 4 | unverified |
| q045 | dev | number | 65.0 | normal | 2 | 3 | unverified |
| q046 | dev | table | 19.8 | table | 1 | 1 | verified |
| q047 | dev | table | 28.6 | table | 2 | 1 | verified |
| q048 | dev | fact | 74.8 | normal | 2 | 3 | verified |
| q049 | dev | fact | 26.4 | normal | 1 | 2 | verified |
| q050 | dev | list | 36.3 | table | 2 | 1 | verified |
| q051 | dev | fact | 19.1 | normal | 1 | 1 | verified |
| q052 | dev | summary | 28.1 | normal | 2 | 2 | verified |
| q053 | dev | notfound | 6.8 | table | 1 | 0 | not_found |
| q054 | dev | notfound | 5.0 | normal | 1 | 0 | not_found |
| q055 | dev | notfound | 6.7 | normal | 1 | 0 | not_found |
