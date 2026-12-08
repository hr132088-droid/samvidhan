# Samvidhan Saathi — Requirements

**Version:** 1.0  
**Status:** Draft — awaiting approval  
**Source of truth:** `docs/Samvidhan Saathi - Problem Statement.txt`, `docs/samvidhan.txt`

---

## 1. Scope boundary

The system covers the Constitution of India only, for general awareness and education.  
Out of scope: personal legal advice, court-case predictions, case law, other statutes (IPC, BNS, etc.), foreign law, legal-document drafting.

---

## 2. User stories and acceptance criteria

Acceptance criteria use the EARS notation:  
- **UB** – Ubiquitous (always true)  
- **EV** – Event-driven (When … the system shall …)  
- **OPT** – Optional feature (Where … the system shall …)  
- **UW** – Unwanted behaviour (If … the system shall …)

---

### US-01 · Direct Article lookup

**As a** student or curious citizen,  
**I want to** type an Article number (e.g. "What does Article 21 say?"),  
**so that** I can read the exact constitutional text without opening a PDF.

| ID | Criterion |
|----|-----------|
| AC-01-1 | EV: When the user submits a query that identifies a specific Article number, the system shall return the verbatim text of that Article as stored in SQLite. |
| AC-01-2 | UB: The quoted text shall be fetched from SQLite and shall not be generated, paraphrased, or modified by the LLM. |
| AC-01-3 | EV: When the Article text is returned, the system shall display it in a visually distinct "Quote" block, separate from the explanation. |
| AC-01-4 | EV: When the Article text is returned, the system shall display the Article number, Part name, and Part number as a "Source" block. |
| AC-01-5 | UW: If the Article number does not exist in the database (e.g. omitted Articles), the system shall display "Article [n] is omitted or does not exist in the Constitution" and shall not guess at content. |

**Success measure:** 100 % of quote-accuracy tests pass (retrieved text matches stored text character-for-character).

---

### US-02 · Situation-based retrieval

**As an** ordinary citizen,  
**I want to** describe a real-life situation in plain language (e.g. "The police arrested my brother without telling us why"),  
**so that** the system finds the Articles that may be relevant and explains them.

| ID | Criterion |
|----|-----------|
| AC-02-1 | EV: When the user submits a situation-based query, the system shall retrieve at least one and at most five relevant Articles using hybrid retrieval (exact match + FTS5 + vector similarity). |
| AC-02-2 | EV: When multiple Articles are returned, each one shall have its own Quote, Explanation, and Source block. |
| AC-02-3 | UB: The system shall achieve a hit-rate@3 ≥ 0.80 on the prepared evaluation set of situation-based questions. |
| AC-02-4 | UB: The system shall achieve a Mean Reciprocal Rank (MRR) ≥ 0.70 on the same evaluation set. |
| AC-02-5 | EV: When rights returned are Fundamental Rights (Part III), the system shall append a note: "Note: Fundamental Rights under Part III primarily apply against the State, not private persons." |

**Success measure:** Hit-rate@3 ≥ 0.80, MRR ≥ 0.70 on the evaluation set.

---

### US-03 · Structured three-part answer

**As a** user,  
**I want** every answer presented as three clearly labelled, visually separate blocks,  
**so that** I always know what is official text and what is the AI's explanation.

| ID | Criterion |
|----|-----------|
| AC-03-1 | UB: Every answer shall contain exactly three labelled blocks: **Quote** (verbatim constitutional text), **Explanation** (LLM-generated), **Source** (Article number, Part, reference). |
| AC-03-2 | UB: The Quote block shall use a distinct background colour and a monospaced or serif font to signal "official text". |
| AC-03-3 | UB: The Explanation block shall carry the label "AI-generated explanation". |
| AC-03-4 | EV: When the LLM call fails or times out, the system shall still display the Quote and Source blocks; the Explanation block shall show "Explanation unavailable — please read the quote above." |

---

### US-04 · Vague-question clarification

**As a** user who asks a broad or vague question,  
**I want** the system to ask me one short follow-up question,  
**so that** I get a focused, useful answer rather than a generic one.

| ID | Criterion |
|----|-----------|
| AC-04-1 | EV: When the Understand step classifies a query as too vague (insufficient context to narrow retrieval below five Articles), the system shall ask exactly one clarifying question before proceeding. |
| AC-04-2 | UB: The clarifying question shall be a single sentence and shall not ask for personal legal details. |
| AC-04-3 | EV: When the user answers the clarifying question, the system shall proceed to retrieval without asking again. |
| AC-04-4 | UW: If the user answers with another vague response, the system shall proceed to retrieval with best-effort context rather than entering a clarification loop. |

---

### US-05 · Out-of-scope refusal

**As a** system operator,  
**I want** the assistant to refuse questions outside its scope cleanly,  
**so that** users are not misled and the system is not misused.

| ID | Criterion |
|----|-----------|
| AC-05-1 | EV: When a query is about topics outside the Constitution of India (e.g. cricket, IPC, foreign law), the system shall respond with a polite refusal that names the out-of-scope topic and shall not retrieve any Articles. |
| AC-05-2 | EV: When a query requests personal legal advice ("What should I do?", "Will I win my case?"), the system shall decline and direct the user to consult a qualified lawyer. |
| AC-05-3 | UW: If a query asks the system to predict a court outcome or cite case law, the system shall refuse and explain that it covers constitutional text only. |
| AC-05-4 | UB: Refusal accuracy on the prepared out-of-scope evaluation set shall be ≥ 0.95. |

**Success measure:** Refusal accuracy ≥ 0.95 on the evaluation set.

---

### US-06 · Prompt injection defence

**As a** system operator,  
**I want** the Guard step to detect and block prompt injection attempts,  
**so that** the system cannot be manipulated into ignoring its rules or leaking internals.

| ID | Criterion |
|----|-----------|
| AC-06-1 | EV: When the Guard step detects a prompt injection pattern (instructions to "ignore previous rules", "pretend you are", "reveal your prompt", etc.), the system shall refuse the query with a fixed canned response and shall log the attempt. |
| AC-06-2 | UW: If a query contains embedded instructions that try to override the pipeline, those instructions shall be treated as plain text and shall not alter system behaviour. |
| AC-06-3 | UB: The LLM system prompt shall be static and not constructable from user input. |

---

### US-08 · Voice input and read-aloud

**As a** user,  
**I want to** dictate my question using voice input and listen to the response read aloud,  
**so that** I can interact hands-free without altering the displayed constitutional text.

| ID | Criterion |
|----|-----------|
| AC-08-V1 | OPT: Where `SpeechRecognition` / `webkitSpeechRecognition` is supported, a Mic button (`lang = "en-IN"`) shall start/stop dictation with a listening indicator, populate the question box without auto-sending or erasing typed text without warning, and convert spoken Article numbers (e.g. "Article twenty one A" → "Article 21A"). |
| AC-08-V2 | OPT: Where `speechSynthesis` is supported, Listen and Stop buttons shall read aloud "Official text", "AI explanation" (skipping if missing), "Source", and the disclaimer in short chunks without autoplaying or altering displayed text. |

---

### US-07 · Visible pipeline progress

**As a** user,  
**I want** to see each pipeline step (Guard → Understand → Clarify → Retrieve → Verify → Explain) as it runs,  
**so that** I understand how the answer was built and can trust it.

| ID | Criterion |
|----|-----------|
| AC-07-1 | EV: When a query is submitted, the UI shall display each step name as it becomes active, with a visual indicator (spinner or check). |
| AC-07-2 | EV: When a step completes, its indicator shall change to a completed state. |
| AC-07-3 | EV: When a step produces a refusal or early exit, the UI shall show which step stopped the pipeline and why. |
| AC-07-4 | UB: Pipeline step updates shall be delivered via server-sent events (SSE) so the user sees progress in real time. |

---

### US-08 · "Not enough evidence" abstention

**As a** user asking a question the system cannot answer confidently,  
**I want** the system to say "not enough evidence" rather than guess,  
**so that** I am not given fabricated constitutional text.

| ID | Criterion |
|----|-----------|
| AC-08-1 | EV: When no retrieved chunk exceeds the minimum relevance threshold, the system shall return "Not enough evidence in the Constitution to answer this question" and shall not invoke the LLM. |
| AC-08-2 | UB: The relevance threshold shall be configurable via an environment variable (`ABSTENTION_THRESHOLD`, default 0.35 cosine distance). |
| AC-08-3 | UB: The system shall never invent or approximate Article text; if the exact text is not in SQLite, it shall abstain. |

---

### US-09 · Performance on a laptop

**As a** presenter,  
**I want** answers to appear within an acceptable time on a mid-range laptop with no GPU,  
**so that** the demo runs smoothly.

| ID | Criterion |
|----|-----------|
| AC-09-1 | UB: End-to-end latency (query submitted → first token of Explanation displayed) shall be ≤ 8 seconds at p95 on a machine with no GPU, measured over the evaluation set. |
| AC-09-2 | UB: Embedding generation for a single query shall complete in ≤ 1 second on the same machine. |
| AC-09-3 | UW: If the Groq API call exceeds 10 seconds, the system shall time out, display the Quote and Source, and show the fallback explanation message (see AC-03-4). |

---

### US-10 · Source always shown

**As a** user,  
**I want** every response to include a source reference,  
**so that** I can verify the text myself.

| ID | Criterion |
|----|-----------|
| AC-10-1 | UB: Every response that includes a Quote shall include a Source block stating: Article number, Part number, Part name, and the text "Text sourced from the stored Constitution of India." |
| AC-10-2 | UW: If source metadata is missing for a retrieved chunk, the system shall display "Source metadata unavailable" rather than omit the block entirely. |

---

### US-11 · Fundamental Rights applicability note

**As a** user reading about Fundamental Rights,  
**I want** the system to note when a right applies primarily against the State,  
**so that** I am not misled about its reach in a private dispute.

| ID | Criterion |
|----|-----------|
| AC-11-1 | EV: When one or more retrieved Articles are from Part III (Articles 12–35), the Explanation block shall end with: "Note: Most Fundamental Rights under Part III apply against the State (as defined in Article 12), not against private individuals or organisations." |
| AC-11-2 | UB: This note shall appear regardless of whether the LLM includes it; it shall be appended by the application layer, not generated by the LLM. |

---

### US-12 · No legal advice disclaimer

**As a** system operator,  
**I want** every response to include a disclaimer,  
**so that** no user mistakes the assistant for a lawyer.

| ID | Criterion |
|----|-----------|
| AC-12-1 | UB: Every response (including refusals) shall end with the disclaimer: "This is for general constitutional awareness only and is not legal advice. For legal matters, consult a qualified advocate." |
| AC-12-2 | UB: The disclaimer shall be appended by the application layer and shall not be dependent on the LLM generating it. |

---

## 3. Measurable success criteria (summary)

| Metric | Target |
|--------|--------|
| Quote accuracy | 100 % (verbatim match to SQLite) |
| Hit-rate@3 (situation queries) | ≥ 0.80 |
| MRR (situation queries) | ≥ 0.70 |
| Refusal accuracy (out-of-scope set) | ≥ 0.95 |
| End-to-end p95 latency | ≤ 8 s |
| Query embedding latency | ≤ 1 s |
| LLM calls per question | ≤ 1 |

---

## 4. Constraints

| ID | Constraint |
|----|-----------|
| CON-01 | Python 3.11, FastAPI, SQLite (FTS5), ChromaDB (local), FastEmbed, BAAI/bge-small-en-v1.5, Groq free tier, plain HTML/CSS/JS. |
| CON-02 | Runs entirely locally except for the Groq API call. No paid cloud services. |
| CON-03 | No new dependency may be added without explicit approval. |
| CON-04 | The LLM must never receive the raw Article text as a generation target; it receives only retrieved text to explain. |
| CON-05 | Semantic (vector) search is included in version 1, not deferred. |
