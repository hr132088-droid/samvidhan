"""Offline PDF ingestion and cleaning script for Samvidhan Saathi."""

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import sqlite3
from typing import Any

from pdfminer.high_level import extract_text

DEFAULT_PDF_PATH = "data/constitution.pdf"
DEFAULT_DB_PATH = "db/constitution.db"
DEFAULT_SCHEMA_PATH = "scripts/schema.sql"

PART_HEADER_RE = re.compile(
    r"^PART\s+([IVXLCDM]+[A-Z]?)\s*(?:\n|\s*[-—]\s*)([A-Z][A-Z\s,;()-]+)?$",
    re.MULTILINE,
)

# Matches either "Article 21. ..." or "21. Title.-..." (from constitution.pdf)
ARTICLE_START_RE = re.compile(
    r"^(?:Article\s+(\d+[A-Z]*)\.\s*|(\d+[A-Z]*)\.\s+([^\n]+?)\.-)",
    re.MULTILINE,
)

FOOTNOTE_LINE_RE = re.compile(
    r"^\s*\d+\.?\s+(?:Subs\.|Ins\.|Omitted|Added|Rep\.|See|Now|The|Cl\.|Sub-clause|Proviso).*$",
    re.MULTILINE,
)


def extract_pdf_text(pdf_path: str) -> str:
    """Extract raw text from the Constitution PDF using pdfminer.six."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found at: {pdf_path}")
    return extract_text(str(path))


def clean_text(raw_text: str) -> str:
    """Normalise Unicode, strip page headers/footers, footnotes, and extra whitespace."""
    text = raw_text
    # Normalise Unicode characters (T-01-03, T-01-04, T-01-05)
    replacements = {
        "\u201c": '"',
        "\u201d": '"',
        "\u2018": "'",
        "\u2019": "'",
        "\u2014": "-",
        "\u2013": "-",
        "\u00a0": " ",
        "\x0c": "\n",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)

    # Remove inline footnote markers like 1[text] -> text
    text = re.sub(r"\b\d+\[", "", text)
    text = text.replace("]", "")

    # Strip running page headers like "PART III - FUNDAMENTAL RIGHTS" or "THE CONSTITUTION OF INDIA"
    text = re.sub(
        r"^\s*PART\s+[IVXLCDM]+[A-Z]?\s*-\s*[A-Z\s]+\s*$",
        "",
        text,
        flags=re.MULTILINE,
    )
    text = re.sub(r"^\s*THE\s+CONSTITUTION\s+OF\s+INDIA\s*$", "", text, flags=re.MULTILINE)

    # Strip footnote lines (T-01-02)
    text = FOOTNOTE_LINE_RE.sub("", text)

    # Strip standalone page numbers
    text = re.sub(r"^\s*\d{1,3}\s*$", "", text, flags=re.MULTILINE)

    # Collapse multiple spaces and excessive blank lines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _slice_body_region(text: str) -> str:
    """If the text contains a Table of Contents before PART I, start from PART I."""
    matches = list(re.finditer(r"^PART\s+I\b", text, flags=re.MULTILINE))
    if len(matches) >= 2:
        # First occurrence is TOC, second is actual body
        text = text[matches[1].start() :]
    elif len(matches) == 1:
        text = text[matches[0].start() :]

    sched = re.search(r"^FIRST\s+SCHEDULE\b", text, flags=re.MULTILINE)
    if sched:
        text = text[: sched.start()]
    return text


def parse_articles(cleaned_text: str) -> list[dict[str, Any]]:
    """Parse cleaned Constitution text into structured Article dicts."""
    text = _slice_body_region(cleaned_text)

    # Collect Part headers with their character offsets
    part_positions: list[tuple[int, str, str]] = []
    for m in PART_HEADER_RE.finditer(text):
        p_num = m.group(1).strip()
        p_name = (m.group(2) or "").strip().title()
        part_positions.append((m.start(), p_num, p_name))

    def get_part_for_pos(pos: int) -> tuple[str, str]:
        current = ("I", "The Union And Its Territory")
        for p_pos, p_num, p_name in part_positions:
            if p_pos <= pos:
                current = (p_num, p_name or current[1])
            else:
                break
        return current

    matches = list(ARTICLE_START_RE.finditer(text))
    articles: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    now_iso = datetime.now(timezone.utc).isoformat()

    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        raw_block = text[start:end].strip()

        if m.group(1):
            # Matched "Article 21. ..."
            article_id = m.group(1).strip()
            lines = [ln.strip() for ln in raw_block.splitlines() if ln.strip()]
            if lines and not lines[0].startswith("(") and not lines[0].startswith("[") and len(lines) > 1:
                title: str | None = lines[0].rstrip(".")
                body = "\n".join(lines[1:]).strip()
            else:
                title = None
                body = raw_block
        else:
            # Matched "21. Title.-Body"
            article_id = m.group(2).strip()
            title = m.group(3).strip().rstrip(".")
            body = raw_block

        if article_id in seen_ids:
            continue
        seen_ids.add(article_id)

        part_num, part_name = get_part_for_pos(m.start())
        is_omitted = 1 if (not body or "Omitted" in body[:80] or body.strip() == "[Omitted.]") else 0
        if is_omitted and not body:
            body = "[Omitted.]"

        articles.append(
            {
                "article_id": article_id,
                "article_num": f"Article {article_id}",
                "part_num": part_num,
                "part_name": part_name,
                "title": title,
                "body": body,
                "is_omitted": is_omitted,
                "created_at": now_iso,
            }
        )

    return articles


def init_db(db_path: str, schema_path: str = DEFAULT_SCHEMA_PATH) -> None:
    """Initialise SQLite database using schema.sql."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    schema_sql = Path(schema_path).read_text(encoding="utf-8")
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)


def insert_articles(db_path: str, articles: list[dict[str, Any]], rebuild: bool = False) -> int:
    """Insert parsed Articles into SQLite."""
    if rebuild and Path(db_path).exists():
        Path(db_path).unlink()
    init_db(db_path)

    with sqlite3.connect(db_path) as conn:
        if not rebuild:
            conn.execute("DELETE FROM articles")
        conn.executemany(
            """
            INSERT OR REPLACE INTO articles
            (article_id, article_num, part_num, part_name, title, body, is_omitted, created_at)
            VALUES (:article_id, :article_num, :part_num, :part_name, :title, :body, :is_omitted, :created_at)
            """,
            articles,
        )
        conn.commit()
    return len(articles)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest Constitution PDF into SQLite.")
    parser.add_argument("--pdf-path", default=DEFAULT_PDF_PATH, help="Path to constitution.pdf")
    parser.add_argument("--db-path", default=DEFAULT_DB_PATH, help="Path to SQLite DB")
    parser.add_argument("--chroma-path", default="chroma_store", help="Path to ChromaDB store")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild database from scratch")
    parser.add_argument("--skip-embeddings", action="store_true", help="Skip FastEmbed + ChromaDB indexing")
    args = parser.parse_args()

    raw_text = extract_pdf_text(args.pdf_path)
    cleaned = clean_text(raw_text)
    articles = parse_articles(cleaned)
    count = insert_articles(args.db_path, articles, rebuild=args.rebuild)
    print(f"Ingested {count} articles into {args.db_path}")

    from scripts.chunking import run_chunking

    chunk_count = run_chunking(db_path=args.db_path)
    print(f"Wrote {chunk_count} chunks to db/chunks.json")

    if not args.skip_embeddings:
        import json
        from fastembed import TextEmbedding
        from app.db.chroma_client import get_chroma_client, reset_collection, upsert_chunks

        chunks = [json.loads(line) for line in Path("db/chunks.json").read_text(encoding="utf-8").splitlines() if line.strip()]
        model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        docs = [c["body"] or " " for c in chunks]
        embeddings = [vec.tolist() for vec in model.embed(docs)]
        ids = [
            c["article_id"] if c["chunk_index"] == 0 else f"{c['article_id']}_c{c['chunk_index']}"
            for c in chunks
        ]
        metadatas = [
            {
                "article_id": c["article_id"],
                "article_num": c["article_num"],
                "part_num": c["part_num"],
                "part_name": c["part_name"],
                "title": c["title"] or "",
                "chunk_index": c["chunk_index"],
            }
            for c in chunks
        ]
        client = get_chroma_client(args.chroma_path)
        collection = reset_collection(client)
        indexed = upsert_chunks(collection, ids, docs, embeddings, metadatas)
        print(f"Indexed {indexed} chunks into ChromaDB at {args.chroma_path}")


if __name__ == "__main__":
    main()
