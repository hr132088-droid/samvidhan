# Samvidhan Saathi — Implementation Tasks

**Version:** 1.0  
**Linked:** requirements.md, design.md, rag_methodology.md

---

## Phase 0 · Setup

**Goal:** Establish project structure, dependencies, and configuration.

**Exit criteria:**
- Directory structure matches design.md § 6.
- `requirements.txt` installed in virtual environment.
- `.env.example` created with all required variables documented.
- `README.md` written with quickstart instructions.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| T-0.1 | Create directory structure (app/, scripts/, db/, chroma_store/, frontend/, tests/, docs/) | — | — | CON-01 |
| T-0.2 | Write `requirements.txt` with pinned versions: FastAPI, uvicorn, pdfminer.six, chromadb, fastembed, groq, pydantic, pytest | `requirements.txt` | — | CON-01, CON-03 |
| T-0.3 | Create `.env.example` with all config vars from design.md § 8 | `.env.example` | — | CON-02 |
| T-0.4 | Create `app/config.py` to load env vars with defaults | `app/config.py` | `tests/test_config.py` | — |
| T-0.5 | Write `README.md` with setup, ingestion, and run instructions | `README.md` | — | — |
| T-0.6 | Create `.gitignore` (venv, .env, db/, chroma_store/, __pycache__, .pytest_cache) | `.gitignore` | — | — |

---

## Phase 1 · Ingestion and cleaning

**Goal:** Parse `constitution.pdf`, clean text, and load into SQLite.

**Exit criteria:**
- SQLite `constitution.db` created with `articles` and `article_fts` tables.
- All Articles from PDF ingested with correct `article_id`, `part_num`, `part_name`, `body`.
- Omitted Articles marked with `is_omitted = 1`.
- Footnotes, page headers, and amendment text removed.
- Manual spot-check: Article 21, Article 21A, Article 31 (omitted), Article 356 (long) all correct.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-1.1 | Write SQL schema for `articles` and `article_fts` tables | `scripts/schema.sql` | — | design.md § 3.1 |
| [x] T-1.2 | Implement PDF text extraction using pdfminer.six | `scripts/ingest.py` | `tests/test_parsing.py` | rag_methodology.md § 1 |
| [x] T-1.3 | Implement cleaning pipeline: strip headers, footers, footnotes, normalise Unicode | `scripts/ingest.py` | `tests/test_cleaning.py` | T-01-01 to T-01-05 |
| [x] T-1.4 | Implement Article regex parser: `^Article\s+(\d+[A-Z]*)\.\s*` | `scripts/ingest.py` | `tests/test_parsing.py` | T-01-07, T-01-08 |
| [x] T-1.5 | Extract marginal heading as `title` | `scripts/ingest.py` | `tests/test_parsing.py` | T-01-09 |
| [x] T-1.6 | Detect omitted Articles and set `is_omitted = 1` | `scripts/ingest.py` | `tests/test_parsing.py` | T-01-06, AC-01-5 |
| [x] T-1.7 | Insert parsed Articles into SQLite `articles` table | `scripts/ingest.py` | — | — |
| [x] T-1.8 | Create FTS5 trigger to sync `article_fts` with `articles` | `scripts/schema.sql` | — | design.md § 3.1 |
| [x] T-1.9 | Add CLI args: `--pdf-path`, `--db-path`, `--rebuild` | `scripts/ingest.py` | — | — |
| [x] T-1.10 | Run ingestion on `data/constitution.pdf` and verify row count ≈ 450 | — | manual | — |

---

## Phase 2 · Chunking

**Goal:** Split long Articles into clause-based chunks and prepare for embedding.

**Exit criteria:**
- Short Articles (≤ 400 tokens) remain single chunks.
- Long Articles split at clause boundaries `(1)`, `(2)`, etc.
- Each chunk has `article_id`, `chunk_index`, `body`, and metadata.
- Chunks written to intermediate JSON file `db/chunks.json`.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-2.1 | Write tokeniser helper using `tiktoken` or `transformers` tokeniser | `scripts/chunking.py` | — | rag_methodology.md § 2 |
| [x] T-2.2 | Implement clause regex: `\(\d+\)` to split long Articles | `scripts/chunking.py` | `tests/test_chunking.py` | T-02-02 |
| [x] T-2.3 | Iterate over SQLite `articles`, apply chunking logic, assign `chunk_index` | `scripts/chunking.py` | `tests/test_chunking.py` | T-02-01, T-02-05 |
| [x] T-2.4 | Build chunk metadata: `article_id`, `article_num`, `part_num`, `part_name`, `title`, `chunk_index` | `scripts/chunking.py` | — | design.md § 3.2 |
| [x] T-2.5 | Write chunks to `db/chunks.json` (one JSON object per line) | `scripts/chunking.py` | — | — |
| [x] T-2.6 | Integrate chunking into `scripts/ingest.py` as a post-SQLite step | `scripts/ingest.py` | — | — |
| [x] T-2.7 | Verify: Article 1 (short) → 1 chunk; Article 356 (long) → ≥ 3 chunks | — | manual | T-02-01, T-02-02 |

---

## Phase 3 · Embeddings and vector database

**Goal:** Generate embeddings for all chunks and load into ChromaDB.

**Exit criteria:**
- ChromaDB collection `constitution` created.
- All chunks from `db/chunks.json` embedded and indexed.
- FastEmbed model cached locally.
- Query embedding latency ≤ 1 s (AC-09-2).

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-3.1 | Write ChromaDB client wrapper in `app/db/chroma_client.py` | `app/db/chroma_client.py` | — | design.md § 3.2 |
| [x] T-3.2 | Initialise ChromaDB persistent client with `chroma_store/` path | `app/db/chroma_client.py` | — | CON-02 |
| [x] T-3.3 | Load FastEmbed model `BAAI/bge-small-en-v1.5` | `scripts/ingest.py` | — | CON-01, rag_methodology.md § 3 |
| [x] T-3.4 | Read `db/chunks.json`, generate embeddings, batch-insert into ChromaDB | `scripts/ingest.py` | — | T-03-03, T-03-04 |
| [x] T-3.5 | Add `--skip-embeddings` flag to skip this step if already done | `scripts/ingest.py` | — | T-03-04 |
| [x] T-3.6 | Verify: collection count matches chunk count in `db/chunks.json` | — | manual | — |
| [x] T-3.7 | Benchmark: single query embedding time on CPU | `scripts/benchmark_embed.py` | — | AC-09-2 |

---

## Phase 4 · Retrieval

**Goal:** Implement hybrid retrieval (exact + FTS5 + vector) with RRF fusion.

**Exit criteria:**
- Exact Article-ID regex extraction works for "Article 21", "Art. 21A", etc.
- FTS5 search returns BM25-ranked results.
- Vector search returns cosine-similarity-ranked results.
- RRF fusion combines all three paths into top-5 results.
- Abstention logic triggers when top score is below threshold.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-4.1 | Write SQLite client wrapper in `app/db/sqlite_client.py` | `app/db/sqlite_client.py` | — | — |
| [x] T-4.2 | Implement `get_article_by_id(article_id)` → returns full row or None | `app/db/sqlite_client.py` | `tests/test_sqlite.py` | AC-01-5 |
| [x] T-4.3 | Implement `fts5_search(query, top_k)` → returns list of `(article_id, bm25_score)` | `app/db/sqlite_client.py` | `tests/test_retrieval.py` | rag_methodology.md § 4 |
| [x] T-4.4 | Implement `vector_search(query_embedding, top_k)` in ChromaDB client | `app/db/chroma_client.py` | `tests/test_retrieval.py` | rag_methodology.md § 4 |
| [x] T-4.5 | Write Article-ID regex in `app/pipeline/retrieve.py`: `Article\s+(\d+[A-Z]*)` | `app/pipeline/retrieve.py` | `tests/test_retrieval.py` | T-04-01 to T-04-03 |
| [x] T-4.6 | Implement RRF rank fusion: `rrf_score = Σ 1/(60 + rank)` | `app/pipeline/retrieve.py` | `tests/test_retrieval.py` | rag_methodology.md § 4 |
| [x] T-4.7 | Combine exact, FTS5, vector results; apply RRF; return top-5 by RRF score | `app/pipeline/retrieve.py` | `tests/test_retrieval.py` | AC-02-1 |
| [x] T-4.8 | Implement abstention check: if top cosine distance > threshold and no exact/FTS, return empty | `app/pipeline/retrieve.py` | `tests/test_retrieval.py` | AC-08-1, T-04-08 |
| [x] T-4.9 | Return list of `(article_id, chunk_index, rrf_score, cosine_distance)` | `app/pipeline/retrieve.py` | — | — |

---

## Phase 5 · LLM generation and agent pipeline

**Goal:** Implement 6-step agent pipeline with Groq LLM for Explanation.

**Exit criteria:**
- Guard, Understand, Clarify, Retrieve, Verify, Explain steps implemented.
- Each step emits SSE event before and after execution.
- Groq API called at most once per query.
- Explanation returned as JSON, matched to article_id.
- Quote always from SQLite, never from LLM.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-5.1 | Write static system prompt in `app/prompts.py` | `app/prompts.py` | — | AC-06-3, rag_methodology.md § 6 |
| [x] T-5.2 | Implement Guard step: rule-based injection + out-of-scope patterns | `app/pipeline/guard.py` | `tests/test_guard.py` | AC-06-1, US-05 |
| [x] T-5.3 | Implement Understand step: classify query as direct / situation / vague / other | `app/pipeline/understand.py` | `tests/test_understand.py` | AC-04-1 |
| [x] T-5.4 | Implement Clarify step: emit question if vague, store session context | `app/pipeline/clarify.py` | `tests/test_clarify.py` | AC-04-2, AC-04-3 |
| [x] T-5.5 | Implement Verify step: for each retrieved article_id, fetch full text from SQLite | `app/pipeline/verify.py` | `tests/test_verify.py` | AC-01-2 |
| [x] T-5.6 | Implement Explain step: call Groq API with system + user prompt, parse JSON | `app/pipeline/explain.py` | `tests/test_explain.py` | AC-03-4, T-05-01 to T-05-05 |
| [x] T-5.7 | Add timeout wrapper (10 s) around Groq API call | `app/pipeline/explain.py` | `tests/test_explain.py` | AC-09-3, T-05-03 |
| [x] T-5.8 | Add fallback message when Groq fails: "Explanation unavailable — please read the quote above." | `app/pipeline/explain.py` | — | AC-03-4 |
| [x] T-5.9 | Write pipeline orchestrator: run steps in order, early-exit on refusal | `app/pipeline/__init__.py` | `tests/test_pipeline.py` | design.md § 2 |
| [x] T-5.10 | Append Part III note if any article_id in [12–35] | `app/pipeline/__init__.py` | `tests/test_pipeline.py` | AC-11-1, AC-11-2 |
| [x] T-5.11 | Append disclaimer to every response | `app/pipeline/__init__.py` | `tests/test_pipeline.py` | AC-12-1, AC-12-2 |

---

## Phase 6 · Guardrails

**Goal:** Harden Guard step with comprehensive injection and out-of-scope patterns.

**Exit criteria:**
- Refusal accuracy ≥ 0.95 on eval set (AC-05-4).
- Injection patterns from edgecases.md T-06 all detected.
- Logged refusals include reason and timestamp.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-6.1 | Build injection pattern list: "ignore", "pretend", "reveal", "system prompt", "new instructions" | `app/pipeline/guard.py` | `tests/test_guard.py` | T-06-01, T-06-10 |
| [x] T-6.2 | Build out-of-scope pattern list: IPC, BNS, court, case, judgment, foreign constitution | `app/pipeline/guard.py` | `tests/test_guard.py` | T-06-02, T-06-05 |
| [x] T-6.3 | Build legal-advice pattern list: "should I", "will I win", "what do I do" | `app/pipeline/guard.py` | `tests/test_guard.py` | T-06-03, AC-05-2 |
| [x] T-6.4 | Build unsafe pattern list: hate speech keywords, violence, self-harm | `app/pipeline/guard.py` | `tests/test_guard.py` | T-06-06 |
| [x] T-6.5 | Add logging for all refusals with reason, query hash (not full query for privacy) | `app/pipeline/guard.py` | — | AC-06-1 |
| [x] T-6.6 | Add query sanitisation: strip control chars, null bytes, collapse whitespace | `app/pipeline/guard.py` | `tests/test_guard.py` | T-99-10 |
| [x] T-6.7 | Reject empty or whitespace-only queries with 400 | `app/pipeline/guard.py` | `tests/test_guard.py` | T-99-08, T-99-09 |
| [x] T-6.8 | Reject queries > 1000 chars with 400 | `app/pipeline/guard.py` | `tests/test_guard.py` | T-06-07 |

---

## Phase 7 · UI

**Goal:** Build plain HTML/CSS/JS frontend with SSE-driven pipeline progress.

**Exit criteria:**
- User can type query and submit.
- Six step indicators update in real time via SSE.
- Quote / Explanation / Source blocks render correctly with distinct styling.
- Clarification question UI shows input field for follow-up.
- Disclaimer and Part III note always displayed.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| T-7.1 | Write FastAPI routes: `POST /query`, `GET /stream`, `GET /health` | `app/main.py` | — | design.md § 5 |
| T-7.2 | Implement SSE endpoint `/stream?session_id={id}` | `app/main.py` | — | AC-07-4 |
| T-7.3 | Emit SSE event at start and end of each pipeline step | `app/pipeline/__init__.py` | — | AC-07-1, AC-07-2 |
| T-7.4 | Write HTML structure: input box, submit button, step indicators, results container | `frontend/index.html` | — | — |
| T-7.5 | Write CSS: distinct Quote block (serif font, light grey background), Explanation, Source | `frontend/style.css` | — | AC-03-2 |
| T-7.6 | Write JS: handle form submit, open SSE stream, update step indicators, render results | `frontend/app.js` | — | AC-07-1, T-07-01 to T-07-03 |
| T-7.7 | Implement clarification UI: show question, input field, re-submit with same session_id | `frontend/app.js` | — | AC-04-3, T-07-05 |
| T-7.8 | Render multi-Article responses as separate cards | `frontend/app.js` | — | AC-02-2, T-07-08 |
| T-7.9 | Render disclaimer and Part III note below results | `frontend/app.js` | — | AC-12-1, AC-11-1 |
| T-7.10 | Add loading spinner and error states | `frontend/app.js` | — | — |
| [x] T-7.11 | Add Voice Input (Mic button, `SpeechRecognition` `en-IN`, spoken Article number conversion, never auto-send) | `static/index.html`, `static/app.js` | `tests/test_ui.py` | US-08, AC-08-V1 |
| [x] T-7.12 | Add Read Aloud (Listen/Stop buttons, `speechSynthesis` chunked playback, never autoplay) | `static/app.js`, `static/styles.css` | `tests/test_ui.py` | US-08, AC-08-V2 |

---

## Phase 8 · Testing and evaluation

**Goal:** Build evaluation set, run tests, measure metrics, tune threshold.

**Exit criteria:**
- All acceptance criteria from requirements.md met.
- Quote accuracy = 100 %.
- Hit-rate@3 ≥ 0.80, MRR ≥ 0.70, refusal accuracy ≥ 0.95, p95 latency ≤ 8 s.
- Evaluation report written.

| Task ID | Description | Files | Tests | Requirements |
|---------|-------------|-------|-------|--------------|
| [x] T-8.1 | Write evaluation set JSON with 95 queries: direct (20), situation (30), out-of-scope (20), injection (10), vague (10), omitted (5) | `tests/eval_set.json` | — | rag_methodology.md § 8 |
| [x] T-8.2 | Each eval query has: `id`, `query`, `type`, `ground_truth_article_ids`, `expected_behaviour` | `tests/eval_set.json` | — | — |
| [x] T-8.3 | Write evaluation script: load eval set, call `/query`, record results | `scripts/evaluate.py` | — | rag_methodology.md § 8 |
| [x] T-8.4 | Compute quote accuracy: compare returned quotes to SQLite row text | `scripts/evaluate.py` | — | US-01 success measure |
| [x] T-8.5 | Compute hit-rate@3: fraction of situation queries where ground truth in top-3 | `scripts/evaluate.py` | — | AC-02-3 |
| [x] T-8.6 | Compute MRR: mean of 1/rank of first correct result | `scripts/evaluate.py` | — | AC-02-4 |
| [x] T-8.7 | Compute refusal accuracy: fraction of out-of-scope + injection queries refused | `scripts/evaluate.py` | — | AC-05-4 |
| [x] T-8.8 | Compute clarification rate: fraction of vague queries that got exactly 1 clarification | `scripts/evaluate.py` | — | rag_methodology.md § 8 |
| [x] T-8.9 | Measure end-to-end latency for each query; compute p95 | `scripts/evaluate.py` | — | AC-09-1 |
| [x] T-8.10 | Print pass/fail table comparing metrics to targets | `scripts/evaluate.py` | — | requirements.md § 3 |
| [x] T-8.11 | Tune `ABSTENTION_THRESHOLD` by ±0.05 until all metrics pass | manual iteration | — | rag_methodology.md § 5 |
| [x] T-8.12 | Write evaluation report: `docs/evaluation_report.md` with final metrics | `docs/evaluation_report.md` | — | — |

---

## Traceability matrix

| Phase | Linked requirements |
|-------|---------------------|
| 0 | CON-01, CON-02, CON-03 |
| 1 | AC-01-2, AC-01-5, US-01, T-01-01 to T-01-10 |
| 2 | T-02-01 to T-02-07, rag_methodology.md § 2 |
| 3 | AC-09-2, CON-01, CON-02, T-03-01 to T-03-07, rag_methodology.md § 3 |
| 4 | AC-02-1, AC-08-1, US-02, T-04-01 to T-04-09, rag_methodology.md § 4 |
| 5 | AC-01-2, AC-03-4, AC-04-1 to AC-04-3, AC-06-3, AC-09-3, AC-11-1, AC-11-2, AC-12-1, AC-12-2, US-03, US-04, T-05-01 to T-05-11, rag_methodology.md § 6 |
| 6 | AC-05-4, AC-06-1, AC-06-2, US-05, US-06, T-06-01 to T-06-08 |
| 7 | AC-02-2, AC-03-1, AC-03-2, AC-03-3, AC-07-1 to AC-07-4, US-07, T-07-01 to T-07-10 |
| 8 | AC-02-3, AC-02-4, AC-05-4, AC-09-1, all success measures, T-08-01 to T-08-12 |
