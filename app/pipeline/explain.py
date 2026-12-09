"""Explain step: single Groq API call with timeout, Pydantic validation, and fallback."""

import json
import logging
import os
from typing import Any

from groq import Groq
from pydantic import BaseModel, ValidationError

from app.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

FALLBACK_EXPLANATION = "Explanation unavailable — please read the quote above."
DEFAULT_TIMEOUT_SECONDS = float(os.getenv("GROQ_TIMEOUT_SECONDS", "30.0"))
RETRY_ATTEMPTS = 2  # one retry on transient connection/timeout errors

# Groq has decommissioned several llama models. Try the configured model
# first, then fall back through known-current free-tier models.
PRIMARY_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
MODEL_FALLBACK_CHAIN = [
    PRIMARY_MODEL,
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-specdec",
]

# Once a model is proven to work, cache it so subsequent calls skip the
# dead models in the chain (saves 2 round-trips of latency per query).
_WORKING_MODEL: str | None = None


class ArticleExplanation(BaseModel):
    article_id: str
    explanation: str


class ExplanationResponse(BaseModel):
    explanations: list[ArticleExplanation]


def _build_user_prompt(
    query: str,
    articles: list[dict[str, Any]],
    category: str | None = None,
) -> str:
    blocks = []
    for art in articles:
        blocks.append(
            f"article_id: {art['article_id']}\n"
            f"title: {art.get('title') or ''}\n"
            f"body: {art['body']}"
        )
    header = f"User question: {query}\n\nVerified Articles:\n"
    if category == "statutory_non_constitutional":
        header = (
            f"User question: {query}\n\n"
            "Context: this matter is mainly governed by statutory law, not the "
            "Constitution. The Articles below are the ONLY indirect constitutional "
            "principles that genuinely apply. Explain them strictly as indirect "
            "protections — do not suggest they directly govern the statutory issue.\n\n"
            "Verified Articles:\n"
        )
    return header + "\n\n---\n\n".join(blocks)


def _call_groq(
    client: Groq,
    model: str,
    query: str,
    articles: list[dict[str, Any]],
    timeout: float,
    category: str | None = None,
) -> str:
    """Single model call; raises on any failure so the chain can try the next model."""
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_prompt(query, articles, category)},
        ],
        temperature=0.2,
        timeout=timeout,
        response_format={"type": "json_object"},
    )
    return completion.choices[0].message.content or ""


def generate_explanations(
    query: str,
    articles: list[dict[str, Any]],
    api_key: str | None = None,
    model: str | None = None,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    category: str | None = None,
) -> dict[str, str]:
    """Call Groq once to explain verified Articles. Returns {article_id: explanation}.

    `category` tailors the framing: for statutory queries the LLM is told the
    Articles are indirect constitutional principles only. Tries the configured
    model first; on model_not_found / decommission / rate-limit it walks the
    fallback chain, caching the first working model. Any hard failure returns
    the fallback map — Quote and Source are still served by the pipeline.
    """
    fallback_map = {art["article_id"]: FALLBACK_EXPLANATION for art in articles}
    key = api_key or os.getenv("GROQ_API_KEY")
    if not key or not articles:
        return fallback_map

    global _WORKING_MODEL
    chain = []
    if _WORKING_MODEL:
        chain.append(_WORKING_MODEL)
    if model:
        chain.append(model)
    chain.extend(m for m in MODEL_FALLBACK_CHAIN if m not in chain)

    try:
        client = Groq(api_key=key, timeout=timeout)
    except Exception as exc:
        logger.warning("Groq client init failed: %s", exc)
        return fallback_map

    last_error: Exception | None = None
    for candidate in chain:
        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                raw_content = _call_groq(client, candidate, query, articles, timeout, category)
                parsed = ExplanationResponse.model_validate(json.loads(raw_content))
                # Success — cache this model for all subsequent calls
                _WORKING_MODEL = candidate
                valid_ids = {art["article_id"] for art in articles}
                result = dict(fallback_map)
                for item in parsed.explanations:
                    if item.article_id in valid_ids and item.explanation.strip():
                        result[item.article_id] = item.explanation.strip()
                return result
            except (json.JSONDecodeError, ValidationError) as exc:
                # Model responded but output was invalid — do not retry,
                # a different model won't fix our prompt contract.
                logger.warning("Invalid JSON from Groq model %s: %s", candidate, exc)
                return fallback_map
            except Exception as exc:
                last_error = exc
                msg = str(exc)
                transient = "timed out" in msg or "Connection error" in msg or "429" in msg
                if "model_not_found" in msg or "decommission" in msg.lower():
                    logger.warning("Groq model %s unavailable, trying next: %s", candidate, exc)
                    break  # dead model — move to next candidate
                if transient and attempt < RETRY_ATTEMPTS:
                    logger.warning("Groq transient error (attempt %d) with %s, retrying: %s",
                                   attempt, candidate, exc)
                    continue  # retry same model
                logger.warning("Groq call with %s failed: %s", candidate, exc)
                break  # give up on this model, try next in chain

    if last_error:
        logger.warning("All Groq models failed. Last error: %s", last_error)
    return fallback_map
