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

# Article header regex — matches the article NUMBER only.
# The title and ".-" delimiter are extracted from the body block during parse_articles()
# because titles frequently span 2-3 lines with blank lines between them.
#
# Group 1: "Article 21." / "Article 21A."  — standard "Article N." prefix
# Group 2: "21."  or "21A."               — number-first (most articles in this PDF)
#
# We deliberately do NOT try to capture the title here.
# A number-first line is identified by the pattern: digit(s)+optional-letters + "."
# at the start of a line, followed by a space and an uppercase letter (start of title).
# This prevents matching clause references like "(1)" or footnote numbers.
ARTICLE_START_RE = re.compile(
    r"^(?:"
    r"Article\s+(\d+[A-Z]*)\.\s*"       # Group 1: "Article 21."
    r"|(\d+[A-Z]{0,3})\.\s+(?=[A-Z\[])" # Group 2: "21. T..." (uppercase or "[" follows)
    r")",
    re.MULTILINE,
)

FOOTNOTE_LINE_RE = re.compile(
    r"^\s*\d+\.?\s+(?:Subs\.|Ins\.|Omitted|Added|Rep\.|See|Now|The|Cl\.|Sub-clause|Proviso).*$",
    re.MULTILINE,
)

# Amendment annotation lines like "1. Art. 38 renumbered as cl. (1) by the Constitution..."
AMENDMENT_ANNOTATION_RE = re.compile(
    r"^\s*\d+\.\s+(?:Art\.|Article)\s+\d+.*?(?:Amendment|Act)\b.*$",
    re.MULTILINE | re.IGNORECASE,
)


def extract_pdf_text(pdf_path: str) -> str:
    """Extract raw text from the Constitution PDF using pdfminer.six."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF not found at: {pdf_path}")
    return extract_text(str(path))


def clean_text(raw_text: str) -> str:
    """Normalise Unicode, strip headers/footers/footnotes, fix PDF hyphenation."""
    text = raw_text

    # Normalise Unicode
    replacements = {
        "\u201c": '"', "\u201d": '"',
        "\u2018": "'", "\u2019": "'",
        "\u2014": "-", "\u2013": "-",
        "\u00a0": " ", "\x0c": "\n",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)

    # Fix mid-word PDF line-wrap hyphenation: "Vice-\nPresident" → "Vice-President"
    text = re.sub(r"-\n(\S)", r"-\1", text)

    # Remove inline footnote markers with their bracket content: 1[text] → text
    text = re.sub(r"\d+\[([^\]]*)\]", r"\1", text)

    # Strip amendment annotation lines
    text = AMENDMENT_ANNOTATION_RE.sub("", text)

    # Strip running page headers
    text = re.sub(
        r"^\s*PART\s+[IVXLCDM]+[A-Z]?\s*[-—]\s*[A-Z\s]+\s*$",
        "", text, flags=re.MULTILINE,
    )
    text = re.sub(
        r"^\s*THE\s+CONSTITUTION\s+OF\s+INDIA\s*$",
        "", text, flags=re.MULTILINE,
    )

    # Strip footnote lines
    text = FOOTNOTE_LINE_RE.sub("", text)

    # Strip standalone page numbers
    text = re.sub(r"^\s*\d{1,3}\s*$", "", text, flags=re.MULTILINE)

    # Collapse whitespace
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _slice_body_region(text: str) -> str:
    """Trim to the constitutional body — from PART I to the First Schedule."""
    matches = list(re.finditer(r"^PART\s+I\b", text, flags=re.MULTILINE))
    if len(matches) >= 2:
        text = text[matches[1].start():]
    elif len(matches) == 1:
        text = text[matches[0].start():]

    sched = re.search(r"^FIRST\s+SCHEDULE\b", text, flags=re.MULTILINE)
    if sched:
        text = text[: sched.start()]
    return text


def parse_articles(cleaned_text: str) -> list[dict[str, Any]]:
    """Parse cleaned Constitution text into structured Article dicts."""
    text = _slice_body_region(cleaned_text)

    # Collect Part headers with their offsets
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

        # Determine article_id and title from which group matched
        if m.group(1):
            # "Article 21. ..." — title is first non-clause line of body
            article_id = m.group(1).strip()
            lines = [ln.strip() for ln in raw_block.splitlines() if ln.strip()]
            if lines and not lines[0].startswith("(") and not lines[0].startswith("[") and len(lines) > 1:
                title: str | None = lines[0].rstrip(".")
                body = "\n".join(lines[1:]).strip()
            else:
                title = None
                body = raw_block
        elif m.group(2):
            # "21. Title (possibly multiline).-Body"
            # The match stops right after "21. " — the rest of the header + body is in raw_block.
            # Find the ".-" delimiter that ends the title.
            article_id = m.group(2).strip()
            delim = raw_block.find(".-")
            if delim != -1:
                raw_title = raw_block[:delim]
                # Collapse whitespace/newlines in the title
                title = " ".join(raw_title.split()).rstrip("-. ")
                body = raw_block[delim + 2:].strip()
            else:
                # No ".-" found — treat entire block as body
                title = None
                body = raw_block
        else:
            continue

        # Skip clearly non-Article numbers (schedule/appendix artefacts)
        try:
            numeric_part = int(re.match(r"\d+", article_id).group())  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            continue
        if numeric_part > 395:
            continue

        if article_id in seen_ids:
            continue
        seen_ids.add(article_id)

        part_num, part_name = get_part_for_pos(m.start())
        is_omitted = 1 if (not body or "Omitted" in body[:80] or body.strip() == "[Omitted.]") else 0
        if is_omitted and not body:
            body = "[Omitted.]"

        articles.append({
            "article_id": article_id,
            "article_num": f"Article {article_id}",
            "part_num": part_num,
            "part_name": part_name,
            "title": title,
            "body": body,
            "is_omitted": is_omitted,
            "created_at": now_iso,
        })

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
    parser.add_argument("--pdf-path", default=DEFAULT_PDF_PATH)
    parser.add_argument("--db-path", default=DEFAULT_DB_PATH)
    parser.add_argument("--chroma-path", default="chroma_store")
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--skip-embeddings", action="store_true")
    args = parser.parse_args()

    print("Extracting PDF text…")
    raw_text = extract_pdf_text(args.pdf_path)
    cleaned = clean_text(raw_text)
    articles = parse_articles(cleaned)
    count = insert_articles(args.db_path, articles, rebuild=args.rebuild)
    print(f"Ingested {count} articles into {args.db_path}")

    # Use importlib so this works whether run as "python scripts/ingest.py"
    # or "python -m scripts.ingest" — avoids ModuleNotFoundError on scripts.chunking
    import importlib.util, os
    _spec = importlib.util.spec_from_file_location(
        "chunking",
        os.path.join(os.path.dirname(__file__), "chunking.py"),
    )
    _chunking = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
    _spec.loader.exec_module(_chunking)                  # type: ignore[union-attr]
    chunk_count = _chunking.run_chunking(db_path=args.db_path)
    print(f"Wrote {chunk_count} chunks to db/chunks.json")

    if not args.skip_embeddings:
        import json
        from fastembed import TextEmbedding
        from app.db.chroma_client import get_chroma_client, reset_collection, upsert_chunks

        chunks = [
            json.loads(line)
            for line in Path("db/chunks.json").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        print(f"Generating embeddings for {len(chunks)} chunks…")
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
