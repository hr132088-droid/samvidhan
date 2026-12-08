"""FastAPI application for Samvidhan Saathi."""

from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

load_dotenv()
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.pipeline import DISCLAIMER, run_pipeline
from app.pipeline.explain import FALLBACK_EXPLANATION
from app.pipeline.guard import validate_query

app = FastAPI(title="Samvidhan Saathi", version="1.0.0")

STATIC_DIR = Path("static")
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.on_event("startup")
def _ensure_data_ready() -> None:
    if not Path("db/constitution.db").exists() or not Path("chroma_store").exists():
        from scripts.ingest import clean_text, extract_pdf_text, insert_articles, parse_articles
        from scripts.chunking import run_chunking
        import json
        from app.db.chroma_client import get_chroma_client, reset_collection, upsert_chunks

        raw = extract_pdf_text("data/constitution.pdf")
        articles = parse_articles(clean_text(raw))
        insert_articles("db/constitution.db", articles, rebuild=True)
        run_chunking(db_path="db/constitution.db")
        chunks = [
            json.loads(line)
            for line in Path("db/chunks.json").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        model = _get_embedder()
        docs = [c["body"] or " " for c in chunks]
        embs = [v.tolist() for v in model.embed(docs)]
        ids = [c["article_id"] if c["chunk_index"] == 0 else f"{c['article_id']}_c{c['chunk_index']}" for c in chunks]
        metas = [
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
        col = reset_collection(get_chroma_client("chroma_store"))
        upsert_chunks(col, ids, docs, embs, metas)


class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"
    pending_clarification: str | None = None


@lru_cache(maxsize=1)
def _get_embedder():
    from fastembed import TextEmbedding

    return TextEmbedding(model_name="BAAI/bge-small-en-v1.5")


def _embed_query(text: str) -> list[float]:
    model = _get_embedder()
    return list(model.embed([text]))[0].tolist()


def _map_steps(events: list[dict[str, Any]]) -> list[dict[str, str]]:
    order = ["Guard", "Understand", "Clarify", "Retrieve", "Verify", "Explain"]
    by_name: dict[str, dict[str, str]] = {}
    for ev in events:
        name = ev["step"].capitalize()
        status = "stopped" if ev["status"] == "error" else ("done" if ev["status"] == "done" else "skipped")
        by_name[name] = {
            "name": name,
            "status": status,
            "summary": ev.get("detail") or ("Completed." if status == "done" else "Stopped."),
        }
    return [
        by_name.get(name, {"name": name, "status": "skipped", "summary": "Not run."})
        for name in order
    ]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend not found.")
    return FileResponse(str(index_path))


@app.post("/chat")
def chat(req: ChatRequest) -> dict[str, Any]:
    try:
        cleaned_query = validate_query(req.query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    effective_query = (
        f"{req.pending_clarification} {cleaned_query}"
        if req.pending_clarification
        else cleaned_query
    )

    events: list[dict[str, Any]] = []
    result = run_pipeline(
        query=effective_query,
        session_id=req.session_id,
        embed_fn=_embed_query,
        emit_fn=events.append,
    )

    status = result["status"]
    steps = _map_steps(events)

    if status == "refused":
        return {
            "type": "refuse",
            "message": result.get("message") or "Request refused.",
            "disclaimer": result.get("disclaimer", DISCLAIMER),
            "part_iii_note": None,
            "articles": [],
            "steps": steps,
        }

    if status == "clarify":
        return {
            "type": "clarify",
            "message": result.get("question") or "Could you clarify your question?",
            "disclaimer": result.get("disclaimer", DISCLAIMER),
            "part_iii_note": None,
            "articles": [],
            "steps": steps,
        }

    if status == "abstain":
        return {
            "type": "insufficient",
            "message": result.get("message") or "Not enough evidence in the Constitution to answer this question.",
            "disclaimer": result.get("disclaimer", DISCLAIMER),
            "part_iii_note": None,
            "articles": [],
            "steps": steps,
        }

    articles = []
    for card in result.get("cards", []):
        src = card.get("source", {})
        expl = card.get("explanation")
        articles.append(
            {
                "article_no": card["article_id"],
                "title": src.get("title") or src.get("article_num", ""),
                "quote": card["quote"],
                "explanation": None if expl == FALLBACK_EXPLANATION else expl,
                "part": f"Part {src.get('part_num', '')} — {src.get('part_name', '')}".strip(" —"),
                "source": "Constitution of India (SQLite)",
                "as_on": "2026-01-01",
            }
        )

    return {
        "type": "answer",
        "message": f"Found {len(articles)} relevant provision(s) in the Constitution of India.",
        "disclaimer": result.get("disclaimer", DISCLAIMER),
        "part_iii_note": result.get("part_iii_note"),
        "articles": articles,
        "steps": steps,
    }
