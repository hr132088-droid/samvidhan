"""Explain step: single Groq API call with timeout, Pydantic validation, and fallback."""

import json
import logging
import os
from typing import Any

from groq import Groq
from openai import OpenAI
from pydantic import BaseModel, ValidationError

from app.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

FALLBACK_EXPLANATION = "Explanation unavailable — please read the quote above."
LANG_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "kn": "Kannada",
    "ta": "Tamil",
    "te": "Telugu",
}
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


def _native_script_instruction(lang: str) -> str:
    code = (lang or "en").strip().lower()
    if code == "en" or code not in LANG_NAMES:
        return ""
    lang_name = LANG_NAMES[code]
    return (
        f"You MUST write the entire Plain-Language Explanation ONLY in {lang_name} "
        "using native script (Devanagari for Hindi, Kannada script for Kannada, "
        "Tamil script for Tamil, Telugu script for Telugu). Do NOT write the explanation in English."
    )


def _build_system_prompt(lang: str = "en") -> str:
    rule = _native_script_instruction(lang)
    return f"{SYSTEM_PROMPT}\n\n{rule}" if rule else SYSTEM_PROMPT


def _build_user_prompt(
    query: str,
    articles: list[dict[str, Any]],
    category: str | None = None,
    lang: str = "en",
) -> str:
    blocks = []
    for art in articles:
        blocks.append(
            f"article_id: {art['article_id']}\n"
            f"title: {art.get('title') or ''}\n"
            f"body: {art.get('body', '')}"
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
    prompt = header + "\n\n---\n\n".join(blocks)
    rule = _native_script_instruction(lang)
    if rule:
        prompt = f"{prompt}\n\nLANGUAGE REQUIREMENT:\n{rule}"
    return prompt


def _call_groq(
    client: Groq,
    model: str,
    query: str,
    articles: list[dict[str, Any]],
    timeout: float,
    category: str | None = None,
    lang: str = "en",
) -> str:
    """Single model call; raises on any failure so the chain can try the next model."""
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": _build_system_prompt(lang)},
            {"role": "user", "content": _build_user_prompt(query, articles, category, lang)},
        ],
        temperature=0.2,
        timeout=timeout,
        response_format={"type": "json_object"},
    )
    return completion.choices[0].message.content or ""


def _call_gemini(
    query: str,
    articles: list[dict[str, Any]],
    timeout: float,
    category: str | None = None,
    lang: str = "en",
) -> str:
    """Fall back to Gemini via OpenAI-compatible endpoint."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set")

    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    client = OpenAI(
        api_key=api_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        timeout=timeout,
    )

    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": _build_system_prompt(lang)},
            {"role": "user", "content": _build_user_prompt(query, articles, category, lang)},
        ],
        temperature=0.2,
    )
    return completion.choices[0].message.content or ""


def generate_explanations(
    query: str,
    articles: list[dict[str, Any]],
    api_key: str | None = None,
    model: str | None = None,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    category: str | None = None,
    lang: str = "en",
) -> dict[str, str]:
    """Call Groq once to explain verified Articles. Returns {article_id: explanation}.

    `category` tailors the framing: for statutory queries the LLM is told the
    Articles are indirect constitutional principles only. Tries the configured
    model first; on model_not_found / decommission / rate-limit it walks the
    fallback chain, caching the first working model. Any hard failure returns
    the fallback map — Quote and Source are still served by the pipeline.
    """
    lang = (lang or "en").strip().lower()
    lang_name = LANG_NAMES.get(lang, "English")
    print(f"[explain] lang={lang} target={lang_name}")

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
        # Fallback to Gemini if API key is available
        if os.getenv("GEMINI_API_KEY"):
            try:
                fallback_content = _call_gemini(query, articles, timeout, category, lang)
                parsed_fallback = ExplanationResponse.model_validate(json.loads(fallback_content))
                valid_ids = {art["article_id"] for art in articles}
                result = dict(fallback_map)
                for item in parsed_fallback.explanations:
                    if item.article_id in valid_ids and item.explanation.strip():
                        result[item.article_id] = item.explanation.strip()
                return result
            except Exception as exc:
                logger.warning("Gemini fallback also failed: %s", exc)
        return fallback_map

    last_error: Exception | None = None
    for candidate in chain:
        for attempt in range(1, RETRY_ATTEMPTS + 1):
            try:
                raw_content = _call_groq(client, candidate, query, articles, timeout, category, lang)
                parsed = ExplanationResponse.model_validate(json.loads(raw_content))
                # Success — cache this model for all subsequent calls
                _WORKING_MODEL = candidate
                valid_ids = {art["article_id"] for art in articles}
                result = dict(fallback_map)
                populated = 0
                for item in parsed.explanations:
                    if item.article_id in valid_ids and item.explanation.strip():
                        result[item.article_id] = item.explanation.strip()
                        populated += 1
                if populated == 0:
                    raise ValueError(f"Empty explanation returned for lang={lang} from model={candidate}")
                return result
            except (json.JSONDecodeError, ValidationError, ValueError) as exc:
                # Model responded with invalid JSON or empty text — retry once with Gemini fallback.
                last_error = exc
                print(f"[explain][ERROR] lang={lang} model={candidate} reason={exc}")
                logger.warning("Invalid/empty response from Groq model %s (lang=%s): %s", candidate, lang, exc)
                if os.getenv("GEMINI_API_KEY"):
                    try:
                        print(f"[explain] Retrying with Gemini fallback for lang={lang}")
                        fallback_content = _call_gemini(query, articles, timeout, category, lang)
                        parsed_fallback = ExplanationResponse.model_validate(json.loads(fallback_content))
                        valid_ids = {art["article_id"] for art in articles}
                        result = dict(fallback_map)
                        for item in parsed_fallback.explanations:
                            if item.article_id in valid_ids and item.explanation.strip():
                                result[item.article_id] = item.explanation.strip()
                        return result
                    except Exception as gexc:
                        print(f"[explain][ERROR] Gemini fallback failed for lang={lang}: {gexc}")
                        logger.warning("Gemini fallback also failed: %s", gexc)
                return fallback_map
            except Exception as exc:
                last_error = exc
                msg = str(getattr(exc, "message", "") or exc)
                # Never assume the exception has a 'body' attribute
                body = getattr(exc, "body", None)
                body_str = ""
                if isinstance(body, dict):
                    body_str = str(body)
                elif body is not None:
                    body_str = str(body)
                msg = msg + (" " + body_str if body_str else "")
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
        # Attempt Gemini fallback if API key is set
        if os.getenv("GEMINI_API_KEY"):
            try:
                fallback_content = _call_gemini(query, articles, timeout, category, lang)
                parsed_fallback = ExplanationResponse.model_validate(json.loads(fallback_content))
                valid_ids = {art["article_id"] for art in articles}
                result = dict(fallback_map)
                for item in parsed_fallback.explanations:
                    if item.article_id in valid_ids and item.explanation.strip():
                        result[item.article_id] = item.explanation.strip()
                return result
            except Exception as exc:
                logger.warning("Gemini fallback also failed: %s", exc)
    return fallback_map
