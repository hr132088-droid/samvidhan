"""SQLite-only retrieval: exact Article-ID lookup + FTS5 (BM25) with RRF fusion.

Vector/ChromaDB retrieval removed for the 512MB Render deployment — zero
embedding model overhead in RAM. Recall comes from three cheap sources:

1. Exact Article-ID extraction (regex) from the user query, plus Article IDs
   contributed by Groq query expansion (app/pipeline/expand.py).
2. SQLite FTS5 BM25 over the raw query AND the expanded query (everyday
   language mapped to constitutional vocabulary).
3. Part III boost so broad civic queries surface Fundamental Rights first.

Abstention happens in Verify (Step 5), never here.
"""

import re

from app.db.sqlite_client import DEFAULT_DB_PATH, fts5_search, get_article_by_id

RRF_K = 60
FTS_TOP_K = 10

# Part III spans Articles 12–35 (Fundamental Rights).
PART_III_BOOST_KEYWORDS = re.compile(
    r"\b(equal(ity|s)?|freedom|right(s)?|liberty|life|speech|expression|religion|"
    r"assembly|association|movement|profession|arrest|detain|discrimination|"
    r"untouchab|forced\s+labour|traffic|exploitation|education|minority|"
    r"constitutional\s+remed|habeas\s+corpus|fundamental)\b",
    re.IGNORECASE,
)
PART_III_IDS = {str(n) for n in range(12, 36)} | {
    "17", "18", "19A", "21A", "31A", "31B", "31C"
}


def _part_iii_boost(art_id: str, query: str, boost: float = 0.25) -> float:
    """Additive RRF score boost for Part III articles on civic/rights queries."""
    if art_id in PART_III_IDS and PART_III_BOOST_KEYWORDS.search(query):
        return boost
    return 0.0


def rrf_fuse(
    exact_ids: list[str],
    fts_results: list[tuple[str, float]],
    query: str = "",
    top_k: int = 5,
    k: int = RRF_K,
) -> list[tuple[str, int, float, float | None]]:
    """Fuse ranked lists with Reciprocal Rank Fusion + Part III boost.

    Returns [(article_id, chunk_index=0, rrf_score, cosine_distance=None)].
    """
    scores: dict[str, float] = {}

    for rank, art_id in enumerate(exact_ids, start=1):
        # Exact Article-ID references dominate: 1/rank (1.0, 0.5, 0.33…)
        # far above any FTS-only contribution.
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / rank

    for rank, (art_id, _bm25) in enumerate(fts_results, start=1):
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / (k + rank)

    for art_id in list(scores.keys()):
        scores[art_id] += _part_iii_boost(art_id, query)

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
    return [(art_id, 0, rrf_score, None) for art_id, rrf_score in ranked]


def retrieve(
    query: str,
    expanded: dict | None = None,
    top_k: int = 5,
    db_path: str = DEFAULT_DB_PATH,
) -> list[tuple[str, int, float, float | None]]:
    """Run SQLite-only retrieval. Returns [(article_id, chunk_index, rrf_score, None)].

    `expanded` is the output of app.pipeline.expand.expand_query() — provides
    extra Article IDs (from Groq) and an expanded FTS query string. Falls back
    to plain FTS5 on the raw query if absent.
    """
    exp = expanded or {}
    article_ids: list[str] = list(exp.get("article_ids") or [])
    expanded_query: str = exp.get("expanded_query") or query

    # ── Path 1: exact Article-ID lookup ──────────────────────────────
    exact_ids = [
        aid for aid in article_ids
        if get_article_by_id(aid, db_path=db_path) is not None
    ]
    # User explicitly named Articles that don't exist → genuine miss
    if article_ids and not exact_ids:
        return []

    # ── Path 2: FTS5 BM25 on raw + expanded query ────────────────────
    fts_raw = fts5_search(query, top_k=FTS_TOP_K, db_path=db_path)
    fts_expanded = fts5_search(expanded_query, top_k=FTS_TOP_K, db_path=db_path) \
        if expanded_query != query else []

    # RRF-merge both FTS lists (raw + expanded), keeping best fused score
    fts_fused: dict[str, float] = {}
    for lst in (fts_raw, fts_expanded):
        for rank, (aid, _bm25) in enumerate(lst, start=1):
            fts_fused[aid] = fts_fused.get(aid, 0.0) + 1.0 / (RRF_K + rank)
    fts_results = [
        (aid, score) for aid, score in
        sorted(fts_fused.items(), key=lambda x: x[1], reverse=True)
    ]

    # Fallback: if nothing found anywhere, return empty (Verify abstains)
    if not exact_ids and not fts_results:
        return []

    return rrf_fuse(exact_ids, fts_results, query=query, top_k=top_k)
