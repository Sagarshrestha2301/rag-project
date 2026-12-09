# Step 22: the citation parser accepts the passage-heading line, so the table window can ship

**Goal:** make `generation/verify.py` read the citation line the model copies from the prompt's
passage heading (`[2] Das 1970, page 2, file <name>.pdf, p. 2: "..."`), then turn the step-21
numeric window on and re-measure the full set. Two of the three step-21 losses are this parse
defect; the third is a different defect and is not claimed here.

**Needs approval to start:** yes - **approved 2026-11-29.** The owner's chat instruction "Open
step 22 for D-101 option (c): make the citation parser accept the heading-shaped line and
re-measure the table numeric window" is the start approval; the line
`2026-11-29 | start | step 22 | owner` was typed in `APPROVALS.md` and committed with an `OWNER:`
message before the code was written, as on every earlier approval.

## Why

Step 21 measured the table route's numeric window at **45/55 against 44/55** and was rejected
(D-101, D-102) because the dev gate failed rule 1 on **q025 and q047**. The cause was recorded as
a citation-parse failure: the model echoed the prompt's heading (`PASSAGE [2] — Das 1970, page 2,
file <name>`) into its citation line, `_CITATION` requires the file name immediately after `[n]`,
so no citation parsed and the answer became `unverified`.

Re-read on 2026-11-29 against the stored run (`eval/runs/2026-11-29-step21-table-window/`), the
three losses split:

| Question | Stored answer's citation line | What actually fails |
|---|---|---|
| **q025** | `[2] Das 1970, page 2, file <name>.pdf, p. 2: "Believe in taboos ... 139 69.85"` | heading not parsed; the same line is also left in the body, so the numeric rule reads `1970` out of the file name |
| **q047** | `[4] Das 1970, page 2, file <name>.pdf, p. 2: "Believe in taboos ... 139 69.85"` | same as q025 |
| **q042** | `[1] <name>.pdf, p. 1: "Fifty species of bamboos are already recorded in Nepal (Das, 2004)."` | the line **parses and its quote verifies**; the failure is the numeric rule: the answer says "This fact is stated in Das 1970 [1]" and `1970` is not on page 1 |

So the parser change recovers **q025 and q047**, and also removes their false numeric complaint
because a recognised citation line is stripped from the body. **q042 is a different defect** (a
year copied from the label into the answer prose) and this step records it rather than widening
to fix it. Claiming all three would be wrong, which is why this file says two.

The probe above is a read-only reconstruction on the stored answers: with the heading pattern and
the strict pattern's file/page/quote checks, q025 and q047 return no file, page or quote problem,
and their only numeric complaint disappears once the heading line is stripped. No model call was
made.

## Tasks

1. `generation/verify.py`: add `_HEADING_CITATION`, matching
   `[n] <label>, page <printed page>, file <name>, p. <page>: "quote"`, narrowly keyed on the
   literal `file ` keyword so no existing form moves and no arbitrary prose becomes a citation.
   Parse it as a per-line fallback **after** `_CITATION`; a line the strict pattern accepts is
   never re-read by the fallback.
2. `generation/verify.py`: strip heading-shaped lines wherever `_CITATION` is stripped today
   (`inline_numbers`, `prose_number_problems`), so a citation line is never counted as answer
   prose. Update the module docstring with the shape and why it exists.
3. `generation/test_verify.py`: new cases - the heading line verifies; its quote on the wrong page
   still fails; a line with the label but no `file` keyword is not parsed; a heading line naming a
   different file fails; `1970` in the file name no longer becomes a prose number; every existing
   strict form parses exactly as before.
4. Stage 1, **no model call** (`scripts/screen-heading-citations.py`): re-parse the stored answers
   of every `eval/runs/*/run.jsonl`, recompute citations and verification, write each run to a
   temporary copy and score it with `eval/score.py`; report every question whose status or score
   moves, per run. Expected: q025 and q047 only, in the step-21 run; nothing in any other run.
5. `corpus.numbers_enabled()`: the table route's numeric window becomes the **default** (the flag
   still turns it off), and `generation/prompt.py` moves `PROMPT_VERSION` `s6-7` -> **`s6-8`**
   because a cached table answer built from the old passage must not be replayed (D-017).
6. Full 55-question run, cache off, on the installed pipeline; score; compare with the step-21 run
   question by question and with the step-20 run (the live pipeline before this step).
7. `eval/gate.py`: dev against the step-20 run (start of step), dev against the accepted baseline
   `2026-11-24-repro-a` with the recorded D-090 q027 explanation, and `--milestone` (held-out)
   both ways; record every exit code. If rule 1 still lists q042 alone, the entry is explained as
   the numeric-label defect above, not as a parser failure.
8. Docs: one `EVAL.md` Results row, `STATUS.md` (step row, measured facts, log line),
   `TRACKER.md`, and PROPOSED D-103 with the measured numbers and the q042 correction to D-101's
   wording. Tick these boxes only where verified.

## Definition of done

- [x] Every strict citation form parses exactly as before (test asserts file, page and quote)
- [x] The heading line parses only when it carries `, file <name>, p. <n>: "quote"`; a label
      without the `file` keyword is not a citation (test)
- [x] A heading line naming the wrong file or page still fails (test)
- [x] A recognised heading line is not counted as answer prose, so the file name's `1970` is not a
      stated number (test)
- [x] Stage 1, no model: re-scoring every stored run flips **q025 and q047 only**, in the step-21
      run, and changes no other question in any run
- [x] With the numeric window on, the full run keeps the four step-21 gains (q026, q027, q028,
      q046) and q025/q047 verify
- [x] The dev gate exits 0 against both baselines (with the D-090 q027 explanation against
      `repro-a`) and `--milestone` exits 0 both ways; not-found (a) does not drop
- [x] `EVAL.md` row, `STATUS.md`, `TRACKER.md` and PROPOSED D-103 exist, and q042 is recorded as
      the separate numeric defect it is

## Context to read

`AGENTS.md`, `STATUS.md` (step 21 and 2026-11-29 entries), `steps/21-table-passage-window.md`,
`DECISIONS.md` D-017, D-041, D-090, D-101, D-102, `generation/verify.py` (`_CITATION`,
`parse_citations`, `inline_numbers`, `prose_number_problems`), `generation/test_verify.py`,
`generation/prompt.py` (`build_system`'s passage heading, `PROMPT_VERSION`), `corpus.py`
(`numbers_enabled`, `context_for`), `eval/score.py`, `eval/gate.py`, `EVAL.md` (Regression gate).

## Expected output

```
>>> line = ('[2] Das 1970, page 2, file 1970_Das_Beliefs.pdf, p. 2: '
...         '"Believe in taboos and superstitions 139 69.85"')
>>> verify.parse_citations(line)[0]["file"]
'1970_Das_Beliefs.pdf'
>>> verify.parse_citations(line)[0]["page"]
2
>>> verify.parse_citations('[2] Das 1970, p. 2: "x"')          # no `file` keyword, no name
[]
>>> verify.parse_citations('[1] a.pdf, p. 2: "x"')            # strict form, unchanged
[{'file': 'a.pdf', 'page': 2, ...}]
```

## Risks

- **The fallback could accept prose.** It is keyed on the literal `file ` keyword plus
  `, p. <n>:`, and it still has to name the passage's own file and page and carry a quote that is
  on that page, so a wrong line fails later rather than passing here. Tests pin the refusals.
- **q042 stays a failure.** Its numeric complaint is real under the current rule; if the re-run
  reproduces it, rule 1 has one explained pass-to-fail entry and the owner's verdict decides
  whether the table window is kept. Do not widen this step to the numeric rule without its own
  measurement.
- **Flipping the default changes the live pipeline.** The run is the gate; if it fails, the flag
  goes back to off and the step records that, as step 21 did.
- **Daemon drift.** The machine runs Ollama 0.40.19, not the pinned 0.40.18; statuses compare,
  text does not (step 21's caveat). Stage 1 is the no-model evidence; the full run is the gate.
