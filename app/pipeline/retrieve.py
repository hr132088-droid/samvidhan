"""Category-gated SQLite retrieval: exact Article-ID lookup + FTS5 (BM25).

Routing rules (from app/pipeline/expand.py classification):
- out_of_domain              → NO retrieval at all (empty result).
- statutory_non_constitutional
                             → exact Article-ID lookup ONLY, restricted to the
                               high-confidence indirect links identified by
                               expand.py. No broad FTS5 keyword search — weak
                               token overlaps ("public", "drive", "money",
                               "act") must never pollute the LLM context.
- direct/applied constitutional
                             → exact Article-ID lookup + BM25 FTS5 over the
                               raw and expanded queries, fused with RRF,
                               with a relevance cutoff so noise is dropped.

Abstention is decided in Verify (Step 5), never here — except that
out_of_domain and unmatched statutory queries return [] by design.
"""

import re

from app.db.sqlite_client import DEFAULT_DB_PATH, fts5_search, get_article_by_id
from app.pipeline.expand import CAT_APPLIED, CAT_DIRECT, CAT_OUT, CAT_STATUTORY

RRF_K = 60
FTS_TOP_K = 8

# Part III boost for broad civic queries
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

    Exact Article-ID references dominate: 1/rank (1.0, 0.5, 0.33…) far above
    any FTS-only contribution (max ≈ 1/61).
    """
    scores: dict[str, float] = {}

    for rank, art_id in enumerate(exact_ids, start=1):
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / rank

    for rank, (art_id, _bm25) in enumerate(fts_results, start=1):
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / (k + rank)

    for art_id in list(scores.keys()):
        scores[art_id] += _part_iii_boost(art_id, query)

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
    return [(art_id, 0, rrf_score, None) for art_id, rrf_score in ranked]


def _fts_relevance_cutoff(
    fts_results: list[tuple[str, float]],
    max_results: int = 5,
) -> list[tuple[str, float]]:
    """Relevance cutoff for constitutional queries.

    Keeps at most `max_results` top BM25 hits and drops noise-tail matches:
    an FTS hit that only matched generic tokens scores near 0 and its RRF
    contribution (~1/68) is below the Verify noise floor anyway. Here we
    enforce a rank cap so long weak tails never reach the LLM context.
    """
    return fts_results[:max_results]


def retrieve(
    query: str,
    expanded: dict | None = None,
    top_k: int = 5,
    db_path: str = DEFAULT_DB_PATH,
) -> list[tuple[str, int, float, float | None]]:
    """Category-gated retrieval. Returns [(article_id, 0, rrf_score, None)].

    `expanded` is the output of expand.expand_query() and MUST contain
    "category". Legacy callers without a category default to direct.
    """
    exp = expanded or {}
    category = exp.get("category", CAT_DIRECT)
    article_ids: list[str] = list(exp.get("article_ids") or [])
    expanded_query: str = exp.get("expanded_query") or query

    # ── out_of_domain: NO retrieval at all ────────────────────────────
    if category == CAT_OUT:
        return []

    # ── statutory: exact Article-ID lookup ONLY (no noisy FTS) ───────
    if category == CAT_STATUTORY:
        exact_ids = [
            aid for aid in article_ids
            if get_article_by_id(aid, db_path=db_path) is not None
        ]
        if not exact_ids:
            return []
        # Statutory context articles are rare and deliberate — give each
        # a strong score so Verify keeps them.
        return [(aid, 0, 1.0 / (i + 1), None) for i, aid in enumerate(exact_ids)][:top_k]

    # ── direct / applied: exact + FTS5 with relevance gating ─────────
    exact_ids = [
        aid for aid in article_ids
        if get_article_by_id(aid, db_path=db_path) is not None
    ]
    if article_ids and not exact_ids:
        # User explicitly named Articles that don't exist
        return []

    fts_raw = fts5_search(query, top_k=FTS_TOP_K, db_path=db_path)
    fts_expanded = fts5_search(expanded_query, top_k=FTS_TOP_K, db_path=db_path) \
        if expanded_query != query else []

    # RRF-merge both FTS lists
    fts_fused: dict[str, float] = {}
    for lst in (fts_raw, fts_expanded):
        for rank, (aid, _bm25) in enumerate(lst, start=1):
            fts_fused[aid] = fts_fused.get(aid, 0.0) + 1.0 / (RRF_K + rank)
    fts_results = [
        (aid, score) for aid, score in
        sorted(fts_fused.items(), key=lambda x: x[1], reverse=True)
    ]

    # Relevance cutoff: cap the FTS tail so noise never reaches Verify
    fts_results = _fts_relevance_cutoff(fts_results, max_results=5)

    # Filter omitted/repealed articles unless explicitly named in the query
    mentions_omitted = bool(re.search(r"\b(omitted|repealed)\b", query, re.IGNORECASE))
    if not mentions_omitted:
        filtered_fts = []
        for aid, score in fts_results:
            if aid in exact_ids:
                filtered_fts.append((aid, score))
                continue
            art = get_article_by_id(aid, db_path=db_path)
            if art and not art.get("is_omitted"):
                filtered_fts.append((aid, score))
        fts_results = filtered_fts

    # Broad "fundamental rights" queries stay strictly within Part III (12–35)
    is_broad_fr = bool(re.search(r"\bfundamental\s+rights?\b", query, re.IGNORECASE)) and not exact_ids
    if is_broad_fr:
        part_iii_fts = [(aid, score) for aid, score in fts_results if aid in PART_III_IDS]
        if part_iii_fts:
            fts_results = part_iii_fts

    if not exact_ids and not fts_results:
        return []

    return rrf_fuse(exact_ids, fts_results, query=query, top_k=top_k)
