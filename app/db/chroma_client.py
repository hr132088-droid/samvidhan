"""ChromaDB persistent client wrapper for Samvidhan Saathi."""

from pathlib import Path
from typing import Any

import chromadb

DEFAULT_CHROMA_PATH = "chroma_store"
COLLECTION_NAME = "constitution"


def get_chroma_client(persist_dir: str = DEFAULT_CHROMA_PATH) -> chromadb.PersistentClient:
    """Initialise a local persistent ChromaDB client."""
    Path(persist_dir).mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=persist_dir)


def get_or_create_collection(
    client: chromadb.PersistentClient,
    name: str = COLLECTION_NAME,
) -> chromadb.Collection:
    """Get or create the constitution collection with cosine distance."""
    return client.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )


def reset_collection(
    client: chromadb.PersistentClient,
    name: str = COLLECTION_NAME,
) -> chromadb.Collection:
    """Delete existing collection if present and recreate it."""
    try:
        client.delete_collection(name=name)
    except Exception:
        pass
    return get_or_create_collection(client, name=name)


def upsert_chunks(
    collection: chromadb.Collection,
    ids: list[str],
    documents: list[str],
    embeddings: list[list[float]],
    metadatas: list[dict[str, Any]],
    batch_size: int = 128,
) -> int:
    """Batch-upsert chunk embeddings and metadata into ChromaDB."""
    total = len(ids)
    for start in range(0, total, batch_size):
        end = start + batch_size
        collection.upsert(
            ids=ids[start:end],
            documents=documents[start:end],
            embeddings=embeddings[start:end],
            metadatas=metadatas[start:end],
        )
    return total


def vector_search(
    query_embedding: list[float],
    top_k: int = 10,
    persist_dir: str = DEFAULT_CHROMA_PATH,
    collection_name: str = COLLECTION_NAME,
) -> list[tuple[str, int, float]]:
    """Query ChromaDB and return (article_id, chunk_index, cosine_distance) tuples."""
    try:
        client = get_chroma_client(persist_dir)
        collection = get_or_create_collection(client, name=collection_name)
        res = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["metadatas", "distances"],
        )
        metadatas = (res.get("metadatas") or [[]])[0]
        distances = (res.get("distances") or [[]])[0]
        results: list[tuple[str, int, float]] = []
        for meta, dist in zip(metadatas, distances):
            if not meta:
                continue
            results.append((str(meta["article_id"]), int(meta.get("chunk_index", 0)), float(dist)))
        return results
    except Exception:
        return []
