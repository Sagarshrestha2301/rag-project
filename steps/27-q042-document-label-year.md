# Step 27: a year copied from the document label is not a stated number

**Status: DRAFT by agent 2026-12-13, NOT APPROVED, not started.** Do not build until
`APPROVALS.md` carries a start line for step 27. Nothing in this file is measured by this draft
except the read-only facts quoted below.

**Goal:** make `generation/verify.py`'s numeric rule ignore a number that is part of the cited
document's own label (the year in the file name), so q042 stops failing on `1970`.

**Estimate:** about 4 hours of agent time; the full 55-question run is unattended.

## Why

D-103 recorded q042 as the one table question still `unverified` after step 22: "the year `1970`
copied from the document label into the prose, a numeric-label defect, not a parse failure". This
step is the fix D-103 proposed.

Measured on the stored runs (read-only, 2026-12-13):

| Run | q042 status | Answer body |
|---|---|---|
| `2026-11-27-step20-first-letter` | `verified` | "This information comes from Das (2004) as cited in passage [1]." |
| `2026-11-29-step22-heading-citation` (live pipeline) | **`unverified`** | "This fact is stated in **Das 1970** [1]." |
| `2026-12-09-step23-table-chunk-retrieval` | `verified` | "This information comes from Das (2004) ..." |

`1970` is the year in the cited file name
(`1970_Das_Beliefs_superstitions_and_taboos_associated_with_bamboos_in_W1999918290.pdf`) and in the
prompt's passage heading (`PASSAGE [1] — Das 1970, page 1, file ...`). Page 1 of that document does
not print `1970`, because it prints `(Das, 2004)`. `prose_number_problems` therefore reports
"[1] the sentence states 1970, but that number is not on <name> page 1", the D-010 retry cannot
fix a sentence the prompt invited, and the answer stays `unverified`.

The same answer fails in **2 of the 27 stored runs** (steps 21 and 22) and passes in the other 25,
so the defect is narrow: it appears when the model names the document by its label year.

Reproduced at the function level on 2026-12-13 with the stored answer and the quoted page as a
`read_page` stub (`generation.verify.prose_number_problems`, no model call):

```
problems: ['[1] the sentence states 1970, but that number is not on
           1970_Das_Beliefs_..._W1999918290.pdf page 1']
numbers in file name: ['1970']
```

That is the whole complaint, and the file name's only number is `1970`, so the proposed rule would
remove exactly this problem and nothing else in that answer.

## Options

1. **Verifier rule (recommended).** A stated number that appears in the cited file name is the
   document's own label, not a fact that needs a page, so skip it. One function, no prompt change,
   no answer text moves on the stored runs.
2. **Prompt rule.** Tell the model not to repeat the label's year. This moves `PROMPT_VERSION` and
   rewrites every answer that names a document by year, so it is a much wider change.
3. **Retry wording only.** Let the D-010 retry complain "remove the document label's year". Still a
   live model call per failure, and the rule stays in code in option 1 anyway.

## Tasks

1. `generation/verify.py`: in `prose_number_problems`, skip a stated number when it appears in
   `stated_numbers(<cited file name>)` for any target of that sentence. Keep the existing check
   unchanged for every other number, and update the module docstring with the rule and this
   question. **Estimate: 45 min.**
2. `generation/test_verify.py`: new cases - `Das 1970` against the 1970 file verifies; the same
   `1970` against a 2004 file still fails; a wrong number (`1981`) still fails; a real number on the
   page still passes; the file-name hash digits never become label numbers. **Estimate: 45 min.**
3. Stage 1, **no model call**: re-verify the stored answers of every `eval/runs/*/run.jsonl` with
   the new rule and score each; report every question whose status or score moves. Expected:
   **q042 only, in the step-21 and step-22 runs**, and nothing else. **Estimate: 1 h.**
4. `generation/prompt.py`: `PROMPT_VERSION` `s6-8` -> **`s6-9`**, because the cache key does not
   include the verifier (D-017) and a cached answer verified under the old rule must not be
   replayed. **Estimate: 10 min.**
5. Full 55-question run, cache off, on the live pipeline; score; compare question by question with
   the step-22 run. **Estimate: 45 min, unattended.**
6. `eval/gate.py`: dev against the step-22 run (start of step), dev against `2026-11-24-repro-a`
   with the recorded D-090 q027 explanation, and `--milestone` both ways. Record every exit code.
   Not-found (a) must not drop. **Estimate: 20 min.**
7. Docs: one `EVAL.md` Results row, `STATUS.md` (step row, measured facts, log line),
   `TRACKER.md`, and a PROPOSED decision with the measured numbers. Tick boxes only where
   verified. **Estimate: 30 min.**

## Measured 2026-12-13 (agent, on the owner's chat "go")

Built as tasks 1-4 describe: `generation/verify.py` gained `SKIP_LABEL_NUMBERS`, `measured_name()`
and `label_numbers()`, and `prose_number_problems` skips a stated number that is in the cited
file's name. `PROMPT_VERSION` moved `s6-8` -> **`s6-9`**.

**Tests:** `generation/test_verify.py` **48/48** (four new cases, 44 before), `test_prompt.py`
10/10, `test_answer.py` 6/6.

**Stage 1, no model** (`scripts/screen-label-year.py`, report
`reports/label-year-stage1-2026-12-13.md`): of 27 restatable runs, **q042 `unverified` ->
`verified` in exactly the two runs predicted (steps 21 and 22)** and **no other question moves in
any run**. **Pass flips: none** - the score does not move, because `eval/score.py` recomputes its
own checks from the answer text and never reads the run's `status` field. So this change buys an
honest `verified` status (no second model call, no `unverified` badge in the UI) and **no eval
point**. That is stated here so the step cannot be read as a score improvement.

The shared loop, scoring and report moved to `scripts/screen_common.py`; `screen-heading-
citations.py` (step 22) was rewritten to use it. Its historical report was regenerated by accident
and restored, because it now runs under a verifier that also carries this step's rule.

**Full run** `eval/runs/2026-12-13-step27-label-year/` (prompt `s6-9`, Ollama 0.40.22, cache
off): **48/55 (dev 41/45, held-out 7/10)**, citation 44/48, numeric 41/43, not-found (a) 5/6 and
(b) 47/48, MRR 0.839, recall@5 45/48, p50 16.4 s / p95 73.1 s - **every metric identical to step
22**. Exactly **one** question moved: **q042 `unverified` -> `verified` on `attempts` 2 -> 1**,
and the other **54 answers are byte-identical**. Gates: dev vs step 22 **exit 0**, dev vs
`repro-a` with the recorded D-090 q027 explanation **exit 0**, `--milestone` **exit 0**.

**Model-free test note:** the system `python` has no `pymupdf`; every command used
`.venv\Scripts\python.exe`.

## Definition of done

- [x] A stated number that is in the cited file name is not reported as a prose-number problem
- [x] Every other numeric rule is unchanged (wrong number, wrong page, real number all tested)
- [x] Stage 1, no model: only q042 moves, in the two runs recorded above
- [x] The full run is at least the step-22 **48/55**, with q042 `verified` and no question lost
- [x] Both dev gate comparisons and `--milestone` exit 0; not-found (a) does not drop
- [x] `EVAL.md` row, `STATUS.md`, `TRACKER.md` and the PROPOSED decision exist

## Context to read

`AGENTS.md`, `STATUS.md` (step 22 row and the 2026-12-13 session), `DECISIONS.md` D-010, D-017,
D-090, D-103, `generation/verify.py` (`prose_number_problems`, `stated_numbers`, `_NUMBER`),
`generation/test_verify.py`, `generation/prompt.py` (`PROMPT_VERSION`, the passage heading),
`eval/score.py`, `eval/gate.py`, `EVAL.md` (Regression gate).

## Expected output

```
>>> verify.prose_number_problems(
...     'This fact is stated in Das 1970 [1].',
...     [{'n': 1, 'file': '1970_Das_Beliefs.pdf', 'page': 1}],
...     read_page=lambda name, page: 'Fifty species ... (Das, 2004).')
[]
>>> verify.prose_number_problems(
...     'This fact is stated in Das 1970 [1].',
...     [{'n': 1, 'file': '2004_Other.pdf', 'page': 1}],
...     read_page=lambda name, page: 'Fifty species ... (Das, 2004).')
['[1] the sentence states 1970, but that number is not on 2004_Other.pdf page 1']
```

## Risks

- **A wrong year that equals the label year is masked.** The rule is narrow but not free: an answer
  citing a 1970 document may state `1970` without page support. The year is genuinely that
  document's year, so the statement is true, and the test pins the case where the year belongs to
  a different document.
- **The prompt version moves.** Every cached answer is invalidated once. That is the D-017 rule and
  is expected.
- **A live run can differ from the screen.** The retry path consumes fewer attempts once q042
  verifies, so the full run is the gate, not the screen.
