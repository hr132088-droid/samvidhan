"""FastAPI application for Samvidhan Saathi."""

import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MALLOC_ARENA_MAX", "2")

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

    # Merge pending clarification context into the query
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
