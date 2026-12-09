"""Query expansion for SQLite-FTS5-only retrieval.

No vector embeddings — instead, the raw user query is expanded into
constitutional search terms before hitting FTS5:

1. LOCAL (always, zero cost): regex extraction of Article numbers, Part
   references, and legal-keyword mapping (everyday language → constitutional
   vocabulary, e.g. "police arrested" → "arrest detention").
2. GROQ (one small call, optional): asks the LLM to return exact Article
   numbers and legal keywords for the query. Falls back to local extraction
   on any failure — retrieval never depends on the LLM being up.

Output: an expanded query string + extracted Article IDs, consumed by
app/pipeline/retrieve.py.
"""

import json
import logging
import os
import re
from typing import Any

from groq import Groq

logger = logging.getLogger(__name__)

# ── Local expansion rules ───────────────────────────────────────────────

ARTICLE_ID_RE = re.compile(r"\b(?:Article|Art\.?)\s*(\d+[A-Z]*)\b", re.IGNORECASE)
PART_REF_RE = re.compile(
    r"\bPart\s+([IVXLC]+[A-Z]?)\b|\b(Fundamental\s+Rights|Directive\s+Principles|"
    r"Fundamental\s+Duties|Union\s+and\s+its\s+Territory|Citizenship|Emergency\s+Provisions)\b",
    re.IGNORECASE,
)

# Everyday language → constitutional vocabulary (the recall bridge).
# Keys are lowercase regex fragments; values are FTS5 terms to append.
SYNONYM_MAP: list[tuple[str, list[str]]] = [
    (r"police|arrest|detain|custody|jail|prison", ["arrest", "detention", "custody"]),
    (r"kill|life|die|death|alive", ["life", "personal liberty"]),
    (r"equal|discriminat|caste|untouchab|gender|sex", ["equality", "discrimination", "untouchability"]),
    (r"speech|express|opinion|media|press|write", ["freedom of speech", "expression"]),
    (r"religio|pray|worship|faith|temple|mosque|church", ["religion", "conscience", "worship"]),
    (r"assemble|protest|march|rally", ["assembly"]),
    (r"union|associat|club|group|party", ["association"]),
    (r"move|travel|reside|settle|live\s+anywhere", ["movement", "residence"]),
    (r"job|employ|work|profession|trade|business|occupation", ["profession", "occupation", "public employment"]),
    (r"educat|school|college|study|student|teacher", ["education", "Right to education"]),
    (r"propert|land|house|home|acqui", ["property", "acquisition"]),
    (r"vote|elect|election|ballot|mp|mla|parliament", ["election", "universal adult suffrage"]),
    (r"court|judge|judg|case|writ|supreme", ["judiciary", "writ", "Supreme Court"]),
    (r"president|prime\s+minister|minister|cabinet", ["President", "Council of Ministers"]),
    (r"state|government|govt|authority|administration", ["State", "Government"]),
    (r"minorit|language|culture|script", ["minorities", "language", "culture"]),
    (r"child|children|kid|minor", ["children", "child labour"]),
    (r"slaver|traffick|force(d)?\s+labour|exploit", ["traffic in human beings", "forced labour"]),
    (r"amend|change|modif|revis", ["amendment of the Constitution"]),
    (r"emergen|president'?s?\s+rule|breakdown", ["Emergency", "Proclamation of Emergency"]),
    (r"duty|obligation|responsib", ["Fundamental Duties"]),
    (r"right(s)?|freedom|libert", ["Fundamental Rights"]),
]

def _groq_expansion_enabled() -> bool:
    """Read the toggle at call time so tests can flip it via monkeypatch/env."""
    return os.getenv("GROQ_EXPANSION", "1") == "1"
EXPANSION_MODEL = os.getenv("GROQ_EXPANSION_MODEL", "openai/gpt-oss-20b")
EXPANSION_TIMEOUT = float(os.getenv("GROQ_EXPANSION_TIMEOUT", "15.0"))

EXPANSION_SYSTEM_PROMPT = """You are a query-expansion assistant for the Constitution of India.
Given a user's question, return ONLY valid JSON with this exact schema:
{
  "article_ids": ["14", "21A"],
  "keywords": ["equality before law", "prohibition of discrimination"]
}
Rules:
1. article_ids: exact Article numbers likely relevant (numbers, optionally letter-suffixed). Empty list if none are certain.
2. keywords: 3-6 constitutional search phrases using the Constitution's own vocabulary (e.g. "protection of life and personal liberty", not "right to live").
3. Never invent Article numbers you are not confident exist.
4. Output raw JSON only — no markdown fences, no extra keys."""


def extract_article_ids_local(query: str) -> list[str]:
    """Extract explicit Article references from the query text."""
    seen: set[str] = set()
    ids: list[str] = []
    for m in ARTICLE_ID_RE.finditer(query):
        aid = m.group(1).upper()
        if aid not in seen:
            seen.add(aid)
            ids.append(aid)
    return ids


def expand_local(query: str) -> dict[str, Any]:
    """Local, zero-cost expansion: synonyms + Part refs + Article IDs."""
    extra_terms: list[str] = []
    for pattern, terms in SYNONYM_MAP:
        if re.search(pattern, query, re.IGNORECASE):
            extra_terms.extend(terms)

    part_matches = PART_REF_RE.findall(query)
    part_terms = [p for tup in part_matches for p in tup if p]

    return {
        "article_ids": extract_article_ids_local(query),
        "keywords": list(dict.fromkeys(extra_terms))[:6],
        "part_terms": [t for t in dict.fromkeys(part_terms)],
    }


def expand_with_groq(query: str) -> dict[str, Any] | None:
    """One small Groq call to extract Article IDs + constitutional keywords.

    Returns None on any failure — callers must fall back to expand_local().
    """
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    try:
        client = Groq(api_key=key, timeout=EXPANSION_TIMEOUT)
        completion = client.chat.completions.create(
            model=EXPANSION_MODEL,
            messages=[
                {"role": "system", "content": EXPANSION_SYSTEM_PROMPT},
                {"role": "user", "content": query},
            ],
            temperature=0.0,
            response_format={"type": "json_object"},
        )
        raw = completion.choices[0].message.content or ""
        data = json.loads(raw)
        article_ids = [str(a).upper() for a in data.get("article_ids", []) if a]
        keywords = [str(k) for k in data.get("keywords", []) if k]
        if not article_ids and not keywords:
            return None
        return {"article_ids": article_ids, "keywords": keywords}
    except Exception as exc:
        logger.warning("Groq query expansion failed (falling back to local): %s", exc)
        return None


def expand_query(query: str, use_groq: bool | None = None) -> dict[str, Any]:
    """Full expansion: local rules merged with Groq extraction (best effort).

    Returns:
        {
          "article_ids": [...],       # union of local + Groq Article IDs
          "expanded_query": "...",    # original query + synonym terms
        }
    """
    local = expand_local(query)
    article_ids = list(local["article_ids"])
    extra_terms: list[str] = list(local["keywords"])

    groq_enabled = _groq_expansion_enabled() if use_groq is None else use_groq
    if groq_enabled:
        groq = expand_with_groq(query)
        if groq:
            for aid in groq["article_ids"]:
                if aid not in article_ids:
                    article_ids.append(aid)
            for kw in groq["keywords"]:
                if kw.lower() not in [t.lower() for t in extra_terms]:
                    extra_terms.append(kw)

    # Build the expanded FTS query text: original + mapped terms, deduped
    parts = [query]
    seen_lower = {w.lower() for w in query.split()}
    for term in extra_terms:
        if term.lower() not in seen_lower:
            parts.append(term)
            seen_lower.update(term.lower().split())

    return {
        "article_ids": article_ids,
        "expanded_query": " ".join(parts),
    }
