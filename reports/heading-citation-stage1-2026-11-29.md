# Step 22 Stage 1 - the heading-shaped citation line, re-scored with no model call

Every `eval/runs/*/run.jsonl` re-verified twice with `generation.verify` over 25 restatable runs: once with the heading pattern disabled, once with it enabled. The baseline is the disabled copy, not the stored status, so older contract rules cannot be mistaken for a parser effect.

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
| `2026-11-22-english-only` | 39/55 | 39/55 | q046 unverified->verified | - |
| `2026-11-22-rerank-anchor1` | 42/55 | 43/55 | q030 unverified->verified, q045 unverified->verified | q045 |
| `2026-11-22-rerank-top10` | 42/55 | 42/55 | - | - |
| `2026-11-22-wave01-full` | 39/55 | 40/55 | q002 unverified->verified, q046 unverified->verified | q002 |
| `2026-11-24-corrected-gold` | 41/55 | 41/55 | q046 unverified->verified | - |
| `2026-11-24-prewave-corrected-gold` | 41/55 | 41/55 | q046 unverified->verified, q049 unverified->verified | - |
| `2026-11-24-repro-a` | 41/55 | 41/55 | q046 unverified->verified | - |
| `2026-11-24-repro-b` | 41/55 | 41/55 | q046 unverified->verified | - |
| `2026-11-25-step15-refusal-line` | 43/55 | 43/55 | q046 unverified->verified | - |
| `2026-11-25-step16-list-format` | 42/55 | 42/55 | - | - |
| `2026-11-25-step16-list-retrieval` | 44/55 | 44/55 | q046 unverified->verified | - |
| `2026-11-25-step17-list-shape` | 44/55 | 44/55 | q046 unverified->verified | - |
| `2026-11-27-step20-first-letter` | 44/55 | 44/55 | q046 unverified->verified | - |
| `2026-11-29-step21-table-window` | 45/55 | 47/55 | q025 unverified->verified, q047 unverified->verified | q025, q047 |

**Total: 16 question(s) moved, in 12 run(s); every other question unchanged.**
