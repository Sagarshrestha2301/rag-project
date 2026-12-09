# Step 23: re-measure the table-chunk pass against the step-22 pipeline

**Goal:** measure `retrieval/tables.py` (the `CHAT_TABLE_RETRIEVAL` pass that merges the pages
whose cleaned table rows match the question) against the current pipeline, and decide whether it
stays off as D-070 concluded or is accepted. Nothing in this step is new machinery: the module,
its 11 cases, its flag and its measurement script all exist.

**Needs approval to start:** yes - **approved 2026-12-09.** The owner's chat instruction
"Re-measure the existing table-chunk retrieval behind CHAT_TABLE_RETRIEVAL and compare it with the
step-22 baseline" is the start approval; the line `2026-12-09 | start | step 23 | owner` was typed
in `APPROVALS.md` and committed with an `OWNER:` message before the measurement, as on every
earlier approval.

## Why re-measure what D-070 already measured

D-070 measured this pass on 2026-11-20: of 13 table-route questions the gold page was already in
the top 6 for every answerable one, the pass gained **none**, removed **q046's**, and the full run
scored 33/55 against 37/55 with the dev gate failing rule 1. Every one of those numbers was
produced by a different pipeline than the one in the tree today:

| Then (D-070) | Now |
|---|---|
| 97-document corpus, page BM25 at 45/48 | **186 documents**, page BM25 at 45/48 |
| prompt `s6-2`-era, no per-sentence evidence | `s6-6` rules, `s6-8` with the table numeric window **on by default** (step 22) |
| citation line: strict form only | heading-shaped line parses (step 22) |
| table route passages: prose window only | table route passages carry the **densest numeric window** |

The two changes that matter for this experiment are the last two: the table route's passage text
is now built differently, and three of the questions D-070 lost or could not verify (q025, q026,
q027, q028, q046) have moved since. A result from the old pipeline cannot decide the new one.

## Tasks

1. **Stage 1, no model call** (`scripts/measure-table-retrieval.py`, run against the current
   `index/`): for every question the router sends to `table`, print the BM25 pages, the pages the
   pass adds, the pages it displaces, and whether a gold page is present before and after.
2. **Stage 1b, no model call**: for each page the pass adds, compare two passage renderings -
   `context_for(page_text, terms)` (what `merge()` builds today) and the same call with
   `numbers=True` (what the table route now gets for its own pages) - and report whether the
   question's `gold_quote` is inside one, both or neither. This measures the known seam: `merge()`
   predates step 21/22 and does not pass the numeric window through. **No code changes in stage 1**;
   if a rendering difference is measured, task 5 covers the narrow fix.
3. **Full 55-question run** with `CHAT_TABLE_RETRIEVAL=1`, everything else as shipped
   (numeric window on, cache off, `qwen3.5:4b`, temperature 0, seed 0), label
   `step23-table-chunk-retrieval`.
4. **Compare** question by question with the **step-22 run**
   (`eval/runs/2026-11-29-step22-heading-citation/`, the baseline this step is measured against)
   and with `2026-11-24-repro-a`.
5. **Only if stage 1b measures it**: pass the table route's numeric window through the added pages
   (`merge(..., numbers=True)` or an equivalent explicit argument), with a case in
   `retrieval/test_tables.py` that pins both branches. This is the one code change this step may
   make; anything wider is a new step.
6. `eval/gate.py`: dev against the step-22 run, dev against `repro-a` with the recorded D-090 q027
   explanation, and `--milestone` (held-out) both ways; record every exit code.
7. Docs: one `EVAL.md` Results row, `STATUS.md` (step row, measured facts, log line), `TRACKER.md`,
   and PROPOSED D-104 with the numbers. If the gate refuses the pass, the flag stays **off** and
   the step records that, as steps 21 and 22 did.

## Definition of done

- [ ] Stage 1 lists, for every table-route question, the pages the pass adds and displaces, and
      whether a gold page is still present - with no model call
- [ ] Stage 1b measures the numeric-window seam on the added pages and reports both renderings
- [ ] The full run is 55/55 rows with cache off and the flag on, and the step-22 baseline is a
      55/55 run (not the 13-row folder that was found in the tree)
- [ ] Every question whose status moved is listed by id, and each is explained
- [ ] The gates exit codes are recorded; a rule-1 entry is explained in writing or the pass is
      rejected
- [ ] `retrieval/test_tables.py` passes, plus any case added in task 5
- [ ] `EVAL.md` row, `STATUS.md`, `TRACKER.md` and PROPOSED D-104 exist; D-070 is quoted as the
      earlier measurement it supersedes or confirms

## Context to read

`AGENTS.md`, `STATUS.md` (step 21/22 entries, 2026-12-09), `steps/21-table-passage-window.md`,
`steps/22-heading-citation-line.md`, `DECISIONS.md` D-069, D-070, D-073, D-101, D-102,
`retrieval/tables.py`, `retrieval/test_tables.py`, `scripts/measure-table-retrieval.py`,
`generation/answer.py` (the retrieval block), `corpus.py` (`context_for`, `search`,
`numbers_enabled`), `eval/gate.py`, `EVAL.md` (Regression gate).

## Expected output

```
>>> # stage 1, table route only, current index
>>> # q026: BM25 pages Das p2, ... | added: Das p6 (via table) | displaced: ... | gold before: yes | gold after: yes
>>> # stage 1b, the added page's own passage
>>> len(context_for(page_text, terms))                      # merge() today
1204
>>> len(context_for(page_text, terms, numbers=True))        # the table route today
1890
```

## Risks

- **A repeat of D-070.** If the pass again adds no gold page and displaces one, that is the answer,
  not a failure of the step: the flag stays off and D-104 records the second, current measurement.
- **The numeric-window seam.** `merge()` builds its added pages without the window, so the pass
  could be under-measured by its own call site rather than by its idea. Stage 1b exists to measure
  that before any full run, and task 5 is limited to that one argument.
- **The prompt budget.** `merge()` replaces the weakest passages rather than appending, so the
  prompt does not grow; if a measurement shows it growing, the change is not the one D-069 meant.
- **Daemon.** 0.40.19 is installed, not the pinned 0.40.18; statuses compare across daemons on this
  machine (recorded since step 16), answer text does not.
