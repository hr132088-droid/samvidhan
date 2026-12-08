"""Tests for app/db/sqlite_client.py (T-4.2, T-4.3)."""

from scripts.ingest import insert_articles
from app.db.sqlite_client import fts5_search, get_article_by_id


def test_get_article_by_id_and_fts5(tmp_path):
    db_file = str(tmp_path / "test.db")
    insert_articles(
        db_file,
        [
            {
                "article_id": "21",
                "article_num": "Article 21",
                "part_num": "III",
                "part_name": "Fundamental Rights",
                "title": "Protection of life and personal liberty",
                "body": "No person shall be deprived of his life or personal liberty.",
                "is_omitted": 0,
                "created_at": "2026-01-01T00:00:00Z",
            }
        ],
        rebuild=True,
    )

    row = get_article_by_id("21", db_path=db_file)
    assert row is not None
    assert row["article_id"] == "21"
    assert get_article_by_id("500", db_path=db_file) is None

    fts_hits = fts5_search("personal liberty", top_k=5, db_path=db_file)
    assert len(fts_hits) == 1
    assert fts_hits[0][0] == "21"
