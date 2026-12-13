"""Step 29, stage 1: does the new refusal form move any stored answer? No model is called.

The old rule is reproduced here line for line (`old_accepted`), so the comparison is against
what shipped in step 27, not against a memory of it. A row "moves" when the two rules disagree
about whether the answer is a refusal, which is the only thing this step changes: the answer
text is never rewritten.

Usage:
    .venv\\Scripts\\python.exe scripts\\screen-list-refusal.py
    .venv\\Scripts\\python.exe scripts\\screen-list-refusal.py --out reports\\list-refusal-stage1-2026-12-13.md

Example:
    rows 1505 over 27 runs; rows with the exact refusal line 261; rows that move: 0
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from generation import prompt, verify  # noqa: E402

TARGET = prompt.NOT_FOUND_TEXT.rstrip(".").lower()


def old_accepted(answer: str) -> bool:
    """`refused_with_line` as it shipped in step 27."""
    text = (answer or "").strip()
    lines = [line.strip() for line in text.splitlines() if line.strip()] if text else []
    if not text or not any(line.rstrip(".").lower() == TARGET for line in lines):
        return False
    return len(verify._INLINE.findall(text)) == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=pathlib.Path, help="write the report here")
    args = parser.parse_args()

    runs = sorted(pathlib.Path("eval/runs").glob("*/run.jsonl"))
    rows = moves = with_line = 0
    detail: list[str] = []
    per_run: list[tuple[str, int, int]] = []

    for path in runs:
        run_moves = 0
        for line in path.open(encoding="utf-8"):
            row = json.loads(line)
            answer = row.get("answer") or ""
            rows += 1
            has_line = any(item.rstrip(".").lower() == TARGET
                           for item in answer.splitlines() if item.strip())
            if has_line:
                with_line += 1
            before = old_accepted(answer)
            after = verify.refused_with_line(answer)["accepted"]
            if before == after:
                continue
            moves += 1
            run_moves += 1
            detail.append(f"| {path.parent.name} | {row.get('id')} | {row.get('status')} | "
                          f"{'refusal' if before else 'answer'} -> "
                          f"{'refusal' if after else 'answer'} | "
                          f"{verify.refused_with_line(answer)['form']} |")
        per_run.append((path.parent.name, run_moves, sum(
            1 for line in path.open(encoding="utf-8") if json.loads(line).get("answer"))))

    print(f"rows {rows} over {len(runs)} runs; rows with the exact refusal line {with_line}; "
          f"rows that move: {moves}")
    for name, moved, total in per_run:
        print(f"  {name}: {moved} moved of {total}")

    if args.out:
        lines = ["# Step 29 stage 1: the new refusal form against every stored answer", "",
                 f"Runs: **{len(runs)}**, rows: **{rows}**, rows carrying the exact refusal line: "
                 f"**{with_line}**, rows that move: **{moves}**. No model was called.", "",
                 "The old rule is reproduced in the script, so this compares the shipped step-27",
                 "behaviour with the new one.", ""]
        if detail:
            lines += ["| run | question | status | verdict | new form |", "|---|---|---|---|---|"]
            lines += detail
        else:
            lines += ["No stored answer has a `- ` item before the refusal line, so the new form",
                      "cannot fire on any of them. The change is invisible to the eval set; the",
                      "L5 re-ask is the positive evidence."]
        args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
