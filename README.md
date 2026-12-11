# Offline RAG over government reports and papers

Question answering over 186 scanned and digital documents (2,669 pages), **fully offline**, where
every answer carries a page citation and **every quotation is machine-checked verbatim
against the page it names**. Click a citation and the PDF page opens with the exact quoted
sentence highlighted:

![The chat answering a rainfall question, with a verified citation chip](docs/img/ui-answer.png)

Runs on one Windows machine with no internet: local embeddings, local BM25, a 4B local LLM,
and a CPU-only retrieval stack, on a 4 GB-laptop-GPU budget.

**Target machine:** Windows 11, RTX 3050 4GB VRAM, 16GB RAM. No internet at runtime.

## What it does

- **Answers with evidence, not vibes.** A model-written answer only counts as `verified` if
the quoted sentence appears verbatim on the cited page; otherwise the pipeline re-asks once
with the failure as feedback, and reports `unverified` rather than pretending.
- **Honest about absence.** The corpus has real OCR holes, so an unanswerable question
returns "not found in the indexed documents" plus a count of the pages that stayed
unreadable after OCR, instead of inventing an answer.
- **Retrieval you can inspect.** The UI has an evidence rail listing the retrieved passages,
and a debug tab with the route, timings and token counts behind each answer.
- **Scale-aware ingestion.** A resumable pipeline with a SQLite manifest, per-document
crash isolation, duplicate detection, backups and incremental batch adds, built for waves of
thousands of documents (see `reports/20k-ingestion-plan.md`).

## Results (measured, from `EVAL.md`)

55 question gold set (45 dev, 10 held-out), scored by code against gold pages, gold quotes
and gold numbers. Last accepted configuration is the **step-22** run,
`eval/runs/2026-11-29-step22-heading-citation/`, on `qwen3.5:4b`, temperature 0, seed 0,
`num_ctx` 4096:

| Metric | Result |
|---|---|
| **Answers passed** | **48/55** (dev 41/45, held-out 7/10) |
| Retrieval recall@5 | 45/48 |
| Retrieval MRR | 0.839 |
| Citation correctness | 44/48 |
| Numeric exact match | 41/43 |
| Not-found accuracy | 5/6 (a) unanswerable questions · 47/48 (b) answerable ones |
| End-to-end latency | p50 **15.1 s** on the target laptop |

What is unusual about this repo is not those numbers, it is that **changes are allowed to
fail**: a change is measured, and if the regression gate refuses it, it ships off and the
losing numbers stay in `EVAL.md` and `DECISIONS.md`. Two examples: a cross-encoder rerank was
built, measured and **left off** because it failed the gate in both configurations (D-081),
and the table-chunk retrieval pass gained no gold page while losing one, so it does not ship
at all (D-104). The table-route numeric window was the opposite case: it gained four
questions but broke three citation parses (D-102, option a), so the *next* step fixed the
citation parser instead of deleting the winner (step 22, D-103).

## How it fits together: backend and frontend

One FastAPI process serves both. There is **no separate frontend build and nothing to
deploy**: the frontend is static files that the backend streams answers to, which is what
keeps the app runnable with the network unplugged.

| | Where it lives | What it is |
|---|---|---|
| **Frontend** | `ui/static/` (5 files + vendored pdf.js) | Vanilla HTML/CSS/JS, no bundler, no framework. Chat UI, five answer states, citation chips, evidence rail, debug tab, theme switch, conversation export, and a pdf.js citation viewer that highlights the quoted sentence. |
| **Backend** | `ui/server.py` + `generation/` | FastAPI on `127.0.0.1` only. NDJSON token stream, intent router, follow-up condensation, answer cache, not-found gate, prompt `s6-8`, verifier, one retry, `GET /pdf/{name}`. |
| **Retrieval** | `retrieval/` + `corpus.py` | Page-level BM25, a table-chunk pass behind a flag, and one owner of page text, page words and page paths. |
| **Ingestion** | `ingest/` + `chunk/` | PDF parse, OCR fallback, table extraction, resumable manifest, chunking, CPU embeddings. |
| **Evaluation** | `eval/` | 55 questions, the scorer, the regression gate, and every recorded run. |

```mermaid
flowchart LR
  subgraph FE["Frontend - ui/static (vanilla JS, no build step)"]
    UI["chat UI<br/>app.js"]
    VIEW["citation viewer<br/>pdf.js"]
  end

  subgraph BE["Backend - ui/server.py (FastAPI, 127.0.0.1 only)"]
    ROUTE["intent router"] --> COND["condense follow-ups"] --> CACHE["answer cache"]
    CACHE --> RET["page-level BM25<br/>retrieval/ + corpus.py"]
    RET --> GATE["not-found gate"]
    GATE --> PROMPT["prompt s6-8"]
    PROMPT --> LLM["local LLM<br/>qwen3.5:4b via Ollama"]
    LLM --> VER["verifier<br/>quote must be verbatim<br/>on its cited page"]
    VER -->|fails once, with feedback| PROMPT
    VER --> ANS["answer + citation chips"]
  end

  UI -->|"POST /api/chat - NDJSON stream"| ROUTE
  ANS --> UI
  UI -->|"GET /pdf/{name}"| VIEW
  VIEW -->|"highlighted quote"| UI
```

Ingestion, the half that turns documents into something searchable:

```mermaid
flowchart LR
  CORP["data/corpus<br/>186 indexed documents<br/>2,669 pages"] --> PARSE["parse<br/>PyMuPDF"]
  PARSE --> OCR["OCR fallback<br/>Tesseract"]
  OCR --> ASM["pages.json<br/>+ manifest.sqlite"]
  ASM --> CHUNK["chunking<br/>text, one chunk per table"]
  CHUNK --> EMB["embeddings<br/>bge-small-en-v1.5, CPU"]
  EMB --> IDX["index/chunks.jsonl<br/>11,334 chunks"]
```

The full UI contract (states, payload, CSP, accessibility) is in `ui/SPEC.md`; the
component choices and rejected alternatives are in `ARCHITECTURE.md`.

## Screenshots

All three are real states of this app, captured from the running server by
`scripts/capture-screenshots.mjs` (headless Chrome, the same plumbing the Step 7 checks use).
Re-run it when the UI changes.

| An answer that passed the verifier | The cited PDF page, quote highlighted | A question the corpus cannot answer |
|---|---|---|
| ![verified answer](docs/img/ui-answer.png) | ![citation viewer](docs/img/ui-citation.png) | ![not found, with the OCR warning](docs/img/ui-not-found.png) |

The middle one is the point of the project: the answer said **540 mm**, the verifier proved
that sentence exists on page 2 of that PDF, and the reader can see it for themselves.

## Stack

| Layer | Choice |
|---|---|
| Language | Python 3.12, pinned in `requirements.txt` / `requirements.lock.txt` |
| Parsing | PyMuPDF, RapidOCR (`rapidocr`) for pages with no text layer |
| Chunking | Section-bounded text chunks plus one chunk per table |
| Embeddings | `bge-small-en-v1.5` on **CPU** (chosen by benchmark over two alternatives, D-054) |
| Retrieval | Page-level BM25 (hybrid + reranker built, measured, rejected: D-056, D-081) |
| LLM | `qwen3.5:4b` via Ollama on `127.0.0.1:11434` (won a 30-case oracle comparison, D-047) |
| Serving | FastAPI + vanilla JS, localhost only, CSP with `connect-src 'self'` |
| Verification | Model-free Python suites: quote verifier 44 cases, corpus 16, table retrieval 14 |

## How this was built

This project was built by an AI coding agent under a written contract rather than ad hoc:
`AGENTS.md` (rules), `APPROVALS.md` (owner-only approval log), one reviewed step file per
change in `steps/`, `DECISIONS.md` (every design choice, including rejected ones) and
`EVAL.md` (every measured run). A change is only accepted if it passes the regression gate
against both the previous baseline and the baseline from the start of that step, and
not-found accuracy may never drop at all.

If you are reading this as a work sample, the parts worth opening are
`ARCHITECTURE.md` (trade-offs), `EVAL.md` (measurement discipline) and
`DECISIONS.md` (what was rejected and why). The prose is deliberately blunt: claims here are
either measured or marked "not measured".

### Running it yourself

`data/`, `models/` and `index/` are gitignored, so a bare clone does not answer questions:
the corpus, the embedder weights and the built index have to be on disk first. `RUNNING.md`
has the setup and every failure fix; the Quickstart below is the short version.

## Project status

Where the work currently stands, with the measured numbers and open decisions, is in
`STATUS.md`. First-time setup for the owner (git init, first commit, approvals) is in
`APPROVALS.md`. **No code is written or installed until the docs are approved and each step is approved separately.**

## Quickstart

The short version; options, checks and failure fixes are in `RUNNING.md`.

```powershell
# 1. Install into the project venv (Python 3.12; this machine has the pinned
#    interpreter at tools\python312, otherwise use any 3.12 install)
tools\python312\python.exe -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Ingest the corpus: parse (+OCR), chunk, embed on CPU. Only new or changed
#    documents are parsed, so a rebuild of an unchanged corpus takes ~2 s. Needs
#    models\bge-small-en-v1.5. Writes reports\full-ingestion.md on --report. The live
#    corpus (187 PDFs / 2,669 pages) and its measured build times are in RUNBOOK.md.
.venv\Scripts\python.exe -m ingest.pipeline build
.venv\Scripts\python.exe -m ingest.pipeline status --report

# 3. Start the model: Ollama on 127.0.0.1:11434, qwen3.5:4b, 30-minute keep-alive
.\scripts\launch-llm.ps1

# 4. Start the chat UI; it prints the port it bound (8000, or 8300-8599 when Windows
#    has reserved 8000, D-091) - open that address
.\scripts\open-chat.ps1 -Start
```

Everything runs offline and binds to localhost only. The launcher exports the
offline flags for Ollama. `data/`, `index/` and `models/` are gitignored: the
corpus and the embedder weights must already be on disk, and `ingest.pipeline build`
creates `index/` from them.

## Document map
| File | Purpose |
|---|---|
| `REQUIREMENTS.md` | What the system must do and its limits |
| `ARCHITECTURE.md` | Components, data flow, choices and rejected alternatives |
| `PLAN.md` | Step order (0-9) and approval gates |
| `STATUS.md` | Current state, log, next action. Updated after every work session |
| `DECISIONS.md` | Decision log and open decisions |
| `AGENTS.md` | Rules every coding agent must follow |
| `APPROVALS.md` | Owner-only record of step approvals (agents read, never edit) |
| `EVAL.md` | Evaluation set, metrics, regression gate, results |
| `docs/index.html` | The GitHub Pages landing page (static HTML, no scripts, no external assets); set Pages to `main` / `/docs` and it is the site root |
| `docs/deploying.md` | Why there is nothing to deploy, and the four places the backend and the model could actually run |
| `docs/manual.html` | Stand-alone manual for readers who will not open the repo; `reports/build_manual.py` regenerates it, and `scripts/manual-to-pdf.ps1` prints `docs/manual.pdf` for emailing |
| `steps/NN-name.md` | One file per step: tasks, definition of done, verification |

## Repository layout

What is where, and whether git tracks it. A `#` note on a folder says what it holds; the
`(generated, gitignored)` marker means do not commit it and do not treat it as source.

```
rag-project/
├── README.md                     # this file: document map and folder map
├── AGENTS.md                     # rules every coding agent follows (protected)
├── APPROVALS.md                  # owner-only approval log (protected; agents read, never write)
├── REQUIREMENTS.md               # what the system must do, and its limits
├── ARCHITECTURE.md               # components, data flow, rejected alternatives
├── PLAN.md                       # step order 0-9 and the approval gate before each step
├── STATUS.md                     # current state, measured facts, session log, proposals
├── DECISIONS.md                  # decision log; agents append PROPOSED entries only
├── EVAL.md                       # eval set, metrics, regression gate, result rows
├── RUNNING.md                    # how to start the model, the UI and the checks
├── TRACKER.md, STEP3-PLAN.md, STEP4-PLAN.md, env-report.md
│                                 # working notes for the steps they are named after
├── requirements.txt              # direct dependencies, pinned
├── requirements.lock.txt         # full resolved lock
├── steps/                        # one file per step: tasks, definition of done, verification
│   └── 00-…md … 09-…md
├── chunk/                        # Step 4: parsed pages -> chunks, one module per concern
│   ├── base.py                   # Block, Section, Chunk, DocMeta, the chunker registry
│   ├── structure.py              # heading detection, document blocks, section splitting
│   ├── text.py                   # section-bounded text chunks (never across a heading)
│   ├── tables.py                 # one table = one chunk, with caption/units/footnotes
│   ├── build.py                  # merges text + table chunks; no block used by both
│   ├── meta.py                   # year/publisher/doc_type from the path, then from page 1
│   ├── doc_context.py            # one cached 2-line context per document
│   ├── cli.py                    # python -m chunk.cli build   -> index/chunks.jsonl
│   ├── dense.py                  # python -m chunk.dense       -> index/lancedb + reports/index-size.md
│   ├── review.py                 # python -m chunk.review      -> artifacts/step4/review.html (10 chunks, 3 tables)
│   └── test_*.py                 # one suite per module; run the file directly
├── corpus.py                     # one owner for page text, page words and the page -> file path
├── ingest/                       # Step 3: PDF -> parsed pages, tables, OCR, verification
│   ├── base.py                   # page records and the parser registry
│   ├── text.py, tables.py, ocr.py, manifest.py
│   ├── drive.py                  # bounded Google Drive sample fetch + SHA-256 manifest
│   ├── cli.py                    # python -m ingest.cli build | verify
│   ├── pipeline.py               # Step 8: scan | parse | assemble | chunk | embed, resumable,
│   │                             #   manifest.sqlite, duplicates, status/report, backup/restore
│   ├── test_pipeline.py          # 11 cases: resume, changed file, duplicates, backup round trip
│   └── verify.py                 # cell check + the two review sheets the owner reads
├── eval/                         # the eval set and its scorer
│   ├── questions.jsonl           # 55 questions (gold answers, gold pages, dev/held-out)
│   ├── score.py, run_retrieval.py, run_generation.py, build_questions.py, build_review.py, make_fixtures.py
│   ├── fixtures/                 # hand-made scorer fixtures
│   └── runs/                     # recorded eval runs (committed on purpose)
├── ui/                           # chat UI: FastAPI + static files, no build step
│   ├── server.py                 # streams answers, serves /pdf/{name}, health endpoint
│   └── static/                   # index.html, app.js, styles
├── scripts/                      # PowerShell helpers: health, health report, launch, offline proof
├── benchmarks/                   # what was measured, and with what
│   ├── embeddings/run_embedder_bench.py   # the three-model comparison
│   └── llm/                      # oracle runs, scores per model, speed measurements
├── reports/                      # measured findings: embedder comparison, metadata, index size,
│                                 # parsing sample, manual test sheet, knowledge graph
├── data/                         (generated, gitignored) corpus PDFs in data/corpus (read-only)
├── index/                        (generated, gitignored) parsed pages + chunks.jsonl + lancedb/
│                                 #   + manifest.sqlite and per-document shards under parsed/shards
├── backups/                      (generated, gitignored) index snapshots from ingest.pipeline backup
├── models/                       (generated, gitignored) embedder weights, ~690 MB
├── logs/                         (generated, gitignored) health log, build logs, download manifests
├── artifacts/                    (generated, gitignored) review sheets, step evidence,
│                                 #   plus owner-kit/ which is force-added because it is text
├── tools/                        (generated, gitignored) python312 interpreter, installer, prototypes
└── .venv/                        (generated, gitignored) the project virtual environment
```

The split matters more than the list: **source and record** are tracked, **anything
regenerated** is not. `data/`, `index/`, `models/`, `logs/`, `artifacts/`, `tools/` and
`.venv/` are gitignored, so `git status` stays readable and no 100 MB artefact enters
history. Two of them repay a note, because someone always asks:

- `tools/python312` (70 MB) is the interpreter `.venv` is built on (`pyvenv.cfg` points at
  it). Deleting it breaks every Python command in the project.
- `models/` holds `bge-small-en-v1.5` (129 MB, in use), `multilingual-e5-small` (470 MB,
  the alternative in D-054) and `all-MiniLM-L6-v2` (88 MB, rejected on measurement). Only
  the third is removable without touching a decision, and only after its entry is dropped
  from `benchmarks/embeddings/run_embedder_bench.py`.

## Workflow
1. Run `git status` (stop if not clean). Read `AGENTS.md`, then `STATUS.md`, then the current `steps/NN-*.md`.
2. Work on exactly one step that has a start approval in `APPROVALS.md`.
3. Verify against the step's definition of done and `EVAL.md`.
4. Update `STATUS.md` (and `DECISIONS.md` if anything was decided).
5. Stop and wait for the owner's approval before the next step. Only the owner records approvals and tags steps.
