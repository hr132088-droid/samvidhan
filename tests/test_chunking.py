"""Tests for clause-aware chunking in scripts/chunking.py (T-02-01 to T-02-05)."""

from scripts.chunking import chunk_article


def _make_article(article_id: str, body: str) -> dict:
    return {
        "article_id": article_id,
        "article_num": f"Article {article_id}",
        "part_num": "I",
        "part_name": "The Union And Its Territory",
        "title": "Test Title",
        "body": body,
    }


def test_short_article_single_chunk():
    art = _make_article("1", "(1) India, that is Bharat, shall be a Union of States.")
    chunks = chunk_article(art, max_tokens=400)
    assert len(chunks) == 1
    assert chunks[0]["chunk_index"] == 0
    assert chunks[0]["article_id"] == "1"


def test_long_article_splits_by_clause():
    long_c1 = "(1) " + ("emergency provision " * 150)
    long_c2 = "(2) " + ("proclamation shall be laid " * 150)
    long_c3 = "(3) " + ("revoked by subsequent proclamation " * 150)
    art = _make_article("356", f"{long_c1}\n{long_c2}\n{long_c3}")
    chunks = chunk_article(art, max_tokens=400)
    assert len(chunks) == 3
    assert [c["chunk_index"] for c in chunks] == [1, 2, 3]
    assert all(c["article_id"] == "356" for c in chunks)


def test_long_article_without_clauses_stays_single_chunk():
    art = _make_article("999", "Proviso without numbered clauses " * 200)
    chunks = chunk_article(art, max_tokens=400)
    assert len(chunks) == 1
    assert chunks[0]["chunk_index"] == 0
