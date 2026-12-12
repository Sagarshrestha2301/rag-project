# Plan: the full 55-question run of the restricted table pass (Step 26)

**Status: plan only. Nothing has been run.** A full run spends model calls and needs a
start approval in `APPROVALS.md`; this document is the case for it, the exact commands, and
what would make it pass or fail. Drafted 2026-12-10 from the step-25 measurement.

## The question this run answers

Step 25 restricted `retrieval.tables.merge()` to pages of documents the route already
retrieved. The no-model screen showed the restriction does what it was designed to do -
**17** additions instead of 26, all from route documents, **16 of 17** displacing a page of
their own document, `A 2003 p94` gone from all seven questions that used to add it - and
that it moves **no** gold page and **no** `gold_quote` (11/12 kept, 12 -> 11 of 13, q046 the
only loss, no gains).

That screen cannot answer the only question that decides whether the pass ships: **does the
model answer better when it reads 17 pages of documents the route chose than when it reads
26 pages of which 24 were unrelated?** Step 23 measured the *unrestricted* pass at
**47/55** against step 22's 48/55, with **not-found (a) 5/6 -> 4/6** and the gate exiting 1
(D-104). The restriction is a different retrieval shape and has never had a model run.

## What the run measures

| Item | Value |
|---|---|
| Change under test | Step 25's `merge()` predicate, `CHAT_TABLE_RETRIEVAL=1` |
| Live pipeline (control) | Step 22 run, `eval/runs/2026-11-29-step22-heading-citation/`, **48/55** (dev 41/45, held-out 7/10) |
| Accepted baseline | `eval/runs/2026-11-24-repro-a`, 41/55 on today's scorer |
| Questions | all 55 (`eval/questions.jsonl`, sha `e679c341ae88ed8e`, 45 dev + 10 held-out) |
| Prompt | `s6-8` (unchanged, so no cache key moves) |
| Model | `qwen3.5:4b`, digest `d8b0f5e9760c…`, temp 0, seed 0, `num_ctx` 4096, cache **off** |
| Index | untouched: 186 documents / 2,669 pages / 11,334 chunks |
| Estimated model time | step 23 took **989 s of generation (16.5 min)**, longest question 69 s; step 21 carried one 2,786 s stall, so budget **20–45 min** |

Only the 13 table-route questions can change passage text; the other 42 must be
byte-identical to the step-23 run's answers if the daemon is the same version, and the gate
will catch it if they are not.

## Preconditions (checked at the start of the run, not assumed)

1. `git status` clean; no uncommitted change to `retrieval/`, `generation/`, `corpus.py`,
   the prompt, the index or the gold files.
2. Ollama is serving: `curl -s http://127.0.0.1:11434/api/version` and
   `curl -s http://127.0.0.1:11434/api/tags` shows `qwen3.5:4b` with digest
   `d8b0f5e9760c…`. **Record the daemon version in the run report.** Step 22 and step 23
   ran on **0.40.19**; D-087/D-088 propose pinning **0.40.18**, and cross-version text is
   not comparable, so a different version here is a recorded caveat and a status-level-only
   comparison, exactly as step 21 recorded.
3. Start it with `scripts\launch-llm.ps1` (not by hand), so the pinned model and
   `num_ctx` are the documented ones.
4. Confirm the flag is **not** set anywhere in a launch script, `RUNNING.md` example or
   `.env`; it is exported for this run only.

## Commands, in order

```powershell
# 0. clean tree and a serving daemon
git status
curl.exe -s http://127.0.0.1:11434/api/version
curl.exe -s http://127.0.0.1:11434/api/tags

# 1. smoke, two table questions, NOT a scored run and NOT under eval/runs
$env:CHAT_TABLE_RETRIEVAL = "1"
.venv\Scripts\python.exe eval\run_generation.py --label step26-smoke ^
    --only q026,q046 --out logs\step26-smoke
# q026 is a gain candidate (same-document addition), q046 is the known loss.
# `--out logs\...` keeps a two-row smoke out of every `eval/runs/*/run.jsonl` glob.

# 2. the full run
.venv\Scripts\python.exe eval\run_generation.py --label 2026-12-10-step26-restricted-table-pass
#    -> eval/runs/2026-12-10-step26-restricted-table-pass/

# 3. score it with the shipped scorer
.venv\Scripts\python.exe eval\score.py ^
    --run eval\runs\2026-12-10-step26-restricted-table-pass\run.jsonl ^
    --out eval\runs\2026-12-10-step26-restricted-table-pass

# 4. dev gate: against the start-of-step pipeline (step 22) and the accepted baseline
.venv\Scripts\python.exe eval\gate.py ^
    --current eval\runs\2026-12-10-step26-restricted-table-pass ^
    --baseline eval\runs\2026-11-24-repro-a ^
    --start    eval\runs\2026-11-29-step22-heading-citation

# 5. held-out milestone gate, both ways
.venv\Scripts\python.exe eval\gate.py --milestone ^
    --current eval\runs\2026-12-10-step26-restricted-table-pass ^
    --baseline eval\runs\2026-11-24-repro-a ^
    --start    eval\runs\2026-11-29-step22-heading-citation
.venv\Scripts\python.exe eval\gate.py --milestone ^
    --current eval\runs\2026-12-10-step26-restricted-table-pass ^
    --baseline eval\runs\2026-11-29-step22-heading-citation ^
    --start    eval\runs\2026-11-29-step22-heading-citation

# 6. a dev gate against step 22 alone, which is the clean isolation of this change
.venv\Scripts\python.exe eval\gate.py ^
    --current eval\runs\2026-12-10-step26-restricted-table-pass ^
    --baseline eval\runs\2026-11-29-step22-heading-citation ^
    --start    eval\runs\2026-11-29-step22-heading-citation
```

**The q027 explanation.** Steps 15–24 pass the dev gate against `repro-a` with the recorded
D-090 q027 reason (the answer text is byte-identical across those runs, the model really
refused, and q027 failed either way). That exact string is **not stored in the repository**
— a real gap this step should close by committing it as
`eval/runs/2026-12-10-step26-restricted-table-pass/explanations.txt` once it is reused, with
`--explanations` rather than a hand-typed `--explain`. If the gate against `repro-a` reports
rule 1 on any question **other than q027**, the run is rejected; no new explanation may be
invented for it.

## Acceptance, by the book (`EVAL.md` / rule 3)

The change is accepted only if, on the dev set, against **both** the last accepted baseline
(`repro-a`) and the start-of-step baseline (step 22):

1. no question goes pass -> fail without a written explanation (q027's D-090 reason is the
   only one pre-authorised);
2. no count metric drops by 2 or more, and MRR by no more than 1/N;
3. not-found **(a) does not drop at all**.

**Special attention:** step 23's rejection turned on **not-found (a) 5/6 -> 4/6** (q053
started answering an unanswerable question) and on **q046 PASS -> fail**. If either repeats,
the change is rejected regardless of the total. Table evidence that makes an unanswerable
question answerable is exactly the failure this pass has twice produced.

## Reading the result (decision tree)

| Outcome | Reading | Recommendation |
|---|---|---|
| **>= 48/55**, nf(a) 5/6, no unexplained regression | the restriction improves or holds the score with a cleaner passage set | accept; turn the flag on in a follow-up step (launch scripts + RUNBOOK), not in this one |
| **47/55** with no nf(a) drop and q046 still failing | no net change, and the pass exists for one designed case the corpus does not contain | close it under D-104 and propose deleting `retrieval/tables.py` rather than shipping a no-op |
| **<= 46/55**, or nf(a) < 5/6, or any pass -> fail besides q027 | the pass costs real answers in every configuration measured | reject; flag stays off; D-107's "better passages, no outcome" stands as the final word |

Either way the run is recorded in `EVAL.md` (its own row), `STATUS.md`, a report
`reports/table-pass-doc-scope-full-run-2026-12-10.md`, and a PROPOSED decision with the
numbers — not a claim made in chat.

## Risks and how they are handled

1. **Daemon drift.** A different Ollama version makes text comparison invalid (step 21
   recorded exactly this); the run report states the version and the comparison is
   status-level only. Two back-to-back runs are only identical within one daemon version.
2. **A stall inflates p95.** Step 21 had one 2,786 s question. The run is resumable with
   `--resume`; a stalled question is recorded as it finished, and p95 is reported with the
   stall named.
3. **Prompt length.** Mean table passage grew to 8,709 characters (max 9,277) from 8,409
   (max 9,024); the pre-change max was 9,483, so no truncation is expected, but a
   table-route refusal or `unverified` on a question that passed in step 22 is checked first
   against the passage length (D-073's 4,096-token finding).
4. **The smoke run polluting the eval set.** `--out logs\step26-smoke` keeps its two rows
   out of `eval/runs/`, where every `*/run.jsonl` is globbed as a run.
5. **Scope creep.** No change to `merge()`, the prompt, the corpus, the index, the scorer or
   the gold answers in this step. If the run suggests one, it is a new proposal, not a fix
   inside this step.

## What this plan deliberately does not do

- It does not turn `CHAT_TABLE_RETRIEVAL` on anywhere except the run's own environment.
- It does not re-run step 23's configuration: that number (47/55) is already recorded and
  the code has changed since.
- It does not claim any score. Nothing here is a measurement.
