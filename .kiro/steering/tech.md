# Tech steering — Samvidhan Saathi

Apply these rules in every session, without being asked.

## Approved stack (locked)
- **Language:** Python 3.11
- **Framework:** FastAPI
- **Relational store:** SQLite with FTS5
- **Vector store:** ChromaDB (local, persistent)
- **Embeddings:** FastEmbed — BAAI/bge-small-en-v1.5
- **LLM:** Groq free tier (llama-3.1-8b-instant)
- **Frontend:** Plain HTML, CSS, JavaScript — no frameworks, no bundler

Do not add any dependency without explicit user approval. Ask before adding.

## Coding rules

1. **Quote source.** Article text is fetched from SQLite in the Verify step. Never construct or modify quote text in the pipeline or the LLM prompt.

2. **LLM calls.** At most one Groq API call per user query. If Groq fails, return the Quote and Source anyway with a fallback explanation message.

3. **Static system prompt.** The LLM system prompt lives in `app/prompts.py` as a constant. No part of it is built from user input.

4. **Structured LLM output.** The LLM must return JSON matching the schema in `app/prompts.py`. Validate the output with Pydantic before using it.

5. **SSE for progress.** Pipeline step updates are delivered to the frontend via Server-Sent Events from `GET /stream`. Do not poll.

6. **Configuration via env.** All tunable values (thresholds, paths, model names, timeouts) live in environment variables loaded by `app/config.py`. No magic numbers in pipeline code.

7. **No GPU assumption.** All local steps must run on CPU. Do not add CUDA dependencies.

8. **Error handling.** Every external call (Groq, SQLite, ChromaDB) must have a try/except. Partial failures (e.g. LLM down) must degrade gracefully, not crash the response.
