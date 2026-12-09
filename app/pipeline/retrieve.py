"""Hybrid retrieval (Exact ID + FTS5 + Vector) with RRF fusion and Part III boosting.

Design principles (fixed after deployed-app failure chain):
- Recall-first: retrieval NEVER filters by similarity cutoff. All three paths
  (exact, FTS5, vector) always return candidates; Step 5 (Verify) and the
  abstention decision in the pipeline handle relevance filtering.
- FTS5 joins keywords with OR so natural-language queries match constitutional
  phrasing ("freedom of speech" → Article 19).
- No intent-based metadata WHERE clauses — a 'situation' classification must
  never restrict the candidate pool to the exclusion of Part III.
"""

import os
import re
from typing import Callable

from app.db.chroma_client import DEFAULT_CHROMA_PATH, vector_search
from app.db.sqlite_client import DEFAULT_DB_PATH, fts5_search, get_article_by_id

ARTICLE_ID_RE = re.compile(r"\b(?:Article|Art\.?)\s*(\d+[A-Z]*)\b", re.IGNORECASE)
RRF_K = 60

# Note: the abstention threshold is no longer used as a hard cutoff inside
# retrieval. It is only consulted by the pipeline as a last-resort signal when
# ALL retrieval paths return empty. Kept for backwards compatibility.
DEFAULT_ABSTENTION_THRESHOLD = float(os.getenv("ABSTENTION_THRESHOLD", "0.55"))

# Recall sizes per path — deliberately generous. Verify + ranking handle precision.
FTS_TOP_K = 10
VECTOR_TOP_K = 8

# Part III spans Articles 12–35 (Fundamental Rights).
# Broad civic queries ("equality", "freedom", "rights") should surface these first.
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


def extract_article_ids(query: str) -> list[str]:
    """Extract Article IDs such as '21', '21A' from 'Article 21' or 'Art. 21A'."""
    seen: set[str] = set()
    ids: list[str] = []
    for match in ARTICLE_ID_RE.finditer(query):
        art_id = match.group(1).upper()
        if art_id not in seen:
            seen.add(art_id)
            ids.append(art_id)
    return ids


def _part_iii_boost(art_id: str, query: str, boost: float = 0.25) -> float:
    """Additive RRF score boost for Part III articles on civic/rights queries."""
    if art_id in PART_III_IDS and PART_III_BOOST_KEYWORDS.search(query):
        return boost
    return 0.0


def rrf_fuse(
    exact_ids: list[str],
    fts_results: list[tuple[str, float]],
    vector_results: list[tuple[str, int, float]],
    query: str = "",
    top_k: int = 5,
    k: int = RRF_K,
) -> list[tuple[str, int, float, float | None]]:
    """Fuse ranked lists with Reciprocal Rank Fusion + Part III boost."""
    scores: dict[str, float] = {}
    best_chunk: dict[str, int] = {}
    best_dist: dict[str, float | None] = {}

    for rank, art_id in enumerate(exact_ids, start=1):
        # Exact Article-ID references dominate: the user explicitly named
        # these Articles, so they must outrank any FTS/vector-only match.
        # 1/rank (k=1) yields 1.0, 0.5, 0.33… — far above fused RRF scores
        # (max ~3/61 ≈ 0.05), guaranteeing exact hits sort first.
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / rank
        best_chunk.setdefault(art_id, 0)
        best_dist.setdefault(art_id, None)

    for rank, (art_id, _bm25) in enumerate(fts_results, start=1):
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / (k + rank)
        best_chunk.setdefault(art_id, 0)
        best_dist.setdefault(art_id, None)

    for rank, (art_id, chunk_idx, dist) in enumerate(vector_results, start=1):
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / (k + rank)
        if art_id not in best_chunk:
            best_chunk[art_id] = chunk_idx
        if art_id not in best_dist or best_dist[art_id] is None:
            best_dist[art_id] = dist
        else:
            best_dist[art_id] = min(best_dist[art_id], dist)  # type: ignore[arg-type]

    for art_id in list(scores.keys()):
        scores[art_id] += _part_iii_boost(art_id, query)

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:top_k]
    return [
        (art_id, best_chunk[art_id], rrf_score, best_dist[art_id])
        for art_id, rrf_score in ranked
    ]


def retrieve(
    query: str,
    embed_fn: Callable[[str], list[float]] | None = None,
    top_k: int = 5,
    db_path: str = DEFAULT_DB_PATH,
    chroma_path: str = DEFAULT_CHROMA_PATH,
    abstention_threshold: float | None = None,  # kept for API compat, unused as cutoff
) -> list[tuple[str, int, float, float | None]]:
    """Run hybrid retrieval and return [(article_id, chunk_index, rrf_score, cosine_distance)].

    Recall-first: we never zero out results due to a similarity cutoff. The
    vector path always returns the top VECTOR_TOP_K candidates regardless of
    distance; FTS5 uses OR-joined keywords; exact Article IDs short-circuit
    only when the user explicitly referenced a nonexistent Article.
    """
    # ── Path 1: exact Article-ID lookup ──────────────────────────────
    candidate_ids = extract_article_ids(query)
    exact_ids = [
        art_id for art_id in candidate_ids
        if get_article_by_id(art_id, db_path=db_path) is not None
    ]
    # User explicitly named Article(s) that don't exist — that's a real miss
    if candidate_ids and not exact_ids:
        return []

    # ── Path 2: FTS5 keyword search (OR-joined tokens) ───────────────
    fts_results = fts5_search(query, top_k=FTS_TOP_K, db_path=db_path)

    # ── Path 3: vector semantic search (no cutoff, always top-k) ────
    vector_results: list[tuple[str, int, float]] = []
    if embed_fn is not None:
        try:
            query_emb = embed_fn(query)
            vector_results = vector_search(
                query_emb, top_k=VECTOR_TOP_K, persist_dir=chroma_path
            )
        except Exception:
            # Embedding failure must not kill the whole retrieval step —
            # exact + FTS5 results can still proceed.
            vector_results = []

    # Fallback: if embedding unavailable, still fuse whatever we have.
    # If ALL paths empty → genuinely nothing in the index (abstain upstream).
    return rrf_fuse(exact_ids, fts_results, vector_results, query=query, top_k=top_k)
