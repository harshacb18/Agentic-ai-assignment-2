"""Prompt loading.

Prompts live in ``prompts/*.md`` so they are reviewable and versioned.  A small
built-in fallback keeps the application working if a file is missing.
"""

from __future__ import annotations

from functools import lru_cache

from config.settings import PROMPT_DIR

FALLBACKS: dict[str, str] = {
    "retrieval_agent": (
        "You are the Retrieval Agent of PaperLens AI. Plan focused retrieval queries for each "
        "requested research dimension. Never invent evidence. Return JSON with 'queries' and 'dimensions'."
    ),
    "analysis_agent": (
        "You are the Analysis Agent. Compare only what retrieved evidence states. Every factual claim "
        "must cite evidence IDs. Never rank papers without a shared evaluation basis."
    ),
    "verification_agent": (
        "You are the Verification Agent. Check that each claim is supported by the cited passages. "
        "Reject unsupported, contradictory or non-comparable claims with a concrete correction."
    ),
    "report_agent": (
        "You are the Report Agent. Write only from verified claims, keep citations, separate published "
        "findings from interpretation and never introduce new factual claims."
    ),
}


@lru_cache(maxsize=16)
def load_prompt(name: str) -> str:
    path = PROMPT_DIR / f"{name}.md"
    try:
        text = path.read_text(encoding="utf-8").strip()
    except OSError:
        return FALLBACKS.get(name, "")
    if not text:
        return FALLBACKS.get(name, "")
    # Strip the documentation header block (lines starting with "<!--" ... "-->")
    if text.startswith("<!--"):
        end = text.find("-->")
        if end != -1:
            text = text[end + 3 :].strip()
    return text or FALLBACKS.get(name, "")
