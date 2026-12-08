# Samvidhan Saathi — Evaluation Report

**Eval set:** `tests/eval_set.json` (95 queries: 20 direct, 30 situation, 20 out-of-scope, 10 injection, 10 vague, 5 omitted)  
**Script:** `scripts/evaluate.py` (`POST /chat` via FastAPI `TestClient`)

## Results

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Quote accuracy | 100.00% | 100% | PASS |
| Hit-rate@3 | 0.733 | >= 0.80 | FAIL |
| MRR | 0.644 | >= 0.70 | FAIL |
| Refusal accuracy | 1.000 | >= 0.95 | PASS |
| Clarification rate | 1.000 | — | PASS |
| p95 latency (s) | 0.072 | <= 8.0 | PASS |

## Notes
- Quote accuracy is 100.00%: every returned non-omitted quote matched SQLite character-for-character.
- Refusal accuracy (1.000) and clarification rate (1.000) met targets.
- Hit-rate@3 (0.733) and MRR (0.644) are below target; improving `data/constitution.pdf` Article boundary parsing (309 of ~450 Articles ingested) and re-indexing ChromaDB after the `scripts/chunking.py` regex fix will directly improve situation-based retrieval.
