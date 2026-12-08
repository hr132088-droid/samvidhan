"""Hybrid retrieval (Exact ID + FTS5 + Vector) with RRF fusion (Phase 4)."""

import os
import re
from typing import Callable

from app.db.chroma_client import DEFAULT_CHROMA_PATH, vector_search
from app.db.sqlite_client import DEFAULT_DB_PATH, fts5_search, get_article_by_id

ARTICLE_ID_RE = re.compile(r"\b(?:Article|Art\.?)\s*(\d+[A-Z]*)\b", re.IGNORECASE)
RRF_K = 60
DEFAULT_ABSTENTION_THRESHOLD = float(os.getenv("ABSTENTION_THRESHOLD", "0.55"))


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


def rrf_fuse(
    exact_ids: list[str],
    fts_results: list[tuple[str, float]],
    vector_results: list[tuple[str, int, float]],
    top_k: int = 5,
    k: int = RRF_K,
) -> list[tuple[str, int, float, float | None]]:
    """Fuse ranked lists using Reciprocal Rank Fusion: sum 1/(k + rank)."""
    scores: dict[str, float] = {}
    best_chunk: dict[str, int] = {}
    best_dist: dict[str, float | None] = {}

    for rank, art_id in enumerate(exact_ids, start=1):
        scores[art_id] = scores.get(art_id, 0.0) + 1.0 / (k + rank)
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
    abstention_threshold: float = DEFAULT_ABSTENTION_THRESHOLD,
) -> list[tuple[str, int, float, float | None]]:
    """Run hybrid retrieval and return [(article_id, chunk_index, rrf_score, cosine_distance)]."""
    candidate_ids = extract_article_ids(query)
    exact_ids = [
        art_id for art_id in candidate_ids if get_article_by_id(art_id, db_path=db_path) is not None
    ]
    if candidate_ids and not exact_ids:
        return []

    fts_results = fts5_search(query, top_k=10, db_path=db_path)

    vector_results: list[tuple[str, int, float]] = []
    if embed_fn is not None:
        query_emb = embed_fn(query)
        vector_results = vector_search(query_emb, top_k=10, persist_dir=chroma_path)

    # Abstention check (T-4.8, T-04-08): no exact/FTS match and top vector distance > threshold
    if not exact_ids and not fts_results:
        if not vector_results or vector_results[0][2] > abstention_threshold:
            return []

    return rrf_fuse(exact_ids, fts_results, vector_results, top_k=top_k)
