"""Tests for hybrid retrieval and RRF fusion in app/pipeline/retrieve.py."""

from app.pipeline.retrieve import extract_article_ids, retrieve, rrf_fuse
from scripts.ingest import insert_articles


def test_extract_article_ids_variants():
    assert extract_article_ids("What does Article 21 say?") == ["21"]
    assert extract_article_ids("Art. 21") == ["21"]
    assert extract_article_ids("Article 21A and Art. 51A") == ["21A", "51A"]


def test_rrf_fuse_merges_and_ranks():
    fused = rrf_fuse(
        exact_ids=["21"],
        fts_results=[("21", -1.5), ("22", -1.0)],
        vector_results=[("22", 0, 0.12), ("19", 0, 0.20)],
        top_k=5,
    )
    ids = [r[0] for r in fused]
    assert ids[0] == "21"
    assert "22" in ids
    assert "19" in ids


def test_abstention_when_no_exact_or_fts_and_distance_above_threshold(tmp_path, monkeypatch):
    db_file = str(tmp_path / "empty.db")
    insert_articles(db_file, [], rebuild=True)

    import sys

    monkeypatch.setattr(
        sys.modules["app.pipeline.retrieve"],
        "vector_search",
        lambda *args, **kwargs: [("21", 0, 0.40)],
    )
    results = retrieve(
        "cricket match",
        embed_fn=lambda q: [0.1, 0.2],
        db_path=db_file,
        abstention_threshold=0.35,
    )
    assert results == []
