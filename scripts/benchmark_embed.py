"""Benchmark single-query embedding latency on CPU (AC-09-2)."""

import time

from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"


def main() -> None:
    model = TextEmbedding(model_name=MODEL_NAME)
    # Warm-up
    list(model.embed(["warm up query"]))

    query = "The police arrested my brother without telling us why"
    start = time.perf_counter()
    vec = list(model.embed([query]))[0]
    elapsed_ms = (time.perf_counter() - start) * 1000
    print(f"Model: {MODEL_NAME}, dims: {len(vec)}, latency: {elapsed_ms:.2f} ms")


if __name__ == "__main__":
    main()
