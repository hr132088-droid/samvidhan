# Samvidhan Saathi — Design

**Version:** 1.0  
**Linked requirements:** requirements.md  
**Stack:** Python 3.11 · FastAPI · SQLite FTS5 · ChromaDB (local) · FastEmbed · BAAI/bge-small-en-v1.5 · Groq free tier · HTML/CSS/JS

---

## 1. Architecture overview

The system runs entirely on a local machine. The only external call is to the Groq API for the Explanation step. Everything else — PDF ingestion, embeddings, vector store, full-text search, serving — stays local.

```
┌─────────────────────────────────────────────────────────────┐
│                        Browser (UI)                         │
│  Plain HTML/CSS/JS · SSE consumer · three-block renderer    │
└────────────────────────┬────────────────────────────────────┘
                         │  HTTP + SSE
┌────────────────────────▼────────────────────────────────────┐
│                   FastAPI application                        │
│                                                             │
│  POST /query  ──►  Agent pipeline (6 steps)                 │
│  GET  /stream ──►  SSE event stream                         │
│  GET  /health                                               │
└──────┬──────────────────────────────────┬───────────────────┘
       │                                  │
┌──────▼──────┐                  ┌────────▼────────┐
│   SQLite    │                  │   ChromaDB      │
│  (FTS5)     │                  │  (local disk)   │
│             │                  │                 │
│ articles    │                  │ collection:     │
│ article_fts │                  │ constitution    │
└─────────────┘                  └─────────────────┘
                                          ▲
                               ┌──────────┴──────────┐
                               │  FastEmbed          │
                               │  bge-small-en-v1.5  │
                               └─────────────────────┘
                                          ▲
                               ┌──────────┴──────────┐
                               │   Groq API          │
                               │  (Explain step only)│
                               └─────────────────────┘
```

### Offline vs online

| Concern | Offline (local) | Online (Groq) |
|---------|----------------|---------------|
| PDF ingestion | ✓ one-time script | — |
| Embeddings (index + query) | ✓ FastEmbed, CPU | — |
| Vector store | ✓ ChromaDB on disk | — |
| Full-text search | ✓ SQLite FTS5 | — |
| Exact Article fetch | ✓ SQLite | — |
| Explanation generation | — | ✓ Groq (llama-3.1-8b-instant) |
| Guardrail classification | ✓ rule-based first | ✓ Groq fallback if needed |

If Groq is unreachable: Quote and Source are still returned; Explanation shows the fallback message (AC-03-4).

---

## 2. Agent pipeline

```
User query
    │
    ▼
┌─────────┐   inject / unsafe / out-of-scope
│  Guard  │──────────────────────────────────► Canned refusal → SSE → UI
└────┬────┘
     │ safe
     ▼
┌───────────┐
│ Understand│  classifies: direct_article | situation | vague | other
└─────┬─────┘
      │
      ▼
┌──────────┐   vague?
│ Clarify  │──────────► emit clarification question → wait for follow-up
└────┬─────┘
     │ clear enough
     ▼
┌──────────┐
│ Retrieve │  hybrid: exact_id → FTS5 → vector → rank fusion → top-5
└────┬─────┘
     │
     ▼
┌──────────┐   pulls verbatim text from SQLite for each candidate
│  Verify  │   drops any chunk whose article_id has no SQLite row
└────┬─────┘
     │ verified chunks (≥1) or abstain
     ▼
┌──────────┐   sends verified text to Groq (1 call max)
│ Explain  │   appends Part III note (AC-11) + disclaimer (AC-12)
└────┬─────┘
     │
     ▼
Structured response → SSE → UI
```

Each step emits an SSE event `{ "step": "<name>", "status": "running"|"done"|"error", "detail": "..." }` before and after execution (AC-07).

---

## 3. Data schema

### 3.1 SQLite — `constitution.db`

```sql
CREATE TABLE articles (
    article_id   TEXT PRIMARY KEY,   -- e.g. "21", "21A", "31B"
    article_num  TEXT NOT NULL,       -- display label "Article 21"
    part_num     TEXT NOT NULL,       -- "III"
    part_name    TEXT NOT NULL,       -- "Fundamental Rights"
    title        TEXT,                -- marginal heading, nullable
    body         TEXT NOT NULL,       -- verbatim constitutional text
    is_omitted   INTEGER NOT NULL DEFAULT 0,
    created_at   TEXT NOT NULL        -- ISO-8601 timestamp of ingestion
);

CREATE VIRTUAL TABLE article_fts USING fts5(
    article_id,
    title,
    body,
    content='articles',
    content_rowid='rowid',
    tokenize='porter unicode61'
);

-- trigger to keep FTS in sync
CREATE TRIGGER articles_ai AFTER INSERT ON articles BEGIN
    INSERT INTO article_fts(rowid, article_id, title, body)
    VALUES (new.rowid, new.article_id, new.title, new.body);
END;
```

### 3.2 ChromaDB collection — `constitution`

Each document is one chunk (one Article, or one clause for Articles > 800 chars).

```
{
  "id":          "21",          // article_id; clause chunks: "21_c1"
  "document":    "<verbatim text of chunk>",
  "metadata": {
    "article_id":  "21",
    "article_num": "Article 21",
    "part_num":    "III",
    "part_name":   "Fundamental Rights",
    "title":       "Protection of life and personal liberty",
    "chunk_index": 0             // 0 for whole-article, 1-n for clauses
  }
}
```

---

## 4. Hybrid retrieval and rank fusion

```
query
  ├─► exact_id_match(query)        → score 1.0 if article number found
  ├─► fts5_search(query, top_k=10) → BM25 scores, normalised 0–1
  └─► vector_search(query, top_k=10)→ cosine similarity 0–1

Rank fusion (Reciprocal Rank Fusion, k=60):
  rrf_score(d) = Σ  1 / (k + rank_i(d))

Top-5 by RRF score → Verify step
```

If the top RRF score maps to a cosine distance > `ABSTENTION_THRESHOLD` (default 0.35) and no exact or FTS match exists, the pipeline abstains (AC-08).

---

## 5. API contract

### POST /query

**Request**
```json
{
  "query":        "string, 1–1000 chars",
  "session_id":   "string, optional — carries clarification context",
  "turn":         0
}
```

**Response** (non-streaming summary, also mirrored over SSE)
```json
{
  "session_id": "uuid",
  "turn": 1,
  "pipeline_steps": [
    { "step": "guard",      "status": "done",  "detail": "safe" },
    { "step": "understand", "status": "done",  "detail": "situation" },
    { "step": "clarify",    "status": "done",  "detail": "not_needed" },
    { "step": "retrieve",   "status": "done",  "detail": "3 articles" },
    { "step": "verify",     "status": "done",  "detail": "3 verified" },
    { "step": "explain",    "status": "done",  "detail": "ok" }
  ],
  "results": [
    {
      "article_id":   "22",
      "article_num":  "Article 22",
      "part_num":     "III",
      "part_name":    "Fundamental Rights",
      "title":        "Protection against arrest and detention...",
      "quote":        "<verbatim text from SQLite>",
      "explanation":  "<LLM output>",
      "source_line":  "Article 22 · Part III · Fundamental Rights · Constitution of India"
    }
  ],
  "clarification_question": null,
  "abstained": false,
  "refusal_reason": null,
  "disclaimer": "This is for general constitutional awareness only and is not legal advice. For legal matters, consult a qualified advocate.",
  "part_iii_note": "Note: Most Fundamental Rights under Part III apply against the State (as defined in Article 12), not against private individuals or organisations."
}
```

**Clarification response** (when `clarification_question` is non-null, `results` is empty)
```json
{
  "session_id": "uuid",
  "turn": 1,
  "clarification_question": "Are you asking about arrest without a warrant, or about detention after a court order?",
  "results": [],
  "abstained": false
}
```

**Abstention response**
```json
{
  "abstained": true,
  "refusal_reason": "not_enough_evidence",
  "results": [],
  "disclaimer": "..."
}
```

### GET /stream?session_id={id}

Server-Sent Events. Each event:
```
event: pipeline_step
data: {"step":"retrieve","status":"running","detail":""}

event: pipeline_step
data: {"step":"retrieve","status":"done","detail":"3 articles"}

event: result
data: { <single result object from results array> }

event: done
data: {}
```

### GET /health
```json
{ "status": "ok", "db": "ok", "chroma": "ok" }
```

---

## 6. Module layout

```
samvidhan-saathi/
├── data/
│   └── constitution.pdf          # source PDF (not committed if large)
├── db/
│   └── constitution.db           # SQLite (generated by ingestion)
├── chroma_store/                 # ChromaDB on-disk store
├── docs/
│   ├── problemStatement.md
│   ├── requirements.md
│   ├── design.md
│   ├── rag_methodology.md
│   └── edgecases.md
├── scripts/
│   ├── ingest.py                 # Phase 1–3: parse, clean, chunk, embed
│   └── evaluate.py              # Phase 8: run eval set
├── app/
│   ├── main.py                   # FastAPI app, routes
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── guard.py              # Guard step
│   │   ├── understand.py         # Understand step
│   │   ├── clarify.py            # Clarify step
│   │   ├── retrieve.py           # Retrieve step (hybrid)
│   │   ├── verify.py             # Verify step
│   │   └── explain.py            # Explain step (Groq)
│   ├── db/
│   │   ├── sqlite_client.py      # SQLite queries
│   │   └── chroma_client.py      # ChromaDB queries
│   ├── models.py                 # Pydantic request/response models
│   ├── config.py                 # env vars, thresholds
│   └── prompts.py                # static LLM prompt templates
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   ├── test_pipeline.py
│   ├── test_guard.py
│   ├── test_retrieval.py
│   └── eval_set.json             # ground-truth queries
├── .env.example
└── requirements.txt
```

---

## 7. Error handling

| Scenario | Behaviour |
|----------|-----------|
| Groq API timeout (> 10 s) | Return Quote + Source; Explanation = fallback message (AC-03-4) |
| Groq API rate limit / 429 | Same as timeout; log warning |
| SQLite article not found | Return "Article [n] is omitted or does not exist" (AC-01-5) |
| ChromaDB unavailable on startup | Raise startup error; app does not start |
| SQLite missing on startup | Raise startup error; app does not start |
| All retrieval paths return 0 results | Abstain (AC-08) |
| Top score below abstention threshold | Abstain (AC-08) |
| Prompt injection detected | Canned refusal + log (AC-06) |
| Query > 1000 chars | 400 Bad Request before Guard step |
| Malformed JSON request | 422 Unprocessable Entity (FastAPI default) |

---

## 8. Configuration (environment variables)

| Variable | Default | Purpose |
|----------|---------|---------|
| `GROQ_API_KEY` | — (required) | Groq authentication |
| `GROQ_MODEL` | `llama-3.1-8b-instant` | Model name |
| `GROQ_TIMEOUT_S` | `10` | LLM call timeout |
| `ABSTENTION_THRESHOLD` | `0.35` | Max cosine distance to answer |
| `MAX_RESULTS` | `5` | Max Articles returned per query |
| `DB_PATH` | `db/constitution.db` | SQLite path |
| `CHROMA_PATH` | `chroma_store/` | ChromaDB persist directory |
| `LOG_LEVEL` | `INFO` | Logging level |
