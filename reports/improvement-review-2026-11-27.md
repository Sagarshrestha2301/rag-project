# Improvement review — reading the project from the beginning (2026-11-27)

Purpose: re-read the record and the code, then rank what to improve next. Nothing here is a
step or an approval; every code change below needs its own `steps/NN-*.md` and a start line in
`APPROVALS.md`. All numbers are either already recorded in `STATUS.md`/`EVAL.md` or measured
for this note with the method stated.

## What was read

`AGENTS.md`, `PLAN.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `EVAL.md`, `README.md`,
`TRACKER.md`, `RUNBOOK.md` (§9–10 in full, structure elsewhere), `RUNNING.md` (structure),
`STATUS.md` (Next action, Blockers, Measured facts, Proposals), `DECISIONS.md` (tail through
PROPOSED D-100), the step summaries in `TRACKER.md` §1, the stored scores of the step-20 run,
and the module layout and test inventory under `chunk/`, `generation/`, `ingest/`, `retrieval/`,
`ui/`, `eval/` (15,610 lines; largest file `ingest/pipeline.py` 1,096).

## What is already strong (do not "improve" these)

- **One answer path, measured.** `ui/pipeline.py` streams `generation.answer`; the eval runs the
  same function. Two prompt paths would have been the classic failure here and there is only one.
- **A real gate, not a vibe.** `eval/gate.py` implements two baselines, per-question diffs,
  written explanations, `--milestone`, and a hard not-found (a) floor. It has rejected five
  changes (D-060/D-068, D-070, D-073, D-074 trim/drop, D-081) on measurement, which is exactly
  what it is for.
- **Contract lessons are already learned and recorded:** verifier and scorer share the page-text
  reader (D-098) and the case-flip helper (D-100); output shape is verified, not requested
  (D-094); a corpus change is judged on unconfounded runs (D-089).
- **Reproducibility discipline:** pinned model digest, temperature 0, seed 0, cache off for eval,
  two identical back-to-back runs, daemon version pinned in proposals.

## What is actually limiting the score (measured now)

The step-20 run is **44/55**; the 11 failures are q015, q020, q026, q027, q028, q029, q030, q044,
q045, q046, q048.

Reconstructed what the model saw: for every answerable question, the passages built by
`corpus.context_for(page_text, tokens(search_question))` over the pages recorded in the run's
`retrieved` list, and searched for `gold_quote` in them (whitespace-normalised, case-folded).

- **11 of 48 answerable questions never see their `gold_quote` in the passage**, and 6 of those
  are among the 11 current failures: **q015, q026, q027, q028, q030, q045**.
- For q026/q027/q028/q030 the gold page **is** in the top 5 and the quote sits at
  **3,383–3,658 of 3,782 characters (89–97 % of the page, the last table rows)**; the selected
  window ended at 2,447–3,025. That is why q026–q028 "cite nothing": the table rows were never
  in front of the model.
- q015 and q045 do not have their gold page in the top 5 at all.
- Caveat, stated: this is a reconstruction, not the prompt text. `cover` is applied only on the
  list route, so q036/q050 show as missing here although the real run covers them; both table
  flags are off, so table questions do use these page passages. Re-measure on the rendered
  prompt before promising an effect.

The same screen on the rejected `s6-4` run found 11 of 48 with a different corpus state, so the
gap is structural, not a one-run artefact.

## Ranked improvements

### 1. Passage evidence coverage — highest leverage, measured cause
The retrieval layer finds the page (recall@5 45/48); the passage builder then shows the opening
and the densest query-term window, and on long table pages that window misses the answer rows.
Options, cheapest first:
- **(a) Tail window for table/number questions:** add a second, short window around the page's
  last table lines when the route is `table` or the question asks for a number. Budget is the
  constraint: `CHAT_TABLE_CONTENT` overflowed at a 16,012-character prompt (D-073), so this must
  **trade** characters, not add them — e.g. drop the 700-character head on table pages when the
  window already carries the caption.
- **(b) Choose the window by query-term density excluding the head:** allow the window to start
  later than the current "first occurrence − 200" rule, so a cluster at 90 % of the page wins.
- **(c) Generalise `cover`** (currently list-only, step 16) to numeric/table questions using the
  question's digits and units as the cover terms. Step 16 proved this mechanism recovers a
  question with a byte-identical prompt elsewhere.
Measure with the same reconstruction, then a full 55-question run and both gates. Expected
targets: q026, q027, q028, q030 (and possibly q045), with q015 left to retrieval.

### 2. D-095(b) — a list answer that ends in the exact refusal line is a refusal
Already sized: the L5 case, one rule in `generation/verify.py`, no prompt change. Small, and the
last open not-found item after q027's label (D-090).

### 3. q050's dropped `11-15` — list body completeness
Step 17's verification produces the right shape but the body drops a range the quotation holds.
A check "a number in a verified quotation must appear in the body sentence that cites it" is the
same class as `prose_number_problems` and would be verified, not requested. Low risk, one
question.

### 4. Latency p95 44.3 s
p50 12.7 s is inside N2; p95 is not. Only two questions can take the shape retry, so the tail is
the 4B model plus long table prompts (q044's retry is the max, 62.1 s). Measure where p95 time
goes (prompt tokens vs answer tokens) before changing anything; the honest options are a
question-class-specific `num_predict`, or not retrying a table answer whose first failure is a
missing citation the retry cannot fix.

### 5. Bookkeeping that keeps the record honest
- D-099 (count extra **documents**, not pages) — keeps ten correct q049 answers and changes
  today's score by zero.
- `EVAL.md`'s citation sentence still contradicts the scorer; the replacement text is already in
  `STATUS.md` → Proposals. Owner edit.
- Step 12 has no start line; steps 08 and 10–19 need completion lines; tags 06–20 are owner-only.
- `PLAN.md` stops at step 9 and `ARCHITECTURE.md` still presents llama.cpp as the runtime while
  the as-built system is Ollama. Both are protected/owner text — proposed edits, not made here.

### 6. Scale insurance before the 19,813-file download
The 20k plan is honest that acquisition and disk are unproven, and that the first real trigger is
FTS5/sharding at ~9,000 documents from linear page-BM25 growth. A synthetic index at 9,000–10,000
documents (metadata rows, no new PDFs) would measure the trigger before spending days on download.
Also: the `2023_Small_Area_Estimation…` native crash is isolated but permanent; a pre-flight probe
of new waves would stop paying a lost-wave tax.

### 7. Maintainability
`STATUS.md` is **349 KB in 625 lines** and `DECISIONS.md` 133 KB; both are read at the start of
every session, which is exactly the small-context cost the rules warn about. Proposal: move the
session log older than 30 days to `docs/status-archive-*.md` behind a one-line index, keep
`STATUS.md` to state + measured facts + proposals. Also worth having: one test runner that prints
every suite's count (the numbers in `TRACKER.md` had drifted to 29/36 against the real 38/39 —
corrected today).

## Fixed now, as documentation only

- `RUNBOOK.md` §10 now names the step-20 run, says steps 18–20, and quotes the step-20 scoring
  contract; §9 latency is 12.7 s / 44.3 s.
- `TRACKER.md` handy commands use the step-20 run and the real suite counts (38, 39); risk 2's
  step-17 latency is corrected to 14.4 / 48.7 s; wave-01 cost is stated as 0 questions; the
  unreadable ratio is the measured **62 of 2,669 pages in 22 documents** (re-read from
  `index/manifest.sqlite`, which also confirms 186 embedded + 1 failed).
- `README.md` quickstart no longer claims 97 PDFs or port 8000, and names
  `ingest.pipeline build` as the thing that creates `index/`.
