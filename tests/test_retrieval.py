"""Tests for hybrid retrieval, RRF fusion, and Verify-level abstention.

Contract (after recall-first redesign):
- retrieve() NEVER filters by similarity cutoff — always returns candidates.
- Relevance gating / abstention happens in verify_candidates (Step 5).
- Exact Article-ID references dominate ranking (direct queries must return
  the named Article first).
"""

from app.pipeline.retrieve import extract_article_ids, retrieve, rrf_fuse
from app.pipeline.verify import verify_candidates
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


def test_exact_article_reference_dominates_ranking():
    """A named Article must outrank any FTS/vector-only candidate."""
    fused = rrf_fuse(
        exact_ids=["14"],
        fts_results=[("15", -1.0), ("16", -0.9), ("19", -0.8)],
        vector_results=[("19", 0, 0.10), ("21", 0, 0.15)],
        top_k=5,
    )
    assert fused[0][0] == "14"


def test_retrieve_returns_candidates_without_similarity_cutoff(tmp_path, monkeypatch):
    """Recall-first: even a weak vector match must be returned by retrieve().

    The old behaviour zeroed results when cosine distance exceeded a
    threshold inside retrieval — that caused the deployed '0 candidates'
    failure. Abstention is now Verify's job.
    """
    db_file = str(tmp_path / "db.db")
    insert_articles(db_file, [], rebuild=True)

    import sys

    monkeypatch.setattr(
        sys.modules["app.pipeline.retrieve"],
        "vector_search",
        lambda *args, **kwargs: [("21", 0, 0.40)],  # distance ABOVE old 0.35 cutoff
    )
    results = retrieve(
        "cricket match",
        embed_fn=lambda q: [0.1, 0.2],
        db_path=db_file,
    )
    # retrieve must NOT zero this out — the candidate is returned
    assert results != []
    assert results[0][0] == "21"
    assert results[0][3] == 0.40  # distance preserved for Verify to judge


def test_verify_gates_weak_candidates(tmp_path):
    """Verify drops candidates that are weak on every signal (abstention)."""
    # A candidate with negligible RRF score AND a far cosine distance
    # is genuinely irrelevant — Verify must drop it.
    candidates = [("99", 0, 0.001, 0.90)]  # (id, chunk, rrf, dist)
    verified = verify_candidates(candidates)
    assert verified == []


def test_verify_accepts_exact_and_strong_matches(tmp_path):
    """Candidates with strong RRF or close distance pass the gate."""
    # Strong RRF (came from multiple agreeing paths)
    candidates_strong = [("14", 0, 0.05, 0.30)]
    assert verify_candidates(candidates_strong) != []

    # Named by exact ID (no distance)
    candidates_exact = [("14", 0, 1.0, None)]
    assert verify_candidates(candidates_exact) != []
