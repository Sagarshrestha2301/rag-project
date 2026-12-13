# Step 27 Stage 1 - the document-label year, re-scored with no model call

Every `eval/runs/*/run.jsonl` is re-verified with `generation.verify` and scored with `eval/score.py`, no model call.

Each of the 27 restatable runs is re-verified twice and scored: the new rule off, then on. The baseline is the off copy, not the stored status, so older contract rules cannot be mistaken for the change.

| run | passed before | passed after | status moves | pass flips |
|---|---|---|---|---|
| `2026-11-16-step6-full` | 39/55 | 39/55 | - | - |
| `2026-11-17-offline-step6` | 39/55 | 39/55 | - | - |
| `2026-11-17-step6-heldout` | 7/10 | 7/10 | - | - |
| `2026-11-18-step6-after-ui` | 38/55 | 38/55 | - | - |
| `2026-11-18-step6-prose-number-check` | 37/55 | 37/55 | - | - |
| `2026-11-19-step8-after-condense-guard` | 38/55 | 38/55 | - | - |
| `2026-11-19-step8-full` | 38/55 | 38/55 | - | - |
| `2026-11-20-step9-cite-evidence` | 41/55 | 41/55 | - | - |
| `2026-11-20-step9-d060` | 41/55 | 41/55 | - | - |
| `2026-11-20-step9-retry-guard` | 41/55 | 41/55 | - | - |
| `2026-11-20-step9-table-retrieval` | 38/55 | 38/55 | - | - |
| `2026-11-22-english-only` | 39/55 | 39/55 | - | - |
| `2026-11-22-rerank-anchor1` | 43/55 | 43/55 | - | - |
| `2026-11-22-rerank-top10` | 42/55 | 42/55 | - | - |
| `2026-11-22-wave01-full` | 40/55 | 40/55 | - | - |
| `2026-11-24-corrected-gold` | 41/55 | 41/55 | - | - |
| `2026-11-24-prewave-corrected-gold` | 41/55 | 41/55 | - | - |
| `2026-11-24-repro-a` | 41/55 | 41/55 | - | - |
| `2026-11-24-repro-b` | 41/55 | 41/55 | - | - |
| `2026-11-25-step15-refusal-line` | 43/55 | 43/55 | - | - |
| `2026-11-25-step16-list-format` | 42/55 | 42/55 | - | - |
| `2026-11-25-step16-list-retrieval` | 44/55 | 44/55 | - | - |
| `2026-11-25-step17-list-shape` | 44/55 | 44/55 | - | - |
| `2026-11-27-step20-first-letter` | 44/55 | 44/55 | - | - |
| `2026-11-29-step21-table-window` | 47/55 | 47/55 | q042 unverified->verified | - |
| `2026-11-29-step22-heading-citation` | 48/55 | 48/55 | q042 unverified->verified | - |
| `2026-12-09-step23-table-chunk-retrieval` | 47/55 | 47/55 | - | - |

**Total: 2 question(s) moved, in 2 run(s); every other question unchanged.**
