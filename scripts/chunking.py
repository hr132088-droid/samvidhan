"""Clause-aware chunking for Constitution Articles (Phase 2)."""

import argparse
import json
from pathlib import Path
import re
import sqlite3
from typing import Any

import tiktoken

DEFAULT_DB_PATH = "db/constitution.db"
DEFAULT_CHUNKS_PATH = "db/chunks.json"
DEFAULT_MAX_TOKENS = 400

CLAUSE_SPLIT_RE = re.compile(r"(?m)(?=^\(\d+\))")
_ENCODING = None
_ENCODING_FAILED = False


def count_tokens(text: str) -> int:
    """Return token count using tiktoken cl100k_base, with offline word-based fallback."""
    global _ENCODING, _ENCODING_FAILED
    if not text:
        return 0
    if _ENCODING is None and not _ENCODING_FAILED:
        try:
            _ENCODING = tiktoken.get_encoding("cl100k_base")
        except Exception:
            _ENCODING_FAILED = True
    if _ENCODING is not None:
        return len(_ENCODING.encode(text))
    return int(len(text.split()) * 1.3)


def split_into_clauses(body: str) -> list[str]:
    """Split an Article body at top-level clause boundaries like (1), (2), etc."""
    parts = [p.strip() for p in CLAUSE_SPLIT_RE.split(body) if p.strip()]
    return parts if parts else [body]


def chunk_article(article: dict[str, Any], max_tokens: int = DEFAULT_MAX_TOKENS) -> list[dict[str, Any]]:
    """Convert one Article row into one or more chunk dicts."""
    body = article["body"] or ""
    base_meta = {
        "article_id": article["article_id"],
        "article_num": article["article_num"],
        "part_num": article["part_num"],
        "part_name": article["part_name"],
        "title": article["title"],
    }

    if count_tokens(body) <= max_tokens:
        return [{**base_meta, "chunk_index": 0, "body": body}]

    clauses = split_into_clauses(body)
    if len(clauses) == 1:
        return [{**base_meta, "chunk_index": 0, "body": clauses[0]}]

    return [
        {**base_meta, "chunk_index": idx, "body": clause}
        for idx, clause in enumerate(clauses, start=1)
    ]


def chunk_articles_from_db(
    db_path: str = DEFAULT_DB_PATH,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> list[dict[str, Any]]:
    """Read all Articles from SQLite and produce chunks."""
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT article_id, article_num, part_num, part_name, title, body FROM articles ORDER BY rowid"
        ).fetchall()

    chunks: list[dict[str, Any]] = []
    for row in rows:
        chunks.extend(chunk_article(dict(row), max_tokens=max_tokens))
    return chunks


def write_chunks_jsonl(chunks: list[dict[str, Any]], output_path: str = DEFAULT_CHUNKS_PATH) -> int:
    """Write chunks as JSON Lines (one JSON object per line)."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    return len(chunks)


def run_chunking(
    db_path: str = DEFAULT_DB_PATH,
    output_path: str = DEFAULT_CHUNKS_PATH,
    max_tokens: int = DEFAULT_MAX_TOKENS,
) -> int:
    """Generate chunks from SQLite and write them to output_path."""
    chunks = chunk_articles_from_db(db_path=db_path, max_tokens=max_tokens)
    return write_chunks_jsonl(chunks, output_path=output_path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Chunk Constitution Articles into db/chunks.json.")
    parser.add_argument("--db-path", default=DEFAULT_DB_PATH, help="Path to SQLite DB")
    parser.add_argument("--output-path", default=DEFAULT_CHUNKS_PATH, help="Path to chunks.json")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS, help="Max tokens per chunk")
    args = parser.parse_args()

    count = run_chunking(args.db_path, args.output_path, args.max_tokens)
    print(f"Wrote {count} chunks to {args.output_path}")


if __name__ == "__main__":
    main()
