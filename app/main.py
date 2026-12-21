"""FastAPI application for Samvidhan Saathi (512MB-deployment friendly).

Memory strategy:
- NO vector store, NO embedding model (ChromaDB / fastembed / onnxruntime all
  removed). Retrieval is SQLite FTS5 + exact Article IDs, with Groq query
  expansion supplying constitutional keywords.
- The SQLite database is pre-built locally (scripts/build_index.py →
  scripts/ingest.py) and committed with the repo. The lifespan handler only
  verifies the DB connection and runs gc.collect() — no startup ingestion.
"""

import gc
import io
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MALLOC_ARENA_MAX", "2")

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from app.pipeline import DISCLAIMER, run_pipeline
from app.pipeline.agent import run_agent
from app.pipeline.explain import FALLBACK_BY_LANG, FALLBACK_EXPLANATION
from app.pipeline.guard import CASE_NOTE_BY_LANG, OUT_OF_SCOPE_BY_LANG, is_landmark_case, validate_query
from app.pipeline.understand import resolve_followup_query
from app.db.sqlite_client import DEFAULT_DB_PATH, count_articles

# ── Project-root-aware paths ────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = PROJECT_ROOT / "static"


class ChatRequest(BaseModel):
    query: str
    session_id: str = "default"
    pending_clarification: str | None = None
    lang: str = "en"
    history: list[dict[str, Any]] = []
    depth_mode: str = "layman"


class TTSRequest(BaseModel):
    text: str
    lang: str = "en"


TTS_LANG_MAP = {
    "en": "en",
    "hi": "hi",
    "kn": "kn",
    "ta": "ta",
    "te": "te",
}


# ── Startup: verify the pre-built SQLite index (NO ingestion) ───────────
def _verify_indexes() -> dict[str, Any]:
    """Connect to the pre-built SQLite database and report the row count.

    If the DB is missing/empty this logs a loud error — the deploy is missing
    the committed db/ folder. It never attempts ingestion at runtime.
    """
    n = count_articles()
    status = {"sqlite_articles": n, "sqlite_path": DEFAULT_DB_PATH}
    if n == 0:
        status["error"] = (
            "SQLite index empty at startup. The db/constitution.db file must be "
            "pre-built locally (python scripts/build_index.py) and committed."
        )
        print(f"[startup][ERROR] {status}")
    else:
        print(f"[startup] SQLite OK: {n} articles")
    return status


_STARTUP_STATUS: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Verify the SQLite connection and release interpreter memory."""
    global _STARTUP_STATUS
    _STARTUP_STATUS = _verify_indexes()
    gc.collect()
    yield
    gc.collect()


app = FastAPI(title="Samvidhan Saathi", version="2.0.0", lifespan=lifespan)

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
    """Health check: reports the SQLite article count (no ChromaDB)."""
    n = count_articles()
    return {
        "status": "ok" if n > 0 else "degraded",
        "sqlite_articles": n,
        "sqlite_path": DEFAULT_DB_PATH,
        "startup": _STARTUP_STATUS,
    }


@app.get("/")
def index() -> FileResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Frontend not found.")
    return FileResponse(str(index_path))


@app.post("/api/tts")
def tts(req: TTSRequest) -> StreamingResponse:
    text = (req.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text is required.")
    if len(text) > 1500:
        text = text[:1500]
    gtts_lang = TTS_LANG_MAP.get((req.lang or "en").strip().lower(), "en")
    try:
        from gtts import gTTS

        buf = io.BytesIO()
        gTTS(text=text, lang=gtts_lang).write_to_fp(buf)
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type="audio/mpeg",
            headers={"Cache-Control": "no-store"},
        )
    except Exception as exc:
        print(f"[TTS ERROR] lang={gtts_lang}: {exc}")
        raise HTTPException(status_code=500, detail=f"TTS failed: {exc}") from exc


def _build_top_summary(articles: list[dict[str, Any]], default_msg: str, lang: str = "en") -> str:
    """Return the first real plain-language explanation, or a localized fallback."""
    code = (lang or "en").strip().lower()
    for art in articles:
        expl = (art.get("explanation") or "").strip()
        if expl and expl != FALLBACK_EXPLANATION:
            return expl
    return FALLBACK_BY_LANG.get(code, FALLBACK_EXPLANATION) if articles else default_msg


@app.post("/chat")
def chat(req: ChatRequest) -> dict[str, Any]:
    try:
        cleaned_query = validate_query(req.query)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    recent_history = (req.history or [])[-3:]
    effective_query = (
        f"{req.pending_clarification} {cleaned_query}"
        if req.pending_clarification
        else resolve_followup_query(cleaned_query, recent_history)
    )

    events: list[dict[str, Any]] = []
    result = run_pipeline(
        query=effective_query,
        session_id=req.session_id,
        emit_fn=events.append,
        lang=req.lang,
        depth_mode=req.depth_mode,
    )

    status = result["status"]
    steps = _map_steps(events)

    # Agentic pass: run the agent orchestrator (tool calls + retry loop).
    # Wrapped in try/except so an agent failure never breaks the /chat response.
    try:
        agent_result = run_agent(
            query=effective_query,
            session_id=req.session_id,
            db_path=DEFAULT_DB_PATH,
            emit_fn=events.append,
            lang=req.lang,
        )
        agent_steps = agent_result.get("agent_steps", [])
        if agent_steps:
            result["agent_steps"] = agent_steps
            result["retry_count"] = agent_result.get("retry_count", 0)
    except Exception as exc:  # noqa: BLE001 — degrade gracefully, still return answer
        agent_steps = []
        result["agent_steps"] = []
        events.append({"step": "agent", "status": "error", "detail": str(exc)})
        steps = _map_steps(events)  # re-map so the error step appears in the trace

    if status == "refused":
        code = (req.lang or "en").strip().lower()
        msg = result.get("message") or "Request refused."
        if "only answer questions about the Constitution of India" in msg or "outside the scope" in msg:
            msg = OUT_OF_SCOPE_BY_LANG.get(code, msg)
        return {
            "type": "refuse",
            "message": msg,
            "summary": msg,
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

    if status == "out_of_domain":
        return {
            "type": "out_of_domain",
            "message": result.get("message"),
            "disclaimer": result.get("disclaimer", DISCLAIMER),
            "part_iii_note": None,
            "articles": [],
            "steps": steps,
        }

    if status == "statutory":
        articles = _cards_to_articles(result)
        return {
            "type": "statutory",
            "message": result.get("message"),
            "disclaimer": result.get("disclaimer", DISCLAIMER),
            "part_iii_note": result.get("part_iii_note"),
            "articles": articles,
            "steps": steps,
        }

    articles = _cards_to_articles(result)
    msg = f"Found {len(articles)} relevant provision(s) in the Constitution of India."
    summary = _build_top_summary(articles, msg, req.lang)
    code = (req.lang or "en").strip().lower()
    if is_landmark_case(effective_query):
        note = CASE_NOTE_BY_LANG.get(code, CASE_NOTE_BY_LANG["en"])
        summary = f"{summary}\n\n{note}"

    return {
        "type": "answer",
        "message": msg,
        "summary": summary,
        "disclaimer": result.get("disclaimer", DISCLAIMER),
        "part_iii_note": result.get("part_iii_note"),
        "articles": articles,
        "steps": steps,
    }


def _cards_to_articles(result: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert pipeline cards to the API article objects."""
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
    return articles
