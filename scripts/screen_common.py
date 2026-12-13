"""Shared Stage-1 machinery: re-verify stored answers with one rule on and one rule off.

Used by `scripts/screen-heading-citations.py` (step 22) and `scripts/screen-label-year.py`
(step 27). Both answer the same question - "which stored questions does one verifier rule
move, with no model call?" - so the loop, the scoring and the report live here once.

`reverify(row, change)` is the only part a caller writes: it returns `(status, citations)`
for one stored answer, with the new rule on when `change` is True and off when it is False.
The "off" copy is the baseline, so an older contract rule cannot be mistaken for the change.

Nothing in `eval/runs` is modified: copies are written to a temporary folder and scored there.

Example:
    >>> from screen_common import run
    >>> run(  # doctest: +SKIP
    ...     prefix="step27-labels-",
    ...     title="Step 27 Stage 1 - the document-label year, re-scored with no model call",
    ...     intro="Every `eval/runs/*/run.jsonl` re-verified twice ...",
    ...     report=ROOT / "reports" / "label-year-stage1-2026-12-13.md",
    ...     reverify=reverify,
    ... )
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from corpus import CORPUS, relpaths                          # noqa: E402

RUNS = ROOT / "eval" / "runs"
QUESTIONS = ROOT / "eval" / "questions.jsonl"
CORPUS_PREFIX = "data/corpus"
PATHS = relpaths(CORPUS)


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


def with_verdicts(rows: list[dict], reverify) -> list[dict]:
    """A copy of the run whose rows carry today's verdict, with one rule configuration."""
    out = []
    for row in rows:
        new = dict(row)
        if row.get("answer"):
            new["status"], new["citations"] = reverify(row)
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


def screen(run_dir: pathlib.Path, tmp: pathlib.Path, questions: pathlib.Path,
           reverify) -> dict | None:
    """Score one run twice - the rule off, then on - and report every question that moved."""
    rows = load_jsonl(run_dir / "run.jsonl")
    wanted = {q["id"] for q in load_jsonl(questions)}
    if {row.get("id") for row in rows} != wanted:
        return None

    before = with_verdicts(rows, lambda row: reverify(row, change=False))
    after = with_verdicts(rows, lambda row: reverify(row, change=True))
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


def run(*, prefix: str, title: str, intro: str, report: pathlib.Path, reverify) -> int:
    """Screen every stored run, print one line each, and write the markdown report."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=prefix))
    results = []
    for run_dir in sorted(path for path in RUNS.iterdir()
                          if path.is_dir() and (path / "run.jsonl").exists()):
        try:
            result = screen(run_dir, tmp, questions_for(run_dir), reverify)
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
        f"# {title}",
        "",
        intro,
        "",
        f"Each of the {len(results)} restatable runs is re-verified twice and scored: the new rule "
        "off, then on. The baseline is the off copy, not the stored status, so older contract "
        "rules cannot be mistaken for the change.",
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
    report.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {report.relative_to(ROOT)}")
    return 0
