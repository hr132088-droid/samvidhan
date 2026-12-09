"""Tests for SQLite-only retrieval (exact Article-ID + FTS5 + RRF fusion).

Contract (after vector removal for the 512MB deployment):
- retrieve() has no embed_fn; recall comes from expanded FTS queries.
- Exact Article-ID references dominate ranking.
- Abstention happens in verify_candidates, not retrieve.
"""

from app.pipeline.expand import expand_local, extract_article_ids_local
from app.pipeline.retrieve import retrieve, rrf_fuse
from app.pipeline.verify import verify_candidates
from scripts.ingest import insert_articles


def _seed_db(tmp_path, articles=None):
    if articles is None:
        articles = [
            {
                "article_id": "14",
                "article_num": "Article 14",
                "part_num": "III",
                "part_name": "Fundamental Rights",
                "title": "Equality before law",
                "body": "The State shall not deny to any person equality before the law.",
                "is_omitted": 0,
                "created_at": "2026-01-01T00:00:00Z",
            },
            {
                "article_id": "21",
                "article_num": "Article 21",
                "part_num": "III",
                "part_name": "Fundamental Rights",
                "title": "Protection of life and personal liberty",
                "body": "No person shall be deprived of his life or personal liberty.",
                "is_omitted": 0,
                "created_at": "2026-01-01T00:00:00Z",
            },
            {
                "article_id": "22",
                "article_num": "Article 22",
                "part_num": "III",
                "part_name": "Fundamental Rights",
                "title": "Protection against arrest and detention",
                "body": "No person who is arrested shall be detained in custody without being informed.",
                "is_omitted": 0,
                "created_at": "2026-01-01T00:00:00Z",
            },
        ]
    db_file = str(tmp_path / "db.db")
    insert_articles(db_file, articles, rebuild=True)
    return db_file


def test_extract_article_ids_variants():
    assert extract_article_ids_local("What does Article 21 say?") == ["21"]
    assert extract_article_ids_local("Art. 21") == ["21"]
    assert extract_article_ids_local("Article 21A and Art. 51A") == ["21A", "51A"]


def test_local_expansion_maps_everyday_language():
    exp = expand_local("The police arrested my brother")
    terms = " ".join(exp["keywords"]).lower()
    assert "arrest" in terms or "detention" in terms or "custody" in terms


def test_exact_article_reference_dominates_ranking():
    fused = rrf_fuse(
        exact_ids=["14"],
        fts_results=[("21", -1.0), ("22", -0.9)],
        top_k=5,
    )
    assert fused[0][0] == "14"


def test_rrf_fuse_merges_fts_only_results():
    fused = rrf_fuse(
        exact_ids=[],
        fts_results=[("21", -1.5), ("22", -1.0)],
        top_k=5,
    )
    ids = [r[0] for r in fused]
    assert "21" in ids and "22" in ids


def test_retrieve_expanded_fts_finds_relevant_article(tmp_path):
    """Situation query 'arrested without being told why' → Article 22 via
    the expanded FTS query (synonym expansion adds arrest/detention terms)."""
    db_file = _seed_db(tmp_path)
    results = retrieve(
        "The police arrested my brother and did not inform him why",
        expanded=expand_local("The police arrested my brother and did not inform him why") | {
            "expanded_query": (
                "The police arrested my brother and did not inform him why "
                "arrest detention custody"
            )
        },
        db_path=db_file,
    )
    ids = [r[0] for r in results]
    assert ids, "retrieval returned zero candidates"
    assert "22" in ids


def test_retrieve_exact_id_lookup(tmp_path):
    db_file = _seed_db(tmp_path)
    results = retrieve(
        "What does Article 14 say?",
        expanded={"article_ids": ["14"], "expanded_query": "What does Article 14 say?"},
        db_path=db_file,
    )
    assert results[0][0] == "14"


def test_retrieve_nonexistent_article_returns_empty(tmp_path):
    db_file = _seed_db(tmp_path)
    results = retrieve(
        "What does Article 999 say?",
        expanded={"article_ids": ["999"], "expanded_query": "What does Article 999 say?"},
        db_path=db_file,
    )
    assert results == []


def test_verify_gates_noise_floor(tmp_path):
    """Candidates below the RRF noise floor are dropped (abstention path)."""
    candidates = [("99", 0, 0.001, None)]
    assert verify_candidates(candidates) == []


def test_verify_accepts_exact_and_fts_candidates(tmp_path):
    db_file = _seed_db(tmp_path)
    strong = [("14", 0, 1.0, None)]
    fts_only = [("21", 0, 1.0 / 61, None)]
    assert [v["article_id"] for v in verify_candidates(strong, db_path=db_file)] == ["14"]
    assert [v["article_id"] for v in verify_candidates(fts_only, db_path=db_file)] == ["21"]
