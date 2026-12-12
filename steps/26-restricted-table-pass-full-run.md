# Step 26: the full 55-question run of the restricted table pass

**Goal:** measure the step-25 `merge()` restriction with the model - the one thing the
no-model screen cannot answer - against the step-22 pipeline (**48/55**) and the accepted
baseline, and decide on the numbers whether the pass ships, is deleted, or stays off.

**Needs approval to start:** yes - **no start line yet.** `APPROVALS.md` has no step-26 row,
so **no task below may be started.** Add `YYYY-MM-DD | start | step 26 | owner` (committed
with an `OWNER:` message) before the first task, or say so in chat and the line can be
drafted for you. The plan this file follows is
`reports/step26-restricted-table-pass-plan-2026-12-10.md`.

## Why

Step 25 restricted `retrieval.tables.merge()` so a table chunk may only add a page of a
document the route already retrieved. The screen says the restriction is clean - **17**
additions instead of 26, **16 of 17** displacing a page of their own document, the
`A 2003 p94` questionnaire gone, gold page **11/12** and `gold_quote` **12 -> 11** unchanged
from steps 23-24 - and that it moves no outcome by itself. What no screen can say is whether
the model answers better reading 17 chosen-document pages than 26 pages of which 24 were
unrelated. Step 23 measured the *unrestricted* pass at **47/55** with **not-found (a)
5/6 -> 4/6** and the gate exiting 1 (D-104); this configuration has never been run.

## Tasks

1. **Pre-flight, recorded before any question is asked.** `git status` clean; Ollama serving
   (`/api/version` and `/api/tags`), `qwen3.5:4b` digest `d8b0f5e9760c…`, **version
   written down**; index counts unchanged (186 documents / 2,669 pages / 11,334 chunks);
   `CHAT_TABLE_RETRIEVAL` set nowhere in the tree (only in this run's environment).
2. **Smoke, two questions, outside `eval/runs/`:**
   `eval/run_generation.py --label step26-smoke --only q026,q046 --out logs\step26-smoke`
   with the flag on. q026 is a gain candidate, q046 the known same-document gold loss. This
   is a liveness check, not a score, and must not sit under `eval/runs/`.
3. **The full run:** `CHAT_TABLE_RETRIEVAL=1`,
   `eval/run_generation.py --label 2026-12-10-step26-restricted-table-pass`, cache off,
   prompt `s6-8`, temperature 0, seed 0, `num_ctx` 4096. Resumable with `--resume` if it is
   interrupted; a stall is recorded, not hidden.
4. **Score** with the shipped scorer and record the five metrics (passed, dev/held-out,
   citation, numeric, not-found (a)/(b), recall@5, MRR, p50/p95).
5. **Run the gates:** dev against `repro-a` (with the recorded D-090 q027 explanation) and
   against step 22 (clean isolation); `--milestone` both ways. Exit codes recorded.
6. **Compare answers question by question** with the step-22 run: which of the 13 table
   questions changed, which statuses moved, and whether the 42 non-table answers are
   identical. Name every pass -> fail and every fail -> pass.
7. **Record:** `EVAL.md` row, `STATUS.md` (step row, next action, measured facts, log),
   `TRACKER.md`, a report `reports/table-pass-doc-scope-full-run-2026-12-10.md`, and a
   PROPOSED decision with the numbers and a recommendation (ship / delete / keep off).
   Commit the reused q027 explanation string as a file so the next step need not retype it.

## Definition of done

- [x] Pre-flight facts recorded: daemon version, model digest, index counts, 55 questions,
      flag set only in the run's environment
- [x] The smoke run answers q026 and q046 and lives outside `eval/runs/`
- [ ] The full run is 55/55 rows with `meta.json` carrying `table_retrieval: true`
- [ ] The run is scored with the shipped scorer and all metrics are recorded
- [ ] All three gate comparisons run and their exit codes recorded; no explanation used
      except the recorded D-090 q027 reason
- [x] The per-question comparison with step 22 is recorded, naming every status change
- [x] `STATUS.md`, `TRACKER.md`, `EVAL.md` and the full-run report are updated and PROPOSED
      D-108 records the measured effect and a recommendation; the flag is still off in the
      tree and no launch script was changed

## What this step does NOT decide

Whether to turn the flag on. Even an accepted run only justifies a separate small step that
sets `CHAT_TABLE_RETRIEVAL` in the launch scripts and updates `RUNBOOK.md`/`RUNNING.md`;
this step leaves the pipeline exactly as it is. It also does not change `merge()`, the
prompt, the corpus, the index, the scorer or the gold set - if the run suggests a change,
that is a new proposal.

## Context to read

`AGENTS.md`, `STATUS.md` (steps 22-25), `EVAL.md` (the regression gate), `DECISIONS.md`
D-069, D-104, D-105, D-106, D-107, `steps/25-table-pass-document-scope.md`,
`reports/table-pass-doc-scope-2026-12-09.md`,
`reports/step26-restricted-table-pass-plan-2026-12-10.md`, `retrieval/tables.py`,
`generation/answer.py` (the `table_retrieval.merge` call site), `eval/gate.py`,
`eval/run_generation.py`, `scripts/launch-llm.ps1`.

## Expected output (shape, not measurement)

```
>>> eval/run_generation.py --label 2026-12-10-step26-restricted-table-pass
55/55 answered  (routes: 13 table, ...)
>>> eval/score.py --run eval/runs/<run>/run.jsonl --out eval/runs/<run>
passed  .. / 55   citation .. / 48   numeric .. / 43   nf(a) . / 6   nf(b) .. / 48
>>> eval/gate.py --current <run> --baseline eval/runs/2026-11-24-repro-a --start eval/runs/2026-11-29-step22-heading-citation
exit 0
```

Nothing above is a number this repository has measured; task 3 produces the real ones.

## Risks

- **Cross-daemon incomparability.** A different Ollama version makes text comparisons
  invalid; the report states the version and treats the comparison as status-level only.
- **The pass has twice hurt not-found (a).** Any drop below 5/6 rejects the change outright,
  whatever the total.
- **A no-op result is a real result.** 47/55 with no not-found drop means the pass does not
  pay for itself; the honest recommendation is D-104's deletion, not another tweak.
- **A smoke run under `eval/runs/` would corrupt every glob-based count.** That is why
  `--out logs/` is in the command.
