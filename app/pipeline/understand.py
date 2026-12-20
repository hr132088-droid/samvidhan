"""Understand step: classify query intent, with conversation context support.

IMPORTANT: the returned intent label is used ONLY by the Clarify step to
decide whether to ask a follow-up. It must NEVER be used to apply metadata
WHERE clauses or category filters in retrieval — doing so previously
excluded Part III (Fundamental Rights) from broad queries like
"Which Articles cover freedom of speech?". Retrieval is always unrestricted;
precision comes from ranking (RRF + Part III boost), not from filtering.
"""

import re

from app.pipeline.expand import extract_article_ids_local as extract_article_ids

VAGUE_QUERIES = {
    "my rights",
    "rights",
    "constitution",
    "help",
    "law",
    "fundamental rights",
    "articles",
    "what are my rights",
    "rights in india",
}

# A query is 'article_lookup' when it asks which Articles cover a topic —
# these are broad topical queries that must NOT be treated as restrictive.
TOPIC_LOOKUP_KEYWORDS = re.compile(
    r"\b(which|what)\s+(articles?|provisions?|parts?|sections?)\b"
    r"|\bcover(s|ed|ing)?\b"
    r"|\blist\b"
    r"|\ball\b.*\barticles?\b",
    re.IGNORECASE,
)

# Keywords that signal a personal-situation query
SITUATION_KEYWORDS = re.compile(
    r"\b(police|arrest|court|detain|custody|bail|landlord|employer|"
    r"discriminat|imprison|suspended|expelled|fired|locked\s+out|"
    r"my\s+(brother|sister|father|mother|friend|school|job|land))\b",
    re.IGNORECASE,
)


FOLLOWUP_REFERENCE_RE = re.compile(
    r"\b(it|its|this\s+article|that\s+article|that\s+right|give\s+an\s+example|exceptions?)\b",
    re.IGNORECASE,
)


def resolve_followup_query(query: str, history: list[dict] | None = None) -> str:
    """Enrich a follow-up question with primary_articles from the previous turn."""
    if not history:
        return query
    if extract_article_ids(query):
        return query
    if not FOLLOWUP_REFERENCE_RE.search(query):
        return query
    last_turn = history[-1] if isinstance(history[-1], dict) else {}
    primary = last_turn.get("primary_articles") or []
    if isinstance(primary, list) and primary:
        refs = " ".join(f"Article {a}" for a in primary[:2] if a)
        if refs:
            return f"{query} (referring to {refs})"
    return query


def classify_query(query: str, history: list[str] | None = None) -> str:
    """Classify query intent.

    Returns one of:
      'direct'   — explicit Article number reference
      'topic'    — "which Articles cover X" style topical lookups
      'situation'— personal-situation or general constitutional question
      'vague'    — too little context; Clarify step should ask a follow-up

    None of these labels restrict retrieval. They only drive clarification.
    """
    cleaned = query.strip().lower()

    # Explicit Article reference → direct
    if extract_article_ids(query):
        return "direct"

    # Topical lookup ("Which Articles cover freedom of speech?") → topic.
    # These are broad, well-formed questions — never vague, never filtered.
    if TOPIC_LOOKUP_KEYWORDS.search(cleaned):
        return "topic"

    # Exact vague phrase or very short query with no signal
    if cleaned in VAGUE_QUERIES or (
        len(cleaned.split()) <= 2 and not SITUATION_KEYWORDS.search(cleaned)
    ):
        if history:
            return "situation"
        return "vague"

    # Personal-situation keywords
    if SITUATION_KEYWORDS.search(cleaned):
        return "situation"

    # Everything else is a general constitutional question → situation
    return "situation"
