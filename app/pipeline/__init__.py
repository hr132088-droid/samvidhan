"""Six-step agent pipeline orchestrator for Samvidhan Saathi.

SQLite-only retrieval: the Understand step expands the query (local synonym
rules + optional Groq extraction), and Retrieve runs exact-ID + FTS5 BM25.
No vector store, no embedding model — 512MB-deployment friendly.
"""

import re
from typing import Any, Callable

from app.db.sqlite_client import DEFAULT_DB_PATH
from app.pipeline.clarify import get_clarification_question, mark_clarified, needs_clarification
from app.pipeline.expand import expand_query
from app.pipeline.explain import generate_explanations
from app.pipeline.guard import check_guard
from app.pipeline.retrieve import retrieve
from app.pipeline.understand import classify_query
from app.pipeline.verify import verify_candidates
from app.session_store import add_turn, build_context_query, get_history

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
    emit_fn: Callable[[dict[str, Any]], None] | None = None,
    db_path: str = DEFAULT_DB_PATH,
    use_groq_expansion: bool | None = None,
) -> dict[str, Any]:
    """Execute the 6-step agent pipeline and return a structured response dict."""

    # --- 1. Guard ---
    _emit(emit_fn, "guard", "running", "Checking if the question is safe and in scope…")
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
    _emit(emit_fn, "guard", "done", "Safe and in scope")

    # --- 2. Understand (classify + expand) ---
    _emit(emit_fn, "understand", "running", "Classifying the question and extracting constitutional terms…")
    history = get_history(session_id)
    history_queries = [t["query"] for t in history]
    query_type = classify_query(query, history=history_queries)

    # Expand: local synonym rules + Groq article/keyword extraction (best effort)
    expanded = expand_query(query, use_groq=use_groq_expansion)
    _emit(emit_fn, "understand", "done", query_type)

    # --- 3. Clarify ---
    _emit(emit_fn, "clarify", "running", "Checking if more context is needed…")
    if needs_clarification(query_type, session_id):
        mark_clarified(session_id)
        question = get_clarification_question()
        _emit(emit_fn, "clarify", "done", "Clarification requested")
        return {
            "status": "clarify",
            "question": question,
            "cards": [],
            "part_iii_note": None,
            "disclaimer": DISCLAIMER,
        }
    _emit(emit_fn, "clarify", "done", "No clarification needed")

    # Session-context enrichment (prior turn Articles)
    context_query = build_context_query(session_id, query)
    if context_query != query and "article_ids" in expanded:
        # re-expand with context so prior Articles are also considered
        ctx_expanded = expand_query(context_query, use_groq=False)
        for aid in ctx_expanded["article_ids"]:
            if aid not in expanded["article_ids"]:
                expanded["article_ids"].append(aid)

    # --- 4. Retrieve (SQLite-only: exact + FTS5 on expanded query) ---
    _emit(emit_fn, "retrieve", "running", "Searching the Constitution (Article IDs + full-text index)…")
    candidates = retrieve(
        query=context_query,
        expanded=expanded,
        db_path=db_path,
    )
    _emit(emit_fn, "retrieve", "done", f"{len(candidates)} candidate(s) found")

    # --- 5. Verify ---
    _emit(emit_fn, "verify", "running", "Fetching verbatim text from the database…")
    verified = verify_candidates(candidates, db_path=db_path)
    if not verified:
        _emit(emit_fn, "verify", "done", "No verified articles — abstaining")
        return {
            "status": "abstain",
            "message": "Not enough evidence in the Constitution to answer this question.",
            "cards": [],
            "part_iii_note": None,
            "disclaimer": DISCLAIMER,
        }
    _emit(emit_fn, "verify", "done", f"{len(verified)} article(s) verified")

    # --- 6. Explain ---
    _emit(emit_fn, "explain", "running", "Generating plain-language explanation…")
    explanations = generate_explanations(query, verified)
    _emit(emit_fn, "explain", "done", "Explanation ready")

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

    part_iii_note = (
        PART_III_NOTE if any(_is_part_iii_article(c["article_id"]) for c in cards) else None
    )

    add_turn(
        session_id=session_id,
        query=query,
        article_ids=[c["article_id"] for c in cards],
        query_type=query_type,
    )

    return {
        "status": "ok",
        "cards": cards,
        "part_iii_note": part_iii_note,
        "disclaimer": DISCLAIMER,
    }
