# Step 21: the table route's passage carries the page's numeric window

**Goal:** stop showing the model the opening of a long table page while the answering rows sit at
its end. For the table route only, each passage is built from a short head, the query-term window
and the page's densest numeric window, inside the current character budget rather than above it.

**Needs approval to start:** yes - **no start line exists yet.** The 2026-11-27 chat exchange
("what is the next step", the agent naming passage evidence coverage as the recommendation, then
"approved owner") is recorded above as the agent's account of that instruction, but
`APPROVALS.md` carries **no step-21 row** as of 2026-11-28 - its last entry is step-20 completion -
and no `OWNER:` commit mentions step 21. So this file is a **draft waiting on the owner's start
line**: do not begin the tasks below until that line is written in `APPROVALS.md`.

## Why

The step-20 run scores **44/55**; its 11 failures are q015, q020, q026-q030, q044, q045, q046,
q048. Reconstructing what the model was shown (the run's `retrieved` pages rendered through
`corpus.context_for(page_text, tokens(search_question))`) and searching for each question's
`gold_quote`:

- **11 of 48 answerable questions never see their gold_quote in the passage**, and **6 are among
  the 11 failures**: q015, q026, q027, q028, q030, q045.
- For q026/q027/q028/q030 the **gold page is in the top 5** and the quote sits at **3,383-3,658 of
  3,782 characters (89-97 % of the page, the last table rows)**, while the selected window ended at
  2,447-3,025. q026-q028 then cite nothing and q030 fails its citation.
- q015 and q045 have no gold page in the top 5, so this step cannot reach them; they are left to a
  retrieval step.

The cause is structural: `corpus.context_for` shows a 700-character page opening plus a
1,200-character window chosen by query-term density. A table page's rows often repeat none of the
question's words, so the window never lands on them. Steps 16 and 20 showed the pattern that
works: move the placement, leave the ranking, `k`, the prompt and every non-matching route
byte-identical.

Stage-1 measurement over the 55-question set (stored step-20 retrieved pages, no model call) of the
policy in this file:

| Policy | gold_quote coverage | mean passage chars | max question chars |
|---|---|---|---|
| current | 37/48 | 8,055 | 10,715 |
| this step | **42/48** | **7,778** | **9,483** |

(Re-measured independently on 2026-11-28 - `reports/stage1-remeasure-2026-11-28.md`. With the `cover` flag the pipeline actually passes for the two list questions the same measurement reads 38/48 -> 43/48; the gain set is identical either way. The earlier 7,976 / 9,936 came from a prototype that appended the numeric window even when it overlapped the term window.)

Gained: q026, q027, q028, q030, q050; lost: none. Table-route character deltas are negative on 12
of 13 questions (q047 -1,886, q046 -2,138) and positive only on q030 (+174). That matters because
D-073 measured the table prompt at the 4,096-token limit; this step must not add text.

## Tasks

1. `corpus.py`: add constants `NUMBERS_HEAD_CHARS = 300`, `NUMBERS_WINDOW_CHARS = 900`,
   `NUMERIC_WINDOW_CHARS = 450`, `NUMERIC_MIN_CHARS = 1500` and
   `numeric_window(text, width=NUMERIC_WINDOW_CHARS)` - the contiguous window with the most digits,
   ties broken by the earliest start, deterministic and no model call.
2. `corpus.py`: `context_for(text, terms, cover=(), numbers=False)`. With `numbers=False` the
   output is **byte-identical** to today's. With `numbers=True` and a page longer than
   `NUMERIC_MIN_CHARS`, return head (300) + the query-term window (900, honouring `cover`) + the
   numeric window (450) when the two windows do not overlap; on overlap return head + term window.
   Shorter pages keep the current passage.
3. `corpus.py`: `search(index, query, k=4, cover=False, numbers=False)` passes the flag through to
   `context_for` and documents that ranking and `k` do not change.
4. `generation/answer.py`: `numbers=routed["route"] == "table"` at the one `search_pages` call.
   No other route changes.
5. `generation/prompt.py`: `PROMPT_VERSION` `s6-6` -> **`s6-7`**, because a cached table answer was
   produced from a different passage and must not be replayed (D-017).
6. `test_corpus.py`: the default placement is still byte-identical; `numbers=True` puts the numeric
   window in the passage on a long page and is a no-op on a short one; an overlapping numeric window
   is not repeated; the numbers passage is never longer than `HEAD_CHARS + WINDOW_CHARS + 3`.
7. Stage 1 recorded: the coverage and character table above, recomputed with the shipped function.
8. Full 55-question eval (`CHAT_CACHE=0`) on the installed pipeline; score; compare with the
   step-20 run question by question.
9. `eval/gate.py` against the step-20 run and against the accepted baseline `2026-11-24-repro-a`
   (with the recorded D-090 q027 explanation), dev and `--milestone`; record exit codes.
10. Docs: one `EVAL.md` Results row, `STATUS.md` (step row, measured facts, log line), `TRACKER.md`,
    `DECISIONS.md` PROPOSED D-101, and tick these boxes only where verified.

## Definition of done

- [ ] `numbers=False` is byte-identical for every current caller (test asserts it)
- [ ] The table route's passages contain the numeric window; other routes are unchanged (test + stage 1)
- [ ] No table-route question's passage budget grows: total chars at or below the current policy on the 55-question set
- [ ] Stage-1 coverage rises from 37/48 to at least 41/48 with no question losing coverage
- [ ] The new tests pass and every earlier `test_corpus.py` case still passes
- [ ] The full run is scored, compared with the step-20 run, and every status change is explained
- [ ] `eval/gate.py` exits 0 on dev against the predecessor, on dev against the accepted baseline with the D-090 explanation, and on `--milestone` both ways
- [ ] `EVAL.md` row, `STATUS.md`, `TRACKER.md` and PROPOSED D-101 exist

## Context to read

`AGENTS.md`, `STATUS.md` (2026-11-27 entries), `reports/improvement-review-2026-11-27.md`,
`DECISIONS.md` D-017, D-041, D-071, D-073, D-090, `corpus.py` (`best_window`, `context_for`,
`search`), `generation/answer.py` (the `search_pages` call), `generation/prompt.py`,
`retrieval/hybrid.py`, `test_corpus.py`, `eval/SCORE*`.

## Expected output

```
>>> page = open(...).read()            # a 3,782-character table page
>>> "3,615".__class__                  # the row at 96% of the page
>>> txt = corpus.context_for(page, corpus.tokens("...area under ginger..."), numbers=True)
>>> "3615" in txt or "3,615" in txt
True
>>> corpus.context_for(page, terms) == corpus.context_for(page, terms, numbers=False)
True
```

## Risks

- **The numeric window can be irrelevant.** A table page whose densest digits are a page number or a
  year could displace nothing useful; the head shrinks 700 -> 300 to pay for it, and `cover` still
  moves the term window. The full run, not the coverage screen, is the gate.
- **The table prompt is near the token limit (D-073).** Measured here as a character *decrease* on
  10 of 12 table questions; the run records `prompt_tokens` per answer so any truncation would show
  as a refusal, and the gate would see it.
- **A cache could replay an old table answer.** `PROMPT_VERSION` moves to `s6-7` for exactly that
  reason; the eval also runs with the cache off.
- **q015 and q045 are not addressed.** Their gold page is not retrieved; claiming this step fixes
  them would be wrong.
