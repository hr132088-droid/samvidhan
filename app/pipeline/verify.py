"""Verify step: fetch verbatim Article text from SQLite and apply relevance gating.

Responsibilities (expanded after the deployed-app failure chain):
1. Fetch full SQLite rows for each retrieved candidate (verbatim quotes).
2. Drop candidates whose article_id has no SQLite row.
3. Apply the relevance gate HERE (not in retrieval): if the best candidate's
   cosine distance is beyond the abstention threshold AND there is no exact-ID
   or strong FTS signal, abstain. Otherwise return the verified list.
"""

import os
from typing import Any

from app.db.sqlite_client import DEFAULT_DB_PATH, get_article_by_id

# Relevance gate — applied at Verify, after retrieval, not before.
# A candidate is considered relevant if ANY of:
#   - it came from an exact Article-ID lookup (user named it), or
#   - its cosine distance is below this threshold, or
#   - it appears in the FTS5 top results (keyword evidence)
VERIFY_DISTANCE_THRESHOLD = float(os.getenv("VERIFY_DISTANCE_THRESHOLD", "0.75"))


def verify_candidates(
    candidates: list[tuple[str, int, float, float | None]],
    db_path: str = DEFAULT_DB_PATH,
    distance_threshold: float = VERIFY_DISTANCE_THRESHOLD,
) -> list[dict[str, Any]]:
    """Fetch full SQLite rows for retrieved article_ids, applying relevance gating.

    candidates: [(article_id, chunk_index, rrf_score, cosine_distance)]
    Returns verified article rows (dicts) or an empty list to signal abstention.
    """
    verified: list[dict[str, Any]] = []
    seen: set[str] = set()

    for article_id, _chunk_idx, rrf_score, dist in candidates:
        if article_id in seen:
            continue

        row = get_article_by_id(article_id, db_path=db_path)
        if row is None:
            continue  # not a real Article in the database — drop

        # Relevance gate:
        # - RRF score above the noise floor means at least one retrieval path
        #   ranked this Article meaningfully (exact/FTS/vector agreement).
        # - OR cosine distance is close enough for a confident vector match.
        # - A None distance means the candidate came from exact/FTS only —
        #   always relevant (the user or keywords named it).
        if rrf_score <= 0.0:
            continue
        if dist is not None and dist > distance_threshold and rrf_score < 0.015:
            # Weak on every signal — genuinely irrelevant
            continue

        seen.add(article_id)
        verified.append(row)

    return verified
