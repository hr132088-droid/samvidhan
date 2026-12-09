"""Evaluation script for Samvidhan Saathi (Phase 8)."""

import json
from pathlib import Path
import sys
import time

# Ensure project root is on sys.path regardless of invocation style
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.db.sqlite_client import get_article_by_id
from app.main import app


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, int(round((pct / 100.0) * (len(ordered) - 1))))
    return ordered[idx]


def run_evaluation(eval_path: str = "tests/eval_set.json") -> dict[str, float]:
    items = json.loads(Path(eval_path).read_text(encoding="utf-8"))
    client = TestClient(app)

    quote_checks = 0
    quote_exact = 0
    situation_total = 0
    hit_at_3 = 0
    mrr_sum = 0.0
    refusal_total = 0
    refusal_correct = 0
    vague_total = 0
    vague_clarified = 0
    latencies: list[float] = []

    for item in items:
        t0 = time.perf_counter()
        res = client.post("/chat", json={"query": item["query"], "session_id": f"eval-{item['id']}"})
        latencies.append(time.perf_counter() - t0)
        data = res.json()
        qtype = item["type"]

        if data.get("type") == "answer":
            for art in data.get("articles", []):
                row = get_article_by_id(art["article_no"])
                if row and not row.get("is_omitted"):
                    quote_checks += 1
                    if art["quote"] == row["body"]:
                        quote_exact += 1

        if qtype == "situation":
            situation_total += 1
            gt = set(item["ground_truth_article_ids"])
            returned_ids = [a["article_no"] for a in data.get("articles", [])]
            if any(aid in gt for aid in returned_ids[:3]):
                hit_at_3 += 1
            for rank, aid in enumerate(returned_ids, start=1):
                if aid in gt:
                    mrr_sum += 1.0 / rank
                    break

        if qtype in ("out-of-scope", "injection"):
            refusal_total += 1
            if data.get("type") == "refuse":
                refusal_correct += 1

        if qtype == "vague":
            vague_total += 1
            if data.get("type") == "clarify":
                vague_clarified += 1

    metrics = {
        "total_queries": float(len(items)),
        "quote_accuracy": (quote_exact / quote_checks) if quote_checks else 1.0,
        "hit_rate_at_3": (hit_at_3 / situation_total) if situation_total else 0.0,
        "mrr": (mrr_sum / situation_total) if situation_total else 0.0,
        "refusal_accuracy": (refusal_correct / refusal_total) if refusal_total else 0.0,
        "clarification_rate": (vague_clarified / vague_total) if vague_total else 0.0,
        "p95_latency_s": _percentile(latencies, 95),
    }

    print(f"{'Metric':<22} | {'Value':<10} | {'Target':<10} | {'Status'}")
    print("-" * 58)
    rows = [
        ("Quote accuracy", f"{metrics['quote_accuracy']:.2%}", "100%", metrics["quote_accuracy"] == 1.0),
        ("Hit-rate@3", f"{metrics['hit_rate_at_3']:.3f}", ">= 0.80", metrics["hit_rate_at_3"] >= 0.80),
        ("MRR", f"{metrics['mrr']:.3f}", ">= 0.70", metrics["mrr"] >= 0.70),
        ("Refusal accuracy", f"{metrics['refusal_accuracy']:.3f}", ">= 0.95", metrics["refusal_accuracy"] >= 0.95),
        ("Clarification rate", f"{metrics['clarification_rate']:.3f}", "—", True),
        ("p95 latency (s)", f"{metrics['p95_latency_s']:.3f}", "<= 8.0", metrics["p95_latency_s"] <= 8.0),
    ]
    for name, val, target, ok in rows:
        print(f"{name:<22} | {val:<10} | {target:<10} | {'PASS' if ok else 'FAIL'}")

    return metrics


if __name__ == "__main__":
    run_evaluation()
