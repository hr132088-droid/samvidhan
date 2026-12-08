"""Verify step: fetch verbatim Article text from SQLite for each retrieved candidate."""

from typing import Any

from app.db.sqlite_client import DEFAULT_DB_PATH, get_article_by_id


def verify_candidates(
    candidates: list[tuple[str, int, float, float | None]],
    db_path: str = DEFAULT_DB_PATH,
) -> list[dict[str, Any]]:
    """Fetch full SQLite rows for retrieved article_ids; drop any missing rows."""
    verified: list[dict[str, Any]] = []
    seen: set[str] = set()
    for article_id, _chunk_idx, _rrf, _dist in candidates:
        if article_id in seen:
            continue
        row = get_article_by_id(article_id, db_path=db_path)
        if row is not None:
            seen.add(article_id)
            verified.append(row)
    return verified
