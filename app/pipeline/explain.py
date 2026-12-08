"""Explain step: single Groq API call with 10s timeout, Pydantic validation, and fallback."""

import json
import logging
import os
from typing import Any

from groq import Groq
from pydantic import BaseModel, ValidationError

from app.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

FALLBACK_EXPLANATION = "Explanation unavailable — please read the quote above."
DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
DEFAULT_TIMEOUT_SECONDS = float(os.getenv("GROQ_TIMEOUT_SECONDS", "10.0"))


class ArticleExplanation(BaseModel):
    article_id: str
    explanation: str


class ExplanationResponse(BaseModel):
    explanations: list[ArticleExplanation]


def _build_user_prompt(query: str, articles: list[dict[str, Any]]) -> str:
    blocks = []
    for art in articles:
        blocks.append(
            f"article_id: {art['article_id']}\n"
            f"title: {art.get('title') or ''}\n"
            f"body: {art['body']}"
        )
    return f"User question: {query}\n\nVerified Articles:\n" + "\n\n---\n\n".join(blocks)


def generate_explanations(
    query: str,
    articles: list[dict[str, Any]],
    api_key: str | None = None,
    model: str = DEFAULT_GROQ_MODEL,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, str]:
    """Call Groq once to explain verified Articles. Returns {article_id: explanation}."""
    fallback_map = {art["article_id"]: FALLBACK_EXPLANATION for art in articles}
    key = api_key or os.getenv("GROQ_API_KEY")
    if not key or not articles:
        return fallback_map

    try:
        client = Groq(api_key=key, timeout=timeout)
        completion = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_prompt(query, articles)},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        raw_content = completion.choices[0].message.content or ""
        parsed = ExplanationResponse.model_validate(json.loads(raw_content))
        valid_ids = {art["article_id"] for art in articles}
        result = dict(fallback_map)
        for item in parsed.explanations:
            if item.article_id in valid_ids and item.explanation.strip():
                result[item.article_id] = item.explanation.strip()
        return result
    except (json.JSONDecodeError, ValidationError) as exc:
        logger.warning("Invalid Groq JSON response: %s", exc)
        return fallback_map
    except Exception as exc:
        logger.warning("Groq API call failed: %s", exc)
        return fallback_map
