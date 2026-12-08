"""Six-step agent pipeline orchestrator for Samvidhan Saathi."""

import re
from typing import Any, Callable

from app.db.chroma_client import DEFAULT_CHROMA_PATH
from app.db.sqlite_client import DEFAULT_DB_PATH
from app.pipeline.clarify import get_clarification_question, mark_clarified, needs_clarification
from app.pipeline.explain import generate_explanations
from app.pipeline.guard import check_guard
from app.pipeline.retrieve import retrieve
from app.pipeline.understand import classify_query
from app.pipeline.verify import verify_candidates

PART_III_NOTE = (
    "Note: Most Fundamental Rights under Part III apply against the State "
    "(as defined in Article 12), not against private individuals or organisations."
)
DISCLAIMER = (
    "This is for general constitutional awareness only and is not legal advice. "
    "For legal matters, consult a qualified advocate."
)


def _is_part_iii_article(article_id: str) -> bool:
    match = re.match(r"^(\d+)", article_id.strip())
    if not match:
        return False
    num = int(match.group(1))
    return 12 <= num <= 35


def _emit(
    emit_fn: Callable[[dict[str, Any]], None] | None,
    step: str,
    status: str,
    detail: str = "",
) -> None:
    if emit_fn is not None:
        emit_fn({"step": step, "status": status, "detail": detail})


def run_pipeline(
    query: str,
    session_id: str = "default",
    embed_fn: Callable[[str], list[float]] | None = None,
    emit_fn: Callable[[dict[str, Any]], None] | None = None,
    db_path: str = DEFAULT_DB_PATH,
    chroma_path: str = DEFAULT_CHROMA_PATH,
) -> dict[str, Any]:
    """Execute the 6-step agent pipeline and return structured response dict."""
    # 1. Guard
    _emit(emit_fn, "guard", "running")
    is_safe, refusal_reason = check_guard(query)
    if not is_safe:
        _emit(emit_fn, "guard", "error", refusal_reason or "Refused")
        return {
            "status": "refused",
            "message": refusal_reason,
            "cards": [],
            "part_iii_note": None,
            "disclaimer": DISCLAIMER,
        }
    _emit(emit_fn, "guard", "done")

    # 2. Understand
    _emit(emit_fn, "understand", "running")
    query_type = classify_query(query)
    _emit(emit_fn, "understand", "done", query_type)

    # 3. Clarify
    _emit(emit_fn, "clarify", "running")
    if needs_clarification(query_type, session_id):
        mark_clarified(session_id)
        question = get_clarification_question()
        _emit(emit_fn, "clarify", "done", "clarification_requested")
        return {
            "status": "clarify",
            "question": question,
            "cards": [],
            "part_iii_note": None,
            "disclaimer": DISCLAIMER,
        }
    _emit(emit_fn, "clarify", "done")

    # 4. Retrieve
    _emit(emit_fn, "retrieve", "running")
    candidates = retrieve(
        query=query,
        embed_fn=embed_fn,
        db_path=db_path,
        chroma_path=chroma_path,
    )
    _emit(emit_fn, "retrieve", "done", f"{len(candidates)} candidates")

    # 5. Verify
    _emit(emit_fn, "verify", "running")
    verified = verify_candidates(candidates, db_path=db_path)
    if not verified:
        _emit(emit_fn, "verify", "done", "abstained")
        return {
            "status": "abstain",
            "message": "Not enough evidence in the Constitution to answer this question.",
            "cards": [],
            "part_iii_note": None,
            "disclaimer": DISCLAIMER,
        }
    _emit(emit_fn, "verify", "done", f"{len(verified)} verified")

    # 6. Explain
    _emit(emit_fn, "explain", "running")
    explanations = generate_explanations(query, verified)
    _emit(emit_fn, "explain", "done")

    cards = []
    for art in verified:
        art_id = art["article_id"]
        quote = (
            f"Article {art_id} is omitted or does not exist in the Constitution"
            if art.get("is_omitted")
            else art["body"]
        )
        cards.append(
            {
                "article_id": art_id,
                "quote": quote,
                "explanation": explanations.get(art_id, ""),
                "source": {
                    "article_num": art["article_num"],
                    "part_num": art["part_num"],
                    "part_name": art["part_name"],
                    "title": art.get("title"),
                },
            }
        )

    part_iii_note = PART_III_NOTE if any(_is_part_iii_article(c["article_id"]) for c in cards) else None

    return {
        "status": "ok",
        "cards": cards,
        "part_iii_note": part_iii_note,
        "disclaimer": DISCLAIMER,
    }
