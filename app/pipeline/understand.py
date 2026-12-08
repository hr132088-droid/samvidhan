"""Understand step: classify query intent, with conversation context support."""

import re

from app.pipeline.retrieve import extract_article_ids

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

# Keywords that strongly signal a situation-based query
SITUATION_KEYWORDS = re.compile(
    r"\b(police|arrest|court|speech|religion|equality|detain|job|school|vote|"
    r"landlord|employer|discriminat|imprison|custody|bail|protest|assembl|"
    r"freedom|education|property|forced|labour|traffic|exploit|minority|"
    r"president|parliament|governor|state|citizen|election|amendment|"
    r"directive|principal|schedule|emergency|fundamental|duty|duties)\b",
    re.IGNORECASE,
)


def classify_query(query: str, history: list[str] | None = None) -> str:
    """Classify query as 'direct', 'situation', 'vague', or 'other'.

    If conversation history is supplied, a vague follow-up query is promoted
    to 'situation' so the pipeline does not ask a second clarification question.
    """
    cleaned = query.strip().lower()

    # Explicit Article reference → always direct
    if extract_article_ids(query):
        return "direct"

    # Exact vague phrase or very short query with no situational signal
    if cleaned in VAGUE_QUERIES or (
        len(cleaned.split()) <= 2 and not SITUATION_KEYWORDS.search(cleaned)
    ):
        # If the user already answered a clarification (history has prior turn), treat as situation
        if history:
            return "situation"
        return "vague"

    # Situational keyword present → situation
    if SITUATION_KEYWORDS.search(cleaned):
        return "situation"

    # Default: treat as situation (best-effort retrieval is better than refusing)
    return "situation"
