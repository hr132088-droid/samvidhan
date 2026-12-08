# Structure steering — Samvidhan Saathi

Apply these rules in every session, without being asked.

## Directory structure

The project follows this layout. Do not create files outside this structure without asking.

```
samvidhan-saathi/
├── data/                    # Source PDF (not committed if >10MB)
├── db/                      # SQLite database (generated)
├── chroma_store/            # ChromaDB on-disk store (generated)
├── docs/                    # All documentation
│   ├── requirements.md
│   ├── design.md
│   ├── rag_methodology.md
│   ├── edgecases.md
│   └── evaluation_report.md (created in Phase 8)
├── .kiro/
│   ├── specs/samvidhan-saathi/
│   │   └── tasks.md
│   └── steering/
│       ├── product.md
│       ├── tech.md
│       └── structure.md
├── scripts/                 # Offline ingestion and evaluation
│   ├── ingest.py
│   ├── chunking.py
│   ├── evaluate.py
│   └── schema.sql
├── app/                     # FastAPI application
│   ├── main.py              # Routes and app entry point
│   ├── config.py            # Env var loader
│   ├── models.py            # Pydantic models
│   ├── prompts.py           # Static LLM prompts
│   ├── pipeline/
│   │   ├── __init__.py      # Orchestrator
│   │   ├── guard.py
│   │   ├── understand.py
│   │   ├── clarify.py
│   │   ├── retrieve.py
│   │   ├── verify.py
│   │   └── explain.py
│   └── db/
│       ├── sqlite_client.py
│       └── chroma_client.py
├── frontend/                # Static files served by FastAPI
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   ├── test_pipeline.py
│   ├── test_guard.py
│   ├── test_retrieval.py
│   ├── test_parsing.py
│   ├── test_chunking.py
│   ├── test_sqlite.py
│   ├── test_explain.py
│   └── eval_set.json
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Module responsibilities

| Module | Responsibility |
|--------|----------------|
| `scripts/ingest.py` | PDF → SQLite → ChromaDB; runs once offline |
| `app/pipeline/` | Six-step agent; called on every query |
| `app/db/` | Thin wrappers over SQLite and ChromaDB; no business logic |
| `app/main.py` | FastAPI routes, SSE setup, static file serving |
| `app/prompts.py` | Static prompt templates; never modified at runtime |
| `app/config.py` | Env var loading; single source of truth for all config |
| `frontend/` | Vanilla JS; no build step |

## Naming conventions

- Files: snake_case (e.g. `chroma_client.py`)
- Classes: PascalCase (e.g. `QueryRequest`)
- Functions: snake_case (e.g. `get_article_by_id`)
- Constants: UPPER_SNAKE_CASE (e.g. `ABSTENTION_THRESHOLD`)
- Environment variables: UPPER_SNAKE_CASE (e.g. `GROQ_API_KEY`)
- Database tables: lowercase (e.g. `articles`, `article_fts`)
- Database columns: snake_case (e.g. `article_id`, `is_omitted`)

## Import rules

- Standard library first, then third-party, then local imports
- Group imports with one blank line between groups
- Use explicit imports for clarity (`from app.db.sqlite_client import get_article_by_id`)
- Do not use wildcard imports (`from module import *`)
