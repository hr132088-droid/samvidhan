"""Clarify step: ask one follow-up question for vague queries; track per-session state.

Only 'vague' intent triggers a clarification. 'direct', 'topic', and
'situation' intents are all well-formed and proceed straight to retrieval.
"""

# In-process session store: session_id → number of clarifications asked
_SESSION_CLARIFY_COUNT: dict[str, int] = {}


def needs_clarification(query_type: str, session_id: str) -> bool:
    """Return True only when the query is vague AND this session has not yet been clarified."""
    if query_type != "vague":
        return False
    if _SESSION_CLARIFY_COUNT.get(session_id, 0) >= 1:
        return False
    return True


def mark_clarified(session_id: str) -> None:
    """Record that a clarification question has been sent for this session."""
    _SESSION_CLARIFY_COUNT[session_id] = _SESSION_CLARIFY_COUNT.get(session_id, 0) + 1


def get_clarification_question() -> str:
    """Return a single-sentence clarification question."""
    return (
        "Could you briefly describe which specific right, situation, or "
        "Article of the Constitution you want to know about?"
    )


def reset_session(session_id: str) -> None:
    """Clear clarification state for a session (call when session ends or resets)."""
    _SESSION_CLARIFY_COUNT.pop(session_id, None)
