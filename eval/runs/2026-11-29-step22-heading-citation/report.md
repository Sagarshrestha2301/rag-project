# Generation run: step22-heading-citation

- Model: `qwen3.5:4b` (digest `d8b0f5e9760c`), prompt `s6-8`, temperature 0, num_ctx 4096, think False
- Corpus: **186 documents, 2669 pages** (222 OCR pages)
- Questions: 55 (55 in the set), cache off

## End-to-end latency (seconds per question, retries and condense included)

| n | p50 | p95 | min | max | mean | over 20 s | over 30 s |
|---|---|---|---|---|---|---|---|
| 55 | 15.1 | 69.6 | 3.3 | 2786.3 | 100.1 | 19 | 10 |

Target: about 20 s for a short follow-up, 30 s+ acceptable for a deep or long question. Measured p50 **15.1 s**, p95 **69.6 s**.

Slowest questions: `q012` 2786.3 s, `q011` 1657.0 s, `q013` 72.7 s. A single stalled question moves the mean, not the p50/p95.

## How the questions were handled

| | count |
|---|---|
| status `not_found` | 7 |
| status `unverified` | 4 |
| status `verified` | 44 |
| route `followup` | 2 |
| route `normal` | 40 |
| route `table` | 13 |
| attempts 1 | 43 |
| attempts 2 | 12 |

## Scores (from eval/score.py on the same run.jsonl)

- citation: 44/48
- numeric: 41/43
- not-found (a): 5/6
- not-found (b): 47/48
- passed: 48/55

| id | split | type | seconds | route | attempts | citations | status |
|---|---|---|---|---|---|---|---|
| q001 | dev | fact | 26.3 | normal | 1 | 1 | verified |
| q002 | dev | fact | 21.3 | normal | 1 | 1 | verified |
| q003 | dev | fact | 23.6 | normal | 1 | 2 | verified |
| q004 | dev | fact | 17.0 | normal | 1 | 1 | verified |
| q005 | heldout | fact | 11.6 | normal | 1 | 1 | verified |
| q006 | dev | fact | 15.0 | normal | 1 | 1 | verified |
| q007 | heldout | fact | 12.0 | normal | 1 | 1 | verified |
| q008 | dev | exact | 14.9 | normal | 1 | 1 | verified |
| q009 | dev | exact | 13.8 | normal | 1 | 1 | verified |
| q010 | heldout | exact | 10.4 | normal | 1 | 1 | verified |
| q011 | dev | exact | 1657.0 | normal | 1 | 1 | verified |
| q012 | heldout | exact | 2786.3 | normal | 1 | 3 | verified |
| q013 | dev | summary | 72.7 | normal | 2 | 4 | verified |
| q014 | dev | summary | 34.2 | normal | 1 | 1 | verified |
| q015 | heldout | summary | 3.4 | normal | 1 | 0 | not_found |
| q016 | dev | comparison | 16.7 | normal | 1 | 1 | verified |
| q017 | dev | comparison | 25.1 | normal | 1 | 2 | verified |
| q018 | heldout | comparison | 19.0 | normal | 1 | 1 | verified |
| q019 | dev | notfound | 4.3 | normal | 1 | 0 | not_found |
| q020 | dev | notfound | 22.7 | normal | 2 | 1 | verified |
| q021 | dev | notfound | 5.6 | normal | 1 | 0 | not_found |
| q022 | heldout | notfound | 3.6 | normal | 1 | 0 | not_found |
| q023 | dev | followup | 15.6 | followup | 1 | 1 | verified |
| q024 | heldout | followup | 17.5 | followup | 1 | 1 | verified |
| q025 | dev | table | 13.2 | table | 1 | 1 | verified |
| q026 | dev | table | 14.1 | table | 1 | 1 | verified |
| q027 | dev | table | 10.0 | table | 1 | 1 | verified |
| q028 | dev | table | 12.0 | table | 1 | 1 | verified |
| q029 | heldout | table | 18.0 | table | 1 | 1 | verified |
| q030 | heldout | table | 14.3 | table | 1 | 1 | verified |
| q031 | dev | number | 10.9 | table | 1 | 1 | verified |
| q032 | dev | number | 10.2 | normal | 1 | 1 | verified |
| q033 | dev | number | 14.6 | normal | 1 | 1 | verified |
| q034 | dev | exact | 10.1 | normal | 1 | 1 | verified |
| q035 | dev | number | 11.2 | normal | 1 | 1 | verified |
| q036 | dev | list | 23.3 | normal | 2 | 1 | verified |
| q037 | dev | number | 11.6 | normal | 1 | 1 | verified |
| q038 | dev | comparison | 15.1 | normal | 1 | 1 | verified |
| q039 | dev | exact | 49.6 | normal | 2 | 3 | unverified |
| q040 | dev | number | 36.5 | normal | 2 | 2 | verified |
| q041 | dev | exact | 12.9 | table | 1 | 1 | verified |
| q042 | dev | fact | 18.4 | table | 2 | 1 | unverified |
| q043 | dev | fact | 9.3 | normal | 1 | 1 | verified |
| q044 | dev | fact | 68.3 | normal | 2 | 4 | unverified |
| q045 | dev | number | 55.7 | normal | 2 | 3 | unverified |
| q046 | dev | table | 15.1 | table | 1 | 1 | verified |
| q047 | dev | table | 20.7 | table | 2 | 1 | verified |
| q048 | dev | fact | 66.5 | normal | 2 | 3 | verified |
| q049 | dev | fact | 25.6 | normal | 1 | 2 | verified |
| q050 | dev | list | 34.1 | table | 2 | 1 | verified |
| q051 | dev | fact | 16.3 | normal | 1 | 1 | verified |
| q052 | dev | summary | 24.9 | normal | 2 | 2 | verified |
| q053 | dev | notfound | 4.3 | table | 1 | 0 | not_found |
| q054 | dev | notfound | 3.3 | normal | 1 | 0 | not_found |
| q055 | dev | notfound | 4.7 | normal | 1 | 0 | not_found |
