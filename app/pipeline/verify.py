"""Verify step: fetch verbatim Article text from SQLite and gate relevance.

SQLite-only pipeline: candidates arrive with an RRF score and no vector
distance. Relevance gating:
1. article_id must exist in SQLite (verbatim quote source), and
2. RRF score must be above the noise floor (at least one retrieval path
   ranked this Article meaningfully).
"""

from app.db.sqlite_client import DEFAULT_DB_PATH, get_article_by_id

# RRF noise floor — below this, the candidate matched nothing meaningfully.
VERIFY_RRF_FLOOR = 0.005


def verify_candidates(
    candidates: list[tuple[str, int, float, float | None]],
    db_path: str = DEFAULT_DB_PATH,
    rrf_floor: float = VERIFY_RRF_FLOOR,
) -> list[dict]:
    """Fetch full SQLite rows for retrieved article_ids, applying relevance gating.

    candidates: [(article_id, chunk_index, rrf_score, cosine_distance_or_None)]
    Returns verified article rows (dicts) or an empty list to signal abstention.
    """
    verified: list[dict] = []
    seen: set[str] = set()

    for article_id, _chunk_idx, rrf_score, _dist in candidates:
        if article_id in seen:
            continue
        if rrf_score < rrf_floor:
            continue  # below noise floor — no meaningful match

        row = get_article_by_id(article_id, db_path=db_path)
        if row is None:
            continue  # not a real Article in the database — drop

        seen.add(article_id)
        verified.append(row)

    return verified
