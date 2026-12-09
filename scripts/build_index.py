"""Standalone local index builder — run ONCE on your machine, then commit
the produced db/ folder so Render deploys it pre-built.

Pipeline (all local, no embeddings, no vector store):
  1. PDF → cleaned text → parsed Articles → SQLite (constitution.db + FTS5)
  2. Articles → clause-aware chunks (db/chunks.json, used by evaluation)

Usage (from project root):
  python scripts/build_index.py
"""

import importlib.util
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def main() -> None:
    pdf_path = PROJECT_ROOT / "data" / "constitution.pdf"
    if not pdf_path.exists():
        print(f"ERROR: {pdf_path} not found.")
        sys.exit(1)

    ingest = _load_module("ingest", PROJECT_ROOT / "scripts" / "ingest.py")
    chunking = _load_module("chunking", PROJECT_ROOT / "scripts" / "chunking.py")

    print("[1/2] Ingesting PDF → SQLite…")
    raw = ingest.extract_pdf_text(str(pdf_path))
    cleaned = ingest.clean_text(raw)
    articles = ingest.parse_articles(cleaned)
    db_path = str(PROJECT_ROOT / "db" / "constitution.db")
    n = ingest.insert_articles(db_path, articles, rebuild=True)
    print(f"      Ingested {n} articles into {db_path}")

    print("[2/2] Chunking articles → db/chunks.json…")
    m = chunking.run_chunking(
        db_path=db_path,
        output_path=str(PROJECT_ROOT / "db" / "chunks.json"),
    )
    print(f"      Wrote {m} chunks")

    with sqlite3.connect(db_path) as conn:
        (count,) = conn.execute("SELECT COUNT(*) FROM articles").fetchone()
    print(f"\nDone. SQLite articles: {count}, chunks: {m}")
    print("Commit db/ and push so Render deploys the pre-built index.")


if __name__ == "__main__":
    main()
