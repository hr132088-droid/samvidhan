"""SQLite client wrapper for Samvidhan Saathi."""

import re
import sqlite3
from typing import Any

DEFAULT_DB_PATH = "db/constitution.db"


def get_article_by_id(article_id: str, db_path: str = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    """Fetch a single Article row by article_id, or None if not found."""
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                """
                SELECT article_id, article_num, part_num, part_name, title, body, is_omitted, created_at
                FROM articles
                WHERE article_id = ?
                """,
                (article_id,),
            ).fetchone()
            return dict(row) if row else None
    except sqlite3.Error:
        return None


def fts5_search(
    query: str,
    top_k: int = 10,
    db_path: str = DEFAULT_DB_PATH,
) -> list[tuple[str, float]]:
    """Run FTS5 BM25 search on article_fts and return (article_id, bm25_score) pairs."""
    tokens = re.findall(r"[A-Za-z0-9]+", query)
    if not tokens:
        return []
    fts_query = " OR ".join(tokens)

    try:
        with sqlite3.connect(db_path) as conn:
            rows = conn.execute(
                """
                SELECT article_id, bm25(article_fts) AS score
                FROM article_fts
                WHERE article_fts MATCH ?
                ORDER BY score
                LIMIT ?
                """,
                (fts_query, top_k),
            ).fetchall()
            return [(str(r[0]), float(r[1])) for r in rows]
    except sqlite3.Error:
        return []
