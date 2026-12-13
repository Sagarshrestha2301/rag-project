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
which is what the run shipped. The loop, the scoring and the report are shared with step 27's
screen in `scripts/screen_common.py`.

Usage:
    .venv\\\\Scripts\\\\python.exe scripts\\\\screen-heading-citations.py

Example:
    $ python scripts/screen-heading-citations.py
    2026-11-29-step21-table-window   passed 45/55 -> 47/55   status moves:
        q025 unverified->verified, q047 unverified->verified   pass flips: q025, q047
    total: 2 question(s) moved, in 1 run(s); every other question unchanged
"""

from __future__ import annotations

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from screen_common import ROOT, run, scorer_citations, status_of        # noqa: E402

sys.path.insert(0, str(ROOT))

from generation import router, verify                        # noqa: E402

REPORT = ROOT / "reports" / "heading-citation-stage1-2026-11-29.md"
NEVER = re.compile(r"(?!)")


def reverify(row: dict, *, change: bool) -> tuple[str, list[dict]]:
    """Re-verify one stored answer, with the heading-shaped pattern (change) or without it."""
    style = bool(router.route(row.get("search_question") or "").get("list"))
    saved = verify._HEADING_CITATION
    if not change:
        verify._HEADING_CITATION = NEVER
    try:
        result = verify.verify_answer(row.get("answer") or "", row.get("retrieved") or [],
                                      list_style=style)
    finally:
        verify._HEADING_CITATION = saved
    return status_of(result), scorer_citations(result)


def main() -> int:
    return run(
        prefix="step22-citations-",
        title="Step 22 Stage 1 - the heading-shaped citation line, re-scored with no model call",
        intro="Every `eval/runs/*/run.jsonl` is re-verified with `generation.verify`",
        report=REPORT,
        reverify=reverify,
    )


if __name__ == "__main__":
    raise SystemExit(main())
