"""FastAPI application for Samvidhan Saathi."""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MALLOC_ARENA_MAX", "2")

from contextlib import asynccontextmanager
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from app.pipeline import DISCLAIMER, run_pipeline
from app.pipeline.explain import FALLBACK_EXPLANATION
from app.pipeline.guard import validate_query
from app.db.sqlite_client import DEFAULT_DB_PATH, count_articles
from app.db.chroma_client import DEFAULT_CHROMA_PATH, count_chunks

# ── Project-root-aware paths ────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = PROJECT_ROOT / "static"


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


# ── Startup: verify / seed the indexes ────────────────────────────────
def _seed_indexes_if_empty() -> dict[str, Any]:
    """Check both stores; if SQLite is empty, attempt one-shot ingest+embed.

    Returns a status dict used by /health and logged at startup.
    """
    sqlite_count = count_articles()
    chroma_count = count_chunks()

    seeded = False
    error: str | None = None

    if sqlite_count == 0:
        try:
            import subprocess, sys
            ingest_script = PROJECT_ROOT / "scripts" / "ingest.py"
            if ingest_script.exists():
                result = subprocess.run(
                    [sys.executable, str(ingest_script), "--rebuild", "--skip-embeddings"],
                    cwd=str(PROJECT_ROOT),
                    capture_output=True,
                    text=True,
                    timeout=300,
                )
                if result.returncode == 0:
                    sqlite_count = count_articles()
                    seeded = True
                else:
                    error = f"ingest failed: {result.stderr[-200:]}"
        except Exception as exc:
            error = f"ingest exception: {exc}"

    if chroma_count == 0 and sqlite_count > 0:
        try:
            import json
            from app.db.chroma_client import (
                get_chroma_client, reset_collection, upsert_chunks,
            )
            chunks_file = PROJECT_ROOT / "db" / "chunks.json"
            if chunks_file.exists():
                chunks = [
                    json.loads(l)
                    for l in chunks_file.read_text(encoding="utf-8").splitlines()
                    if l.strip()
                ]
                model = _get_embedder()
                docs = [c["body"] or " " for c in chunks]
                embeddings = [v.tolist() for v in model.embed(docs)]
                ids = [
                    c["article_id"] if c["chunk_index"] == 0
                    else f"{c['article_id']}_c{c['chunk_index']}"
                    for c in chunks
                ]
                metas = [
                    {
                        "article_id":  c["article_id"],
                        "article_num": c["article_num"],
                        "part_num":    c["part_num"],
                        "part_name":   c["part_name"],
                        "title":       c["title"] or "",
                        "chunk_index": c["chunk_index"],
                    }
                    for c in chunks
                ]
                col = reset_collection(get_chroma_client())
                upsert_chunks(col, ids, docs, embeddings, metas)
                chroma_count = count_chunks()
                seeded = True
        except Exception as exc:
            error = f"embed exception: {exc}"

    return {
        "sqlite_articles": sqlite_count,
        "chroma_chunks": chroma_count,
        "sqlite_path": DEFAULT_DB_PATH,
        "chroma_path": DEFAULT_CHROMA_PATH,
        "seeded_this_boot": seeded,
        "seed_error": error,
    }


_STARTUP_STATUS: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Verify (or seed) both indexes at startup; log exact counts."""
    global _STARTUP_STATUS
    _STARTUP_STATUS = _seed_indexes_if_empty()
    print(f"[startup] index status: {_STARTUP_STATUS}")
    yield


app = FastAPI(title="Samvidhan Saathi", version="1.1.0", lifespan=lifespan)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def _map_steps(events: list[dict[str, Any]]) -> list[dict[str, str]]:
    order = ["guard", "understand", "clarify", "retrieve", "verify", "explain"]
    display = {
        "guard": "Guard",
        "understand": "Understand",
        "clarify": "Clarify",
        "retrieve": "Retrieve",
        "verify": "Verify",
        "explain": "Explain",
    }
    by_name: dict[str, dict[str, str]] = {}
    for ev in events:
        name = ev["step"].lower()
        status = (
            "stopped" if ev["status"] == "error"
            else ("done" if ev["status"] == "done" else "running")
        )
        by_name[name] = {
            "name": display.get(name, name.capitalize()),
            "status": status,
            "summary": ev.get("detail") or ("Completed." if status == "done" else "Stopped."),
        }
    return [
        by_name.get(name, {
            "name": display.get(name, name.capitalize()),
            "status": "skipped",
            "summary": "Not run.",
        })
        for name in order
    ]


@app.get("/health")
def health() -> dict[str, Any]:
    """Rich health check: reports exact row/document counts for both indexes."""
    live = {
        "status": "ok",
        "sqlite_articles": count_articles(),
        "chroma_chunks": count_chunks(),
        "startup": _STARTUP_STATUS,
    }
    if live["sqlite_articles"] == 0:
        live["status"] = "degraded"
    return live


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
            "message": (
                result.get("message")
                or "Not enough evidence in the Constitution to answer this question."
            ),
            "disclaimer": result.get("disclaimer", DISCLAIMER),
            "part_iii_note": None,
            "articles": [],
            "steps": steps,
        }

    articles = []
    for card in result.get("cards", []):
        src = card.get("source", {})
        expl = card.get("explanation")
        articles.append({
            "article_no": card["article_id"],
            "title": src.get("title") or src.get("article_num", ""),
            "quote": card["quote"],
            "explanation": None if expl == FALLBACK_EXPLANATION else expl,
            "part": f"Part {src.get('part_num', '')} — {src.get('part_name', '')}".strip(" —"),
            "source": "Constitution of India (SQLite)",
            "as_on": "2026-01-01",
        })

    return {
        "type": "answer",
        "message": f"Found {len(articles)} relevant provision(s) in the Constitution of India.",
        "disclaimer": result.get("disclaimer", DISCLAIMER),
        "part_iii_note": result.get("part_iii_note"),
        "articles": articles,
        "steps": steps,
    }
