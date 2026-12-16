"""Probe: does the model put the question's range in the list body when told to? No repo code changes.

The clause is added to `prompt.LIST_RULES` in memory, for this process only. Nothing is written
back, so the shipped prompt is untouched whatever the answer is.

Why: q050, "Which crops can be grown up to 11-15 m from a bamboo row?", is answered with five
`- ` crop lines and the distance only inside the quotation. The list rule already says "if the
items need a unit or a range, at most one sentence may follow the list", and the model did not
use it. D-092/D-093/D-094 are the record of prompt rules being ignored; this asks whether one
more clause would be obeyed before anyone writes a step for it.

Usage:
    .venv\\Scripts\\python.exe scripts\\probe-list-range.py --question q050
    .venv\\Scripts\\python.exe scripts\\probe-list-range.py --question q036 --clause ""

Example:
    status verified, attempts 2
    body ...
    the range 11-15 is in the body: yes
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from generation import answer, prompt  # noqa: E402

CLAUSE = ("\n\n- When the question names a number, a date, a range or a unit, that value must "
          "appear in the list body or in the one sentence after it. A value that appears only "
          "inside the quotation at the end does not count as answering the question.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--question", required=True, help="a question id from eval/questions.jsonl")
    parser.add_argument("--clause", default=CLAUSE, help="the rule to add in memory; empty keeps the prompt")
    parser.add_argument("--out", type=pathlib.Path, help="write the JSON record here")
    args = parser.parse_args()

    questions = {q["id"]: q for q in map(json.loads, open("eval/questions.jsonl", encoding="utf-8"))}
    question = questions[args.question]
    if args.clause:
        prompt.LIST_RULES = prompt.LIST_RULES + args.clause

    record = answer.answer(question["question"], history=question.get("history") or [],
                           use_cache=False)
    text = record.get("answer") or ""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    body = []
    for line in lines:
        if re.match(r"^\[\d+\]", line):
            break
        body.append(line)
    asked = set(re.findall(r"\d+(?:[.,]\d+)*", question["question"]))
    in_body = set(re.findall(r"\d+(?:[.,]\d+)*", "\n".join(body)))

    print(f"status {record['status']}, attempts {record.get('attempts')}")
    print("body:")
    for line in body:
        print("  " + line)
    print(f"the question's numbers {sorted(asked)} in the body: "
          f"{'yes' if asked & in_body else 'no'}")
    if args.out:
        args.out.write_text(json.dumps({"question": args.question, "clause": args.clause,
                                        "record": record}, indent=1, ensure_ascii=False),
                            encoding="utf-8")
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
