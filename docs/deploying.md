# Where could the backend and the model actually run?

Answer first, reasons after: **there is no host that runs this system unchanged.** It is built
to run on one machine with no network, and three of its four moving parts are files that
git does not carry. A public deployment is a scope decision for the owner (AGENTS.md rule 6
and rule 9), not a configuration change.

This page lists what the backend actually is, why a normal host cannot take it, the four
places it *can* run, and the short list of things only the owner can do.

## What "the backend and the model" means here

| Part | What it is | Where it comes from |
|---|---|---|
| **HTTP server** | FastAPI served by uvicorn, one process, `ui/server.py`. Host is hardcoded to `127.0.0.1` (`ui/server.py:166`); port comes from `UI_PORT` (default 8000, or 8300-8599 when Windows reserves 8000, D-091). | The repo. This is the only part a bare clone has. |
| **LLM** | Ollama on `127.0.0.1:11434` (`OLLAMA_URL`), model `qwen3.5:4b` (4.2B, Q4_K_M, 3.3 GB), 4096-token context, temperature 0, thinking off. | `ollama pull qwen3.5:4b` in the approved download window. |
| **Page index** | `index/pages.json`, `index/parsed/`, `index/chunks.jsonl` (11,334 chunks), `index/lancedb/`, `index/manifest.sqlite` (anon.), `index/answer-cache.json` — **121,179,683 bytes (121 MB)**, measured on the live 187-file / 2,669-page corpus on 2026-12-11. | `python -m ingest.pipeline build`. Gitignored. |
| **Corpus + embedder** | 187 PDFs in `data/corpus/` (served to the citation viewer by `GET /pdf/{name}`) and `models/bge-small-en-v1.5` (129 MB, embeddings on CPU). | Owner's documents; download. Both gitignored. |

Total payload to move to another machine: the 121 MB index (as measured above), the PDFs, the 129 MB embedder
and a 3.3 GB model pull. **Not measured:** the corpus's size on disk and the time to
transfer this set.

Runtime environment, from `requirements.txt` (Python 3.12 pinned): FastAPI, uvicorn,
sentence-transformers, torch (CPU build), lancedb, PyMuPDF, pdfplumber, `rapidocr`
(OCR is a Python package here, not a system Tesseract binary — the stack table in the
README said Tesseract and was corrected).

## Why a normal host refuses it

- **No build recipe.** There is no `Dockerfile`, no `Procfile`, no `render.yaml`, no
  `fly.toml`. The launchers are PowerShell (`scripts/launch-llm.ps1`, `scripts/open-chat.ps1`).
- **A bare clone answers nothing.** `data/`, `models/`, `index/` are gitignored by design, so
  a fresh clone has no corpus, no embedder weights and no index. Anything that deploys "from
  the git repo" (Vercel, Netlify, Render's auto-build) deploys a web app with nothing behind it.
- **It needs a model server, not just a web framework.** Ollama must be running with
  `qwen3.5:4b` resident. Free tiers give 512 MB to 1 GB of RAM and no GPU.
- **Streaming and latency.** Answers are streamed as NDJSON, p50 **15.1 s** end to end on an
  RTX 3050 4 GB. Serverless functions with short response limits and cold starts are a poor fit.
- **Rule 6.** Offline at runtime, no network calls in application code, **localhost only**,
  CSP `connect-src 'self'`. Exposing it publicly is a deliberate exception, not a setting.
- **`127.0.0.1` is not reachable from outside a container.** Even in Docker, uvicorn bound to
  loopback is invisible to the host's port mapping. Either change `ui/server.py:166` (code
  change, needs its own approved step) or put a reverse proxy in the same container so it
  reaches loopback.

## The four realistic options

| | Where | What it takes | Cost | Real risk |
|---|---|---|---|---|
| **A** | **This laptop, no deploy** | Nothing. `scripts/open-chat.ps1 -Start`. | 0 | None. A reader runs the Quickstart themselves; the README ships screenshots. |
| **B** | **This laptop + a tunnel** (`cloudflared tunnel --url http://127.0.0.1:8300`, or `tailscale funnel`) | No code change: the tunnel dials loopback, so the hardcoded `127.0.0.1` is fine and the page stays same-origin for the CSP. Needs an owner decision (rule 6) + an approved step. | 0 (free tier) | **No auth.** Anyone with the URL can ask questions *and* download every corpus PDF via `/pdf/{name}`. Needs a password proxy or a time-boxed window. |
| **C** | **A rented GPU box** (RunPod, Vast.ai, Hetzner GPU, Lambda) | Dockerfile, index + PDFs + embedder uploaded, `ollama pull qwen3.5:4b`, bind/proxy fix, restart on reboot. A real step file with a DoD. | Per-hour; **not measured here**, check the provider | Cost while idle, and the box serves the corpus publicly unless you add auth. Latency on a comparable GPU is expected to be near the 15.1 s figure but **not measured**. |
| **D** | **A CPU-only VPS** (Hetzner CX, Fly, Railway) | Same as C, no GPU. `torch` CPU build already. | Low per month | Generation on CPU is **not measured** — the 15.1 s p50 and 10.5 tok/s figures are from the RTX 3050. Expect substantially slower answers, and 3.3 GB of model plus torch must fit in RAM. |

**Verdict for a CV:** **A now, optionally B for a short demo window.** C and D buy a URL and
then a maintenance bill for a system whose selling point is that it runs offline. If a live
link matters, B is the only option that keeps the GPU, the corpus and the index where they
already are, and it can be switched off in one command.

## What only the owner can do

1. **Decide whether the app may be reachable from outside this machine at all.** Rule 6 says
   localhost only; a demo URL contradicts it. That means a `DECISIONS.md` entry
   (PROPOSED by an agent, accepted by the owner) plus a start approval in `APPROVALS.md`
   before any tunnel, Dockerfile or bind change is written. Agents cannot do this.
2. **Fill in the GitHub repo fields.** `gh` is installed but not authenticated in this
   environment, so **Description** and **Topics** are still empty. Set them in the browser:
   Description = one line about offline RAG with verified citations; Topics =
   `rag`, `retrieval-augmented-generation`, `offline`, `ollama`, `bm25`, `fastapi`,
   `citation-verification`, `python`.
3. **If going to C or D:** approve the step, decide about auth, and decide whether the corpus
   being downloadable is acceptable.
4. **If staying at A:** nothing else. The README, the three screenshots in `docs/img/` and
   `docs/manual.html` already carry the story.

## If someone just wants to run it

Point them at `RUNNING.md` and the Quickstart in `README.md`. They need: Python 3.12, Ollama
with `qwen3.5:4b`, `models/bge-small-en-v1.5`, and `data/corpus/` — then
`python -m ingest.pipeline build` produces `index/` in one command. A rebuild of an unchanged
corpus takes ~2 s; a full build of 2,669 pages is measured in `reports/full-ingestion.md`.
