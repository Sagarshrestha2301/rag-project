"""Stage 1 of Step 27: what the document-label-year rule moves, measured with no model.

The change is one exception in `generation.verify.prose_number_problems`: a number that is part
of the cited file's own name is the document's label, so it is not a stated fact. No prompt, no
retrieval path and no answer text are involved, so the whole question can be answered from the
answers already stored.

Every `eval/runs/*/run.jsonl` is re-verified and scored twice: once with `SKIP_LABEL_NUMBERS`
off (the baseline) and once with it on (the change). Nothing in `eval/runs` is modified.

What it measures, honestly: the final stored answer only. It cannot replay the D-010 retry, so
a question whose first attempt failed and whose retry succeeded is read as the answer that
shipped.

Usage:
    .venv\\\\Scripts\\\\python.exe scripts\\\\screen-label-year.py

Example:
    $ python scripts/screen-label-year.py
    2026-11-29-step22-heading-citation   passed 48/55 -> 49/55   status moves:
        q042 unverified->verified   pass flips: q042
    total: 1 question(s) moved, in 1 run(s); every other question unchanged
"""

from __future__ import annotations

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from screen_common import ROOT, run, scorer_citations, status_of        # noqa: E402

sys.path.insert(0, str(ROOT))

from generation import router, verify                        # noqa: E402

REPORT = ROOT / "reports" / "label-year-stage1-2026-12-13.md"


def reverify(row: dict, *, change: bool) -> tuple[str, list[dict]]:
    """Re-verify one stored answer, with the label-year exception (change) or without it."""
    style = bool(router.route(row.get("search_question") or "").get("list"))
    saved = verify.SKIP_LABEL_NUMBERS
    if not change:
        verify.SKIP_LABEL_NUMBERS = False
    try:
        result = verify.verify_answer(row.get("answer") or "", row.get("retrieved") or [],
                                      list_style=style)
    finally:
        verify.SKIP_LABEL_NUMBERS = saved
    return status_of(result), scorer_citations(result)


def main() -> int:
    return run(
        prefix="step27-labels-",
        title="Step 27 Stage 1 - the document-label year, re-scored with no model call",
        intro="Every `eval/runs/*/run.jsonl` is re-verified with `generation.verify` and scored "
              "with `eval/score.py`, no model call.",
        report=REPORT,
        reverify=reverify,
    )


if __name__ == "__main__":
    raise SystemExit(main())
