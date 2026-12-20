"""Agentic RAG orchestrator with tool calls and self-correcting retry loop.

Reuses existing pipeline modules: guard, understand, expand, retrieve, verify, explain.
Provides multi-step reasoning with explicit tool calls and retry on low confidence.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.db.sqlite_client import get_article_by_id
from app.pipeline.expand import (
    CAT_DIRECT,
    CAT_APPLIED,
    CAT_OUT,
    expand_query,
)
from app.pipeline.explain import generate_explanations
from app.pipeline.guard import validate_query, check_guard
from app.pipeline.retrieve import retrieve
from app.pipeline.understand import classify_query
from app.pipeline.verify import verify_candidates

# ─── Constants ──────────────────────────────────────────────────────────────
MAX_RETRIES = 2
MIN_VERIFY_SCORE = 0.01  # Threshold to consider verification "strong enough"
RRF_FLOOR = 0.005  # From verify.py VERIFY_RRF_FLOOR

# classify_query() returns "direct"|"topic"|"situation"|"vague" — map to expand.py's CAT_* constants
CLASSIFY_TO_EXPAND = {
    "direct": CAT_DIRECT,
    "topic": CAT_DIRECT,
    "situation": CAT_APPLIED,
    "vague": CAT_DIRECT,
}

# ─── Tool Definitions ───────────────────────────────────────────────────────

TOOL_SEARCH_ARTICLES = "search_articles"
TOOL_GET_ARTICLE = "get_article_by_number"
TOOL_COMPARE_ARTICLES = "compare_articles"

# ─── Data Structures ────────────────────────────────────────────────────────

@dataclass
class AgentStep:
    """Single step in the agent's reasoning trace."""
    step: int
    tool: str
    input: Dict[str, Any]
    output: Dict[str, Any]
    latency_ms: int
    retry: int = 0
    note: str = ""

@dataclass
class AgentState:
    """Mutable state during agent execution."""
    query: str
    session_id: str
    db_path: str
    expanded: Dict[str, Any] | None = None
    category: str = ""
    classification: Dict[str, Any] | None = None
    candidates: List[tuple[str, int, float, float | None]] = field(default_factory=list)
    verified: List[Dict[str, Any]] = field(default_factory=list)
    explanations: Dict[str, str] = field(default_factory=dict)
    steps: List[AgentStep] = field(default_factory=list)
    retry_count: int = 0
    final_status: str = "ok"
    error: Optional[str] = None


# ─── Tool Implementations ───────────────────────────────────────────────────

def tool_search_articles(
    query: str,
    expanded: Dict[str, Any],
    db_path: str,
    top_k: int = 8,
) -> Dict[str, Any]:
    """Search articles using FTS5 + RRF fusion."""
    start = time.perf_counter()
    results = retrieve(query, expanded, db_path=db_path)
    latency = int((time.perf_counter() - start) * 1000)
    return {
        "results": [
            {"article_id": r[0], "score": r[1], "rrf": r[2], "part": r[3]}
            for r in results
        ],
        "latency_ms": latency,
    }


def tool_get_article_by_number(
    article_id: str,
    db_path: str,
) -> Dict[str, Any]:
    """Fetch a single article by its ID from SQLite."""
    start = time.perf_counter()
    article = get_article_by_id(article_id, db_path=db_path)
    latency = int((time.perf_counter() - start) * 1000)
    if article:
        return {"article": article, "latency_ms": latency}
    return {"article": None, "latency_ms": latency, "error": f"Article {article_id} not found"}


def tool_compare_articles(
    article_ids: List[str],
    db_path: str,
) -> Dict[str, Any]:
    """Fetch multiple articles for comparison."""
    start = time.perf_counter()
    articles = {}
    for aid in article_ids:
        art = get_article_by_id(aid, db_path=db_path)
        if art:
            articles[aid] = art
    latency = int((time.perf_counter() - start) * 1000)
    return {"articles": articles, "latency_ms": latency}


# ─── Agent Orchestrator ─────────────────────────────────────────────────────

def _record_step(
    state: AgentState,
    tool: str,
    input_data: Dict[str, Any],
    output_data: Dict[str, Any],
    latency_ms: int,
    retry: int = 0,
    note: str = "",
) -> None:
    """Record a step in the agent's reasoning trace."""
    state.steps.append(
        AgentStep(
            step=len(state.steps) + 1,
            tool=tool,
            input=input_data,
            output=output_data,
            latency_ms=latency_ms,
            retry=retry,
            note=note,
        )
    )


def _should_retry(state: AgentState) -> bool:
    """Determine if we should retry based on verification confidence."""
    if state.retry_count >= MAX_RETRIES:
        return False

    # Check if verified candidates are weak
    if not state.verified:
        return True

    # Check if top verified candidate has low RRF score
    top_rrf = max((v.get("rrf", 0) for v in state.verified), default=0)
    if top_rrf < MIN_VERIFY_SCORE:
        return True

    # Check if no Part III articles found for direct/applied queries
    expanded_category = CLASSIFY_TO_EXPAND.get(state.category, CAT_DIRECT)
    if expanded_category in (CAT_DIRECT, CAT_APPLIED):
        has_part_iii = any(v.get("part_num") == "III" for v in state.verified)
        if not has_part_iii:
            return True

    return False


def _build_retry_query(state: AgentState) -> str:
    """Build an improved query for retry based on what we've learned."""
    original = state.query
    verified_ids = [v["article_id"] for v in state.verified]

    if not verified_ids:
        # No results at all - broaden the query
        return f"{original} constitutional rights fundamental"

    # We have some results but they're weak - try to be more specific
    if state.classification == "situation":
        # For situation queries, add more legal keywords
        return f"{original} Article {verified_ids[0]} fundamental rights"

    # Default: add article references to guide retrieval
    return f"{original} Article {' '.join(verified_ids[:3])}"


def run_agent(
    query: str,
    session_id: str,
    db_path: str,
    emit_fn=None,
    lang: str = "en",
) -> Dict[str, Any]:
    """Run the agentic RAG pipeline with tool calls and retry logic.

    Returns a dict compatible with the existing pipeline response format,
    plus an 'agent_steps' field containing the reasoning trace.
    """
    state = AgentState(query=query, session_id=session_id, db_path=db_path)

    def emit(step: str, status: str, detail: str = "", **extra):
        if emit_fn:
            emit_fn({"step": step, "status": status, "detail": detail, **extra})

    try:
        # ─── Step 0: Guard ──────────────────────────────────────────────
        emit("guard", "running", "Checking query safety...")
        guard_result = check_guard(query)  # This returns (is_safe, reason)
        is_safe, refusal_reason = guard_result
        if not is_safe:
            state.final_status = "refused"
            state.error = refusal_reason or "Query refused"
            emit("guard", "stopped", state.error)
            return _build_response(state)

        emit("guard", "done", "Query passed safety checks")

        # ─── Step 1: Understand (Classify) ──────────────────────────────
        emit("understand", "running", "Classifying query intent...")
        state.classification = classify_query(query)
        state.category = state.classification  # classify_query returns a string: "direct", "topic", "situation", or "vague"
        emit(
            "understand",
            "done",
            f"Category: {state.category}, Intent: {state.classification}",
        )

        # ─── Step 2: Expand ─────────────────────────────────────────────
        emit("expand", "running", "Expanding query with synonyms & legal terms...")
        state.expanded = expand_query(query, use_groq=state.classification == "direct")
        emit("expand", "done", f"Expanded with {len(state.expanded.get('keywords', []))} keywords")

        # ─── Step 3: Retrieve + Verify (with retry loop) ────────────────
        while True:
            emit("retrieve", "running", "Searching constitutional articles...")
            search_out = tool_search_articles(
                query=state.query,
                expanded=state.expanded,
                db_path=state.db_path,
            )
            _record_step(
                state,
                TOOL_SEARCH_ARTICLES,
                {"query": state.query, "expanded_keys": list(state.expanded.keys())},
                search_out,
                search_out["latency_ms"],
                retry=state.retry_count,
            )
            state.candidates = [
                (r["article_id"], r["score"], r["rrf"], r["part"])
                for r in search_out["results"]
            ]
            emit("retrieve", "done", f"Found {len(state.candidates)} candidates")

            if not state.candidates:
                emit("verify", "done", "No candidates to verify")
                state.verified = []
                break

            emit("verify", "running", "Verifying candidates against source text...")
            state.verified = verify_candidates(state.candidates, db_path=state.db_path)
            _record_step(
                state,
                "verify_candidates",
                {"candidate_count": len(state.candidates)},
                {
                    "verified_count": len(state.verified),
                    "ids": [v["article_id"] for v in state.verified],
                },
                0,
                retry=state.retry_count,
            )
            emit("verify", "done", f"Verified {len(state.verified)} articles")

            # Check if we should retry
            if _should_retry(state):
                state.retry_count += 1
                retry_query = _build_retry_query(state)
                top_rrf = max(
                    (v.get("rrf", 0) for v in state.verified), default=0
                )
                note = (
                    f"Retry {state.retry_count}/{MAX_RETRIES}: weak verification "
                    f"(top RRF: {top_rrf:.4f})"
                )
                emit("retry", "running", note)
                _record_step(
                    state,
                    "retry_loop",
                    {"reason": "weak_verification", "retry_count": state.retry_count},
                    {"new_query": retry_query},
                    0,
                    retry=state.retry_count,
                    note=note,
                )
                state.query = retry_query
                # Re-expand with new query
                state.expanded = expand_query(state.query, use_groq=state.classification == "direct")
                continue

            break

        # ─── Step 4: Optional - Get full article text for top results ────
        if state.verified:
            top_ids = [v["article_id"] for v in state.verified[:3]]
            emit("fetch_articles", "running", f"Fetching full text for {len(top_ids)} articles...")
            if top_ids:
                fetch_out = tool_get_article_by_number(top_ids[0], state.db_path)
                if fetch_out.get("article"):
                    _record_step(
                        state,
                        TOOL_GET_ARTICLE,
                        {"article_id": top_ids[0]},
                        fetch_out,
                        fetch_out["latency_ms"],
                    )

        # ─── Step 5: Explain ────────────────────────────────────────────
        if state.verified:
            emit("explain", "running", "Generating plain-language explanations...")
            verified_for_explain = [
                {"article_id": v["article_id"], "quote": v.get("body", "")}
                for v in state.verified
            ]
            state.explanations = generate_explanations(state.query, verified_for_explain, lang=lang)
            _record_step(
                state,
                "generate_explanations",
                {"article_count": len(state.verified)},
                {"explained_count": len(state.explanations)},
                0,
            )
            emit("explain", "done", f"Explained {len(state.explanations)} articles")
        else:
            state.final_status = "abstain"
            emit("explain", "skipped", "No verified articles to explain")

    except Exception as e:
        state.final_status = "error"
        state.error = str(e)
        emit("error", "stopped", f"Agent error: {e}")

    return _build_response(state)


def _build_response(state: AgentState) -> Dict[str, Any]:
    """Build the final response dict compatible with existing pipeline format."""
    # Convert verified candidates to cards format
    cards = []
    for v in state.verified:
        # Convert to card format - use body field instead of quote
        cards.append(
            {
                "article_id": v["article_id"],
                "article_num": v.get("article_num", f"Article {v['article_id']}"),
                "part_num": v.get("part_num", ""),
                "part_name": v.get("part_name", ""),
                "title": v.get("title", ""),
                "quote": v.get("body", ""),  # Use body instead of quote
                "explanation": state.explanations.get(v["article_id"], ""),
                "score": v.get("rrf", 0),
            }
        )

    # Determine final status
    status = state.final_status
    if status == "ok" and not cards:
        status = "abstain"

    # Build agent_steps for UI trace
    agent_steps = []
    for s in state.steps:
        agent_steps.append(
            {
                "step": s.step,
                "tool": s.tool,
                "input": s.input,
                "output": s.output,
                "latency_ms": s.latency_ms,
                "retry": s.retry,
                "note": s.note,
            }
        )

    return {
        "status": status,
        "cards": cards,
        "part_iii_note": (
            "These articles belong to Part III (Fundamental Rights) of the Constitution."
            if any(c.get("part_num") == "III" for c in cards)
            else ""
        ),
        "disclaimer": (
            "This information is for educational purposes only and does not constitute legal advice. "
            "Consult a qualified lawyer for your specific situation."
        ),
        "agent_steps": agent_steps,
        "category": state.category,
        "classification": state.classification,
        "retry_count": state.retry_count,
        "error": state.error,
    }