"""Stage 1 of Step 23: what the table-chunk pass adds, displaces and renders, with no model.

The step re-measures `retrieval.tables.merge` (`CHAT_TABLE_RETRIEVAL`) on the current
pipeline, so the cheap half is answerable without a generation run: for every question the
router sends to the `table` route, which pages does page BM25 return, which pages does the
pass add, which does it displace, and is a gold page - and the question's `gold_quote` -
still in front of the model afterwards?

Stage 1b measures the seam that this pass predates: `merge()` renders each added page with
`corpus.context_for(text, terms)`, while the table route's own passages are rendered with
`numbers=True` since step 21/22. Both renderings are reported for each added page so the
step can say whether the pass is judged by its idea or by its call site.

Both paths are resolved against the directory the script is run from, so a relative
`--questions` or `--out` works from anywhere; a report written outside `reports/` is
allowed but warned about, because `reports/` is the only place the reviews look.

Usage:
    python scripts/screen-table-pass.py
    python scripts/screen-table-pass.py --out reports/table-chunk-stage1-2026-12-09.md
    python scripts/screen-table-pass.py --questions eval/questions.jsonl --out /tmp/screen.md

Example:
    $ python scripts/screen-table-pass.py
    table route: 13 questions
    pages added: 12   displaced: 10   gold page kept: 13/13
    quote covered 9 -> 10 of 13
    added pages rendered without the numeric window: 3 of 12 lose their gold quote
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

import corpus                                              # noqa: E402
import score                                               # noqa: E402
from generation import router                              # noqa: E402
from retrieval import tables                               # noqa: E402

QUESTIONS = ROOT / "eval" / "questions.jsonl"
REPORT = ROOT / "reports" / "table-chunk-stage1-2026-12-09.md"


def gold_pages(question: dict) -> set[tuple[str, int]]:
    return {(pathlib.PurePosixPath(source["file"]).name, int(source["page"]))
            for source in question.get("gold_sources") or []}


def page_key(hit: dict) -> tuple[str, int]:
    return (hit["doc"], int(hit["page"]))


def describe(hits: list[dict]) -> str:
    return ", ".join(f"{hit['label']} p{hit['page']}" for hit in hits) or "-"


def body(hits: list[dict]) -> str:
    return score.norm_space(" ".join(hit.get("context") or "" for hit in hits))


def merged(index: dict, question: str, hits: list[dict], k: int, flag: bool) -> list[dict]:
    """Call the pass exactly as `generation.answer` does, with the flag set for the call."""
    previous = os.environ.get(tables.FLAG)
    os.environ[tables.FLAG] = "1" if flag else ""
    try:
        return tables.merge(index, question, hits, k=k)
    finally:
        if previous is None:
            os.environ.pop(tables.FLAG, None)
        else:
            os.environ[tables.FLAG] = previous


def main() -> int:
    parser = argparse.ArgumentParser(prog="screen-table-pass", description=__doc__)
    parser.add_argument("--questions", default=str(QUESTIONS))
    parser.add_argument("--out", default=str(REPORT))
    args = parser.parse_args()

    questions_path = pathlib.Path(args.questions).resolve()
    if not questions_path.is_file():
        parser.error(f"--questions is not a file: {questions_path}")

    questions = score.load_jsonl(questions_path)
    index = corpus.build()
    numbers_on = corpus.numbers_enabled()

    rows = []
    for question in questions:
        routed = router.route(question["question"], question.get("history") or None)
        if routed["route"] != "table":
            continue
        k = routed["k"]
        # `generation.answer`'s call, with the shipped defaults (numeric window on).
        hits = corpus.search(index, question["question"], k=k,
                             cover=bool(routed.get("list")), numbers=numbers_on)
        after = merged(index, question["question"], hits, k, flag=True)
        gold = gold_pages(question)
        quote = score.norm_space(question.get("gold_quote") or "")

        before_keys = [page_key(hit) for hit in hits]
        after_keys = [page_key(hit) for hit in after]
        added = [hit for hit in after if page_key(hit) not in before_keys]
        displaced = [hit for hit in hits if page_key(hit) not in after_keys]

        seam = []
        by_key = {(page["doc"], int(page["page"])): page for page in index["pages"]}
        for hit in added:
            page = by_key.get(page_key(hit))
            if page is None:
                continue
            terms = corpus.tokens(question["question"])
            plain = corpus.context_for(page["text"], terms)
            windowed = corpus.context_for(page["text"], terms, numbers=True)
            seam.append({
                "page": f"{hit['label']} p{hit['page']}",
                "plain": len(plain),
                "windowed": len(windowed),
                "quote_in_plain": bool(quote) and quote in score.norm_space(plain),
                "quote_in_windowed": bool(quote) and quote in score.norm_space(windowed),
            })

        rows.append({
            "id": question["id"],
            "gold": sorted(f"{name} p{page}" for name, page in gold),
            "pages": describe(hits),
            "added": describe(added),
            "displaced": describe(displaced),
            "gold_before": bool(gold & set(before_keys)),
            "gold_after": bool(gold & set(after_keys)),
            "quote_before": bool(quote) and quote in body(hits),
            "quote_after": bool(quote) and quote in body(after),
            "chars_before": sum(len(hit.get("context") or "") for hit in hits),
            "chars_after": sum(len(hit.get("context") or "") for hit in after),
            "seam": seam,
        })

    added_n = sum(len(row["added"].split(", ")) if row["added"] != "-" else 0 for row in rows)
    displaced_n = sum(len(row["displaced"].split(", ")) if row["displaced"] != "-" else 0
                      for row in rows)
    gold_kept = sum(1 for row in rows if row["gold_before"] and row["gold_after"])
    quote_gained = [row["id"] for row in rows if row["quote_after"] and not row["quote_before"]]
    quote_lost = [row["id"] for row in rows if row["quote_before"] and not row["quote_after"]]
    seam_rows = [seam for row in rows for seam in row["seam"]]
    seam_differs = [seam for seam in seam_rows
                    if seam["quote_in_windowed"] and not seam["quote_in_plain"]]

    lines = [
        "# Stage 1 screen: Step 23 table-chunk pass",
        "",
        "Written by `scripts/screen-table-pass.py`; no model was called. The pages are the "
        "current index's, retrieved through the shipped `corpus.search` with the table "
        "route's settings (numeric window on), then merged by the shipped "
        "`retrieval.tables.merge`.",
        "",
        f"- Questions the router sends to `table`: **{len(rows)}** of {len(questions)}",
        f"- Pages the pass adds: **{added_n}**; pages it displaces: **{displaced_n}**",
        f"- Gold page present before / after: **{sum(1 for row in rows if row['gold_before'])}**"
        f" / **{sum(1 for row in rows if row['gold_after'])}**; kept when present: "
        f"**{gold_kept}/{sum(1 for row in rows if row['gold_before'])}**",
        f"- `gold_quote` in the served passages before / after: "
        f"**{sum(1 for row in rows if row['quote_before'])}** / "
        f"**{sum(1 for row in rows if row['quote_after'])}**",
        f"- Gains: **{', '.join(quote_gained) or 'none'}**; losses: "
        f"**{', '.join(quote_lost) or 'none'}**",
        f"- Passage characters before / after: mean "
        f"**{sum(row['chars_before'] for row in rows) / max(len(rows), 1):.0f}** / "
        f"**{sum(row['chars_after'] for row in rows) / max(len(rows), 1):.0f}**, "
        f"max **{max((row['chars_before'] for row in rows), default=0)}** / "
        f"**{max((row['chars_after'] for row in rows), default=0)}**",
        "",
        "## Stage 1b: the added pages and the numeric window seam",
        "",
        f"- Added pages measured: **{len(seam_rows)}**",
        f"- Of those, the gold quote is inside the numeric-window rendering but not the plain "
        f"one (`merge()`'s call today): **{len(seam_differs)}**",
        f"- Inside both: **{sum(1 for s in seam_rows if s['quote_in_plain'] and s['quote_in_windowed'])}**"
        f"; inside neither: "
        f"**{sum(1 for s in seam_rows if not s['quote_in_plain'] and not s['quote_in_windowed'])}**",
        "",
        "## Per question",
        "",
        "| id | gold page(s) | BM25 pages | added | displaced | gold before | gold after "
        "| quote before | quote after | chars before | chars after |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            f"| {row['id']} | {'; '.join(row['gold']) or '-'} | {row['pages']} | "
            f"{row['added']} | {row['displaced']} | {'yes' if row['gold_before'] else 'no'} | "
            f"{'yes' if row['gold_after'] else 'no'} | {'yes' if row['quote_before'] else 'no'} | "
            f"{'yes' if row['quote_after'] else 'no'} | {row['chars_before']} | "
            f"{row['chars_after']} |")

    if seam_rows:
        lines += ["", "## Added pages, both renderings", "",
                  "| page | plain chars | windowed chars | quote in plain | quote in windowed |",
                  "|---|---|---|---|---|"]
        for seam in seam_rows:
            lines.append(f"| {seam['page']} | {seam['plain']} | {seam['windowed']} | "
                         f"{'yes' if seam['quote_in_plain'] else 'no'} | "
                         f"{'yes' if seam['quote_in_windowed'] else 'no'} |")

    text = "\n".join(lines) + "\n"
    # Resolve against the invocation directory, not just `ROOT`: `--out` is usually
    # relative (e.g. `reports/x.md`) and `relative_to(ROOT)` needs an absolute path.
    out = pathlib.Path(args.out).resolve()
    reports = ROOT / "reports"
    if not out.is_relative_to(reports):
        label = reports.relative_to(ROOT).as_posix()
        print(f"warning: --out {out.as_posix()} is outside {label}/", file=sys.stderr)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"table route: {len(rows)} questions")
    print(f"pages added: {added_n}   displaced: {displaced_n}   "
          f"gold page kept: {gold_kept}/{sum(1 for row in rows if row['gold_before'])}")
    print(f"quote covered {sum(1 for row in rows if row['quote_before'])} -> "
          f"{sum(1 for row in rows if row['quote_after'])} of {len(rows)}")
    print(f"added pages whose gold quote needs the numeric window: {len(seam_differs)} "
          f"of {len(seam_rows)}")
    shown = out.relative_to(ROOT) if out.is_relative_to(ROOT) else out
    print(f"wrote {shown.as_posix()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
