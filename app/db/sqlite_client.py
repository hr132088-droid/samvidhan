"""SQLite client wrapper for Samvidhan Saathi.

Paths are resolved relative to the project root (parent of app/) so the
database is found regardless of the process working directory — critical
for deployments (Render, Docker) where CWD may differ from repo root.
"""

from pathlib import Path
import re
import sqlite3
from typing import Any

# Resolve project root: this file lives at <root>/app/db/sqlite_client.py
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = str(PROJECT_ROOT / "db" / "constitution.db")

# Common English stopwords that add noise to FTS5 queries
STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "of", "in", "on", "at", "to", "for", "with", "by", "from", "about",
    "what", "which", "who", "whom", "how", "when", "where", "why", "do",
    "does", "did", "can", "could", "will", "would", "should", "shall",
    "may", "might", "must", "have", "has", "had", "and", "or", "not",
    "no", "yes", "it", "its", "this", "that", "these", "those", "i",
    "you", "he", "she", "we", "they", "me", "him", "her", "us", "them",
    "my", "your", "his", "hers", "our", "their", "as", "if", "then",
    "than", "so", "such", "any", "all", "some", "there", "here",
    # Generic tokens that weakly match hundreds of Articles — dropped so
    # statutory/out-of-domain phrasing never drags in unrelated Articles
    "act", "acts", "public", "person", "india", "law", "laws", "legal",
    "drive", "driving", "money", "make", "tell", "say", "thing",
    "matter", "want", "know", "get", "give", "help",
}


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


def count_articles(db_path: str = DEFAULT_DB_PATH) -> int:
    """Return total number of articles in the database (for /health)."""
    try:
        with sqlite3.connect(db_path) as conn:
            (n,) = conn.execute("SELECT COUNT(*) FROM articles").fetchone()
            return int(n)
    except sqlite3.Error:
        return 0


def _build_fts_query(query: str) -> str:
    """Build an OR-joined FTS5 match expression from meaningful tokens.

    'Which Articles cover freedom of speech?' → 'articles cover freedom speech'
    Stopwords are dropped; remaining tokens are joined with OR so that ANY
    matching keyword surfaces the Article (recall-first). FTS5's bm25()
    naturally ranks Articles matching more keywords higher.
    """
    tokens = re.findall(r"[A-Za-z0-9]+", query.lower())
    meaningful = [t for t in tokens if t not in STOPWORDS and len(t) > 1]
    if not meaningful:
        # fall back to all tokens (even stopwords) rather than empty
        meaningful = tokens
    return " OR ".join(meaningful)


def fts5_search(
    query: str,
    top_k: int = 10,
    db_path: str = DEFAULT_DB_PATH,
) -> list[tuple[str, float]]:
    """Run FTS5 BM25 search on article_fts and return (article_id, bm25_score) pairs.

    Tokens are joined with OR (not AND) so natural-language questions match
    Articles containing any of the key terms. bm25() ranks better matches first.
    """
    fts_query = _build_fts_query(query)
    if not fts_query:
        return []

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
