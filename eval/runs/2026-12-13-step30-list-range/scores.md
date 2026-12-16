# Scores: step30-list-range

55 questions; one question is worth: dev 2.22 points, heldout 10.0 points

- recall@5: 45/48 (93.8%) [answerable only]
- recall@10: 46/48 (95.8%) [answerable only]
- recall@30: 46/48 (95.8%) [answerable only]
- MRR: 0.839
- citation: 44/48 (91.7%)
- numeric: 41/43 (95.3%)
- notfound_a [dev]: 5/6 (83.3%)
- notfound_b: 47/48 (97.9%)
- passed: 48/55 (87.3%)
- extra citations: 17 page(s) across 10 answer(s), max 3 (cap 2)

## By split

| split | n | recall@5 | MRR | citation | numeric | nf(a) | nf(b) | passed |
|---|---|---|---|---|---|---|---|---|
| dev | 45 | 37/39 | 0.846 | 37/39 | 34/35 | 5/6 | 39/39 | 41/45 |
| heldout | 10 | 8/9 | 0.806 | 7/9 | 7/8 | 1/1 | 8/9 | 7/10 |

| id | type | rank | cite | numeric | not-found | verdict |
|---|---|---|---|---|---|---|
| q001 | fact | 1 | ok | ok | ok | PASS |
| q002 | fact | 3 | ok | ok | ok | PASS |
| q003 | fact | 1 | ok | ok | ok | PASS |
| q004 | fact | 1 | ok | ok | ok | PASS |
| q005 | fact | 4 | ok | ok | ok | PASS |
| q006 | fact | 1 | ok | ok | ok | PASS |
| q007 | fact | 1 | ok | ok | ok | PASS |
| q008 | exact | 1 | ok | ok | ok | PASS |
| q009 | exact | 1 | ok | ok | ok | PASS |
| q010 | exact | 1 | ok | ok | ok | PASS |
| q011 | exact | 1 | ok | ok | ok | PASS |
| q012 | exact | 1 | ok | ok | ok | PASS |
| q013 | summary | 1 | ok | n/a | ok | PASS |
| q014 | summary | 1 | ok | ok | ok | PASS |
| q015 | summary | - | FAIL | n/a | FAIL | FAIL |
| q016 | comparison | 1 | ok | ok | ok | PASS |
| q017 | comparison | 1 | ok | ok | ok | PASS |
| q018 | comparison | 1 | ok | ok | ok | PASS |
| q019 | notfound | 3 | n/a | n/a | ok | PASS |
| q020 | notfound | 1 | n/a | n/a | FAIL | FAIL |
| q021 | notfound | 1 | n/a | n/a | ok | PASS |
| q022 | notfound | 2 | n/a | n/a | ok | PASS |
| q023 | followup | 1 | ok | ok | ok | PASS |
| q024 | followup | 1 | ok | ok | ok | PASS |
| q025 | table | 2 | ok | ok | ok | PASS |
| q026 | table | 1 | ok | ok | ok | PASS |
| q027 | table | 1 | ok | ok | ok | PASS |
| q028 | table | 1 | ok | ok | ok | PASS |
| q029 | table | 1 | ok | FAIL | ok | FAIL |
| q030 | table | 1 | FAIL | ok | ok | FAIL |
| q031 | number | 1 | ok | ok | ok | PASS |
| q032 | number | 1 | ok | ok | ok | PASS |
| q033 | number | 1 | ok | ok | ok | PASS |
| q034 | exact | 1 | ok | ok | ok | PASS |
| q035 | number | 1 | ok | ok | ok | PASS |
| q036 | list | 1 | ok | ok | ok | PASS |
| q037 | number | 4 | ok | ok | ok | PASS |
| q038 | comparison | 2 | ok | ok | ok | PASS |
| q039 | exact | 1 | ok | ok | ok | PASS |
| q040 | number | 1 | ok | ok | ok | PASS |
| q041 | exact | 2 | ok | ok | ok | PASS |
| q042 | fact | 1 | ok | ok | ok | PASS |
| q043 | fact | 1 | ok | n/a | ok | PASS |
| q044 | fact | 1 | FAIL | n/a | ok | FAIL |
| q045 | number | - | FAIL | FAIL | ok | FAIL |
| q046 | table | 6 | ok | ok | ok | FAIL |
| q047 | table | 4 | ok | ok | ok | PASS |
| q048 | fact | 1 | ok | n/a | ok | PASS |
| q049 | fact | 2 | ok | ok | ok | PASS |
| q050 | list | 1 | ok | ok | ok | PASS |
| q051 | fact | 1 | ok | ok | ok | PASS |
| q052 | summary | 1 | ok | ok | ok | PASS |
| q053 | notfound | - | n/a | n/a | ok | PASS |
| q054 | notfound | - | n/a | n/a | ok | PASS |
| q055 | notfound | - | n/a | n/a | ok | PASS |

## Diff vs baseline
- pass -> fail: none
- fail -> pass: none
