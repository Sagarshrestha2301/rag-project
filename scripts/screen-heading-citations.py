"""Stage 1 of Step 22: what the heading-shaped citation line recovers, measured with no model.

The change is a parser and a strip, not a prompt or a retrieval path, so the whole question can
be answered from the answers already stored. Every `eval/runs/*/run.jsonl` is re-verified twice
with the shipped `generation.verify`: once with the heading pattern disabled, once with it
enabled, and each copy is scored with `eval/score.py`. Nothing in `eval/runs` is modified.

The baseline is deliberately **the same re-verification with the heading pattern disabled**, not
the run's stored status: the stored statuses were written by older rules (the list-shape check,
the refusal line, the case flip), so comparing with them would report contract drift as a parser
effect. Disabling only the new pattern isolates the change.

What it measures, honestly: the final stored answer only. It cannot replay the retry, so a
question whose first attempt failed and whose retry succeeded is read as its stored answer,
which is what the run shipped.

Usage:
    .venv\\\\Scripts\\\\python.exe scripts\\\\screen-heading-citations.py

Example:
    $ python scripts/screen-heading-citations.py
    2026-11-29-step21-table-window   passed 45/55 -> 47/55   status moves:
        q025 unverified->verified, q047 unverified->verified   pass flips: q025, q047
    total: 2 question(s) moved, in 1 run(s); every other question unchanged
"""

from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from corpus import CORPUS, relpaths                          # noqa: E402
from generation import router, verify                        # noqa: E402

RUNS = ROOT / "eval" / "runs"
QUESTIONS = ROOT / "eval" / "questions.jsonl"
REPORT = ROOT / "reports" / "heading-citation-stage1-2026-11-29.md"
CORPUS_PREFIX = "data/corpus"
PATHS = relpaths(CORPUS)
NEVER = re.compile(r"(?!)")


def load_jsonl(path: pathlib.Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def write_jsonl(path: pathlib.Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                    encoding="utf-8")


def questions_for(run_dir: pathlib.Path) -> pathlib.Path:
    """The run's own question file when it has one (the held-out run), else the 55."""
    own = sorted(run_dir.glob("questions*.jsonl"))
    return own[0] if own else QUESTIONS


def scorer_citations(result: dict) -> list[dict]:
    """The verifier's citations rewritten as corpus-relative paths, as a run stores them."""
    out = []
    for citation in result["citations"]:
        name = pathlib.PurePosixPath(str(citation["file"]).replace("\\", "/")).name
        rel = PATHS.get(name)
        out.append({"file": f"{CORPUS_PREFIX}/{rel}" if rel else str(citation["file"]),
                    "page": citation["page"], "quote": citation["quote"],
                    "n": citation["n"], "raw": citation.get("raw", "")})
    return out


def status_of(result: dict) -> str:
    """The status the verifier's result would carry today."""
    if result["said_not_found"]:
        return "not_found"
    return "verified" if result["ok"] else "unverified"


def reverify(row: dict, *, heading: bool) -> tuple[str, list[dict]]:
    """Re-verify one stored answer, optionally without the heading-shaped pattern."""
    style = bool(router.route(row.get("search_question") or "").get("list"))
    saved = verify._HEADING_CITATION
    if not heading:
        verify._HEADING_CITATION = NEVER
    try:
        result = verify.verify_answer(row.get("answer") or "", row.get("retrieved") or [],
                                      list_style=style)
    finally:
        verify._HEADING_CITATION = saved
    return status_of(result), scorer_citations(result)


def with_verdicts(rows: list[dict], *, heading: bool) -> list[dict]:
    """A copy of the run whose rows carry today's verdict, with one parser configuration."""
    out = []
    for row in rows:
        new = dict(row)
        if row.get("answer"):
            new["status"], new["citations"] = reverify(row, heading=heading)
        out.append(new)
    return out


def score(rows: list[dict], path: pathlib.Path, out_dir: pathlib.Path,
          questions: pathlib.Path) -> dict:
    write_jsonl(path, rows)
    out_dir.mkdir(parents=True, exist_ok=True)
    done = subprocess.run(
        [sys.executable, str(ROOT / "eval" / "score.py"), "--run", str(path),
         "--questions", str(questions), "--out", str(out_dir), "--label", out_dir.name],
        capture_output=True, text=True, encoding="utf-8",
    )
    if done.returncode != 0:
        raise RuntimeError(f"score.py exited {done.returncode}: {done.stdout}{done.stderr}")
    return json.loads((out_dir / "scores.json").read_text(encoding="utf-8"))


def screen(run_dir: pathlib.Path, tmp: pathlib.Path, questions: pathlib.Path) -> dict | None:
    rows = load_jsonl(run_dir / "run.jsonl")
    wanted = {q["id"] for q in load_jsonl(questions)}
    if {row.get("id") for row in rows} != wanted:
        return None

    before = with_verdicts(rows, heading=False)
    after = with_verdicts(rows, heading=True)
    moves = [(old["id"], old.get("status"), new.get("status"))
             for old, new in zip(before, after)
             if old.get("status") != new.get("status")]

    base = score(before, tmp / f"{run_dir.name}-before.jsonl",
                 tmp / f"{run_dir.name}-before", questions)
    patched = score(after, tmp / f"{run_dir.name}-after.jsonl",
                    tmp / f"{run_dir.name}-after", questions)
    before_passes = {row["id"]: bool(row.get("passed")) for row in base["results"]}
    flips = [(row["id"], before_passes.get(row["id"]), bool(row.get("passed")))
             for row in patched["results"]
             if before_passes.get(row["id"]) != bool(row.get("passed"))]
    return {
        "run": run_dir.name,
        "questions": len(patched["results"]),
        "before_passed": sum(1 for value in before_passes.values() if value),
        "after_passed": sum(1 for row in patched["results"] if row.get("passed")),
        "moves": moves,
        "flips": flips,
    }


def main() -> int:
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="step22-citations-"))
    results = []
    for run_dir in sorted(path for path in RUNS.iterdir()
                          if path.is_dir() and (path / "run.jsonl").exists()):
        try:
            result = screen(run_dir, tmp, questions_for(run_dir))
        except RuntimeError as exc:
            print(f"SKIP {run_dir.name}: {exc}")
            continue
        if result is None:
            print(f"SKIP {run_dir.name}: ids do not match its question file")
            continue
        results.append(result)
        moved = ", ".join(f"{qid} {old}->{new}" for qid, old, new in result["moves"]) or "(none)"
        flips = ", ".join(qid for qid, _, _ in result["flips"]) or "(none)"
        print(f"{result['run']:<40} passed {result['before_passed']:>2}/{result['questions']} -> "
              f"{result['after_passed']:>2}/{result['questions']}   status moves: {moved}   "
              f"pass flips: {flips}")

    moved_total = sum(len(result["moves"]) for result in results)
    changed_runs = sum(1 for result in results if result["moves"])
    print(f"\ntotal: {moved_total} question(s) moved, in {changed_runs} run(s); "
          f"every other question unchanged")

    lines = [
        "# Step 22 Stage 1 - the heading-shaped citation line, re-scored with no model call",
        "",
        f"Every `eval/runs/*/run.jsonl` re-verified twice with `generation.verify` over "
        f"{len(results)} restatable runs: once with the heading pattern disabled, once with it "
        "enabled. The baseline is the disabled copy, not the stored status, so older contract "
        "rules cannot be mistaken for a parser effect.",
        "",
        "| run | passed before | passed after | status moves | pass flips |",
        "|---|---|---|---|---|",
    ]
    for result in results:
        moves = ", ".join(f"{qid} {old}->{new}" for qid, old, new in result["moves"]) or "-"
        flips = ", ".join(qid for qid, _, _ in result["flips"]) or "-"
        lines.append(f"| `{result['run']}` | {result['before_passed']}/{result['questions']} | "
                     f"{result['after_passed']}/{result['questions']} | {moves} | {flips} |")
    lines += ["", f"**Total: {moved_total} question(s) moved, in {changed_runs} run(s); every "
              "other question unchanged.**", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {REPORT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
