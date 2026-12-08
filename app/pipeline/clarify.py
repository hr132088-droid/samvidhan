"""Clarify step: ask one follow-up question for vague queries and track session state."""

_CLARIFIED_SESSIONS: set[str] = set()


def needs_clarification(query_type: str, session_id: str) -> bool:
    """Return True if query is vague and this session has not been clarified yet."""
    if query_type != "vague":
        return False
    if session_id in _CLARIFIED_SESSIONS:
        return False
    return True


def mark_clarified(session_id: str) -> None:
    """Record that this session has already received a clarification question."""
    _CLARIFIED_SESSIONS.add(session_id)


def get_clarification_question() -> str:
    """Return a single-sentence clarification question."""
    return "Could you briefly describe which specific right, situation, or Article of the Constitution you want to know about?"
