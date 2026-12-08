"""Understand step: classify query intent."""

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
}


def classify_query(query: str) -> str:
    """Classify query as 'direct', 'situation', 'vague', or 'other'."""
    cleaned = query.strip().lower()
    if extract_article_ids(query):
        return "direct"
    if cleaned in VAGUE_QUERIES or len(cleaned.split()) <= 2:
        return "vague"
    if re.search(r"\b(police|arrest|court|speech|religion|equality|detain|job|school|vote)\b", cleaned):
        return "situation"
    return "situation"
