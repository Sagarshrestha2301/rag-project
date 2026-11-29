"""Stage 1 of Step 21: what the table route's numeric window buys, measured with no model.

The step moves where a table page's passage is placed and makes it shorter, so the whole
question is answerable without a generation run: for each of the 55 stored questions, does
the passage the model reads contain the question's `gold_quote`, and how many characters
does it take? The retrieved pages are the step-20 run's own, re-rendered through the
shipped `corpus.context_for`, so this measures the code that ships and not a prototype.

Both conventions are reported because the pipeline passes `cover` for a list question:
"cover ignored" is how the step's draft table was measured, "cover honoured" is what the
run actually served.

Usage:
    .venv\\\\Scripts\\\\python.exe scripts\\\\screen-table-window.py

Example:
    $ python scripts/screen-table-window.py
    cover ignored  : coverage 37/48 -> 42/48, mean chars 8055 -> 7778, max 10715 -> 9483
    gained: q026, q027, q028, q030, q050   lost: (none)
    PASS
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

import corpus                                              # noqa: E402
import score                                               # noqa: E402
from generation import router                              # noqa: E402

QUESTIONS = ROOT / "eval" / "questions.jsonl"
RUN = ROOT / "eval" / "runs" / "2026-11-27-step20-first-letter" / "run.jsonl"
REPORT = ROOT / "reports" / "table-window-stage1-2026-11-29.md"


def load_jsonl(path: pathlib.Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def is_list_question(row: dict) -> bool:
    """Whether the pipeline places this question's window with `cover`.

    The run does not store the router's `list` flag, so it is recomputed from the
    question that was searched. The two list questions (q036, q050) have no history, so
    the recomputation is exact for them and cannot affect any other question.
    """
    return bool(router.route(row["search_question"]).get("list"))


def measure(index: dict, rows: list[dict], questions: dict[str, dict], *, numbers: bool,
            honour_cover: bool) -> dict:
    """Coverage and passage size over the run's questions, with one rendering policy."""
    seen: set[str] = set()
    covered: set[str] = set()
    chars: dict[str, int] = {}
    pages_moved: list[str] = []
    for row in rows:
        question = questions.get(row["id"], {})
        wanted = row["retrieved"]
        if not wanted:
            continue
        # The policy is the table route's only: every other route renders exactly as before.
        use_numbers = numbers and row.get("route") == "table"
        hits = corpus.search(index, row["search_question"], k=len(wanted),
                             cover=honour_cover and is_list_question(row),
                             numbers=use_numbers)
        found = [(hit["doc"], hit["page"]) for hit in hits]
        expected = [(pathlib.PurePosixPath(hit["file"]).name, hit["page"])
                    for hit in wanted]
        if found != expected:
            pages_moved.append(row["id"])
        body = score.norm_space(" ".join(hit["context"] for hit in hits))
        chars[row["id"]] = sum(len(hit["context"]) for hit in hits)
        quote = question.get("gold_quote")
        if question.get("answerable") and quote:
            seen.add(row["id"])
            if score.norm_space(quote) in body:
                covered.add(row["id"])
    return {"covered": covered, "seen": seen, "chars": chars, "pages_moved": pages_moved}


def table_route_rows(rows: list[dict]) -> list[str]:
    return [row["id"] for row in rows if row.get("route") == "table"]


def report(index: dict, rows: list[dict], questions: dict[str, dict]) -> int:
    stated = {  # the step's numbers, which this screen has to reproduce or report
        "ignored": (37, 42, 8055, 7778, 10715, 9483),
        "honoured": (38, 43, 8060, 7784, 10715, 9483),
    }
    table = set(table_route_rows(rows))
    lines = [
        "# Stage 1 screen: Step 21 table passage window",
        "",
        "Written by `scripts/screen-table-window.py`; no model was called. The retrieved",
        f"pages are `{RUN.relative_to(ROOT).as_posix()}`'s own, re-rendered through the",
        "shipped `corpus.context_for` / `corpus.search`.",
        "",
    ]
    ok = True
    for name, honour in (("cover ignored", False), ("cover honoured", True)):
        before = measure(index, rows, questions, numbers=False, honour_cover=honour)
        after = measure(index, rows, questions, numbers=True, honour_cover=honour)
        assert before["seen"] == after["seen"]
        gained = sorted(after["covered"] - before["covered"])
        lost = sorted(before["covered"] - after["covered"])
        # Mean over the answerable questions, which is the set coverage is about; the max
        # is over every question, because a long passage costs the prompt wherever it is.
        mean_before = sum(before["chars"][q] for q in before["seen"]) / len(before["seen"])
        mean_after = sum(after["chars"][q] for q in after["seen"]) / len(after["seen"])
        max_before = max(before["chars"].values())
        max_after = max(after["chars"].values())
        deltas = {qid: after["chars"][qid] - before["chars"][qid] for qid in table}
        grew = sorted(qid for qid, delta in deltas.items() if delta > 0)
        shrunk = [qid for qid, delta in deltas.items() if delta < 0]

        expected = stated["ignored" if not honour else "honoured"]
        matches = (len(before["covered"]), len(after["covered"]),
                   round(mean_before), round(mean_after), max_before, max_after) == expected
        if lost or not matches:
            ok = False

        lines += [
            f"## {name.capitalize()}" + (" (what the run served)" if honour else ""),
            "",
            "| policy | gold_quote coverage | mean passage chars (answerable) "
            "| max question chars |",
            "|---|---|---|---|",
            f"| current | {len(before['covered'])}/{len(before['seen'])} | "
            f"{mean_before:.0f} | {max_before} |",
            f"| this step | **{len(after['covered'])}/{len(after['seen'])}** | "
            f"**{mean_after:.0f}** | **{max_after}** |",
            "",
            f"- gained: {', '.join(gained) or '(none)'}",
            f"- lost: {', '.join(lost) or '(none)'}",
            f"- table-route questions: {len(table)}; passages shrink on {len(shrunk)}, "
            f"grow on {len(grew) or 'none'}"
            + (f" ({', '.join(f'{q} +{deltas[q]}' for q in grew)})" if grew else ""),
            f"- total passage chars: {sum(before['chars'].values()):,} -> "
            f"{sum(after['chars'].values()):,}",
            "",
        ]
        if before["pages_moved"] or after["pages_moved"]:
            lines += [f"- **retrieved pages differ from the stored run**: "
                      f"{', '.join(sorted(set(before['pages_moved'] + after['pages_moved'])))}",
                      ""]
            ok = False
        print(f"{name:<15}: coverage {len(before['covered'])}/{len(before['seen'])} -> "
              f"{len(after['covered'])}/{len(after['seen'])}, mean {mean_before:.0f} -> "
              f"{mean_after:.0f}, max {max_before} -> {max_after}")
        print(f"  gained: {', '.join(gained) or '(none)'}   lost: {', '.join(lost) or '(none)'}")

    lines += [
        "## Result",
        "",
        ("**PASS** - both conventions rise by five questions, nothing loses coverage, no "
         "passage list moved, and the table route's total shrinks.")
        if ok else
        ("**FAIL** - a number here disagrees with the step, a question lost coverage, or "
         "the retrieved pages moved. Do not run the model on these numbers."),
        "",
        "The full generation run is what decides whether the model uses the rows; this",
        "screen only says the rows are in front of it.",
    ]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("PASS" if ok else "FAIL")
    print(f"report: {REPORT.relative_to(ROOT)}")
    return 0 if ok else 1


def main() -> int:
    rows = load_jsonl(RUN)
    questions = {record["id"]: record for record in load_jsonl(QUESTIONS)}
    index = corpus.build()
    return report(index, rows, questions)


if __name__ == "__main__":
    raise SystemExit(main())
