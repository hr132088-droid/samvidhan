"""In-process session store for conversation history.

Keeps the last N turns per session so the pipeline can resolve
follow-up queries ("what about detention?") against prior context.
"""

from collections import deque
from typing import TypedDict

MAX_HISTORY = 3  # number of prior (query, response_summary) pairs to retain


class Turn(TypedDict):
    query: str
    article_ids: list[str]   # article IDs returned in that turn
    query_type: str          # direct / situation / vague


# session_id → deque of Turn
_STORE: dict[str, deque[Turn]] = {}


def get_history(session_id: str) -> list[Turn]:
    """Return prior turns for this session, oldest first."""
    return list(_STORE.get(session_id, deque()))


def add_turn(session_id: str, query: str, article_ids: list[str], query_type: str) -> None:
    """Append a completed turn to the session history."""
    if session_id not in _STORE:
        _STORE[session_id] = deque(maxlen=MAX_HISTORY)
    _STORE[session_id].append(
        Turn(query=query, article_ids=article_ids, query_type=query_type)
    )


def build_context_query(session_id: str, current_query: str) -> str:
    """Return an enriched query string that incorporates prior turn context.

    If the user asked about Article 21 in the last turn and now asks
    "what about detention?", this returns something like:
        "what about detention? [context: Article 21, Article 22]"
    so retrieval sees the relevant Article numbers.
    """
    history = get_history(session_id)
    if not history:
        return current_query

    # Collect article IDs from the last 2 turns
    prior_ids: list[str] = []
    for turn in history[-2:]:
        prior_ids.extend(turn["article_ids"])

    if not prior_ids:
        return current_query

    id_str = ", ".join(f"Article {aid}" for aid in dict.fromkeys(prior_ids))
    return f"{current_query} [context: {id_str}]"


def clear_session(session_id: str) -> None:
    """Remove all history for a session."""
    _STORE.pop(session_id, None)
