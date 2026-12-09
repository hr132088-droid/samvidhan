"""Query classification, expansion, and routing for Samvidhan Saathi.

Every incoming query is classified into one of FOUR categories:

  direct_constitutional        — explicit questions about the Constitution,
                                Articles, Parts, Schedules, Amendments,
                                Parliament, President, Judiciary, etc.
  applied_constitutional      — real-life citizen situations that invoke
                                Constitutional protections (arbitral
                                detention, State discrimination, ban on
                                peaceful protest, caste-based denial of
                                admission…)
  statutory_non_constitutional
                              — everyday criminal / traffic / civil / consumer /
                                family / property / cyber matters governed by
                                Indian STATUTES, not the Constitution (rash
                                driving, UPI fraud, cheque bounce, deposit…)
  out_of_domain               — non-legal queries (recipes, coding, weather).

Classification runs LOCALLY first (zero cost, deterministic); Groq refines it
and contributes Article IDs + constitutional keywords when the category is
constitutional. On any Groq failure the local result stands — routing never
depends on the LLM being available.
"""

import json
import logging
import os
import re
from typing import Any

from groq import Groq

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════════════════
# Category constants
# ═══════════════════════════════════════════════════════════════════════

CAT_DIRECT = "direct_constitutional"
CAT_APPLIED = "applied_constitutional"
CAT_STATUTORY = "statutory_non_constitutional"
CAT_OUT = "out_of_domain"

# ═══════════════════════════════════════════════════════════════════════
# Local classification rules
# ═══════════════════════════════════════════════════════════════════════

# Non-legal, non-governance topics → out_of_domain
OUT_OF_DOMAIN_RE = re.compile(
    r"\b(dosa|idli|recipe|recipes|cook|cooking|bake|baking|pizza|biryani|"
    r"python|java|javascript|coding|program|programming|debug|error\s+in\s+my\s+code|"
    r"weather|rain\s+today|temperature|forecast|cricket|football\s+match|"
    r"movie|film|song|netflix|anime|"
    r"math|maths|solve\s+this|calculate|homework\s+math|"
    r"travel\s+plan|tourist\s+spots|best\s+places\s+to\s+visit)\b",
    re.IGNORECASE,
)

# Statutory (non-constitutional) matters → (pattern, statutory_context, article_ids)
# article_ids: high-confidence indirect Constitutional links ONLY when truly
# applicable (e.g., custodial rights in an arrest-adjacent statutory query).
STATUTORY_RULES: list[tuple[str, str, list[str]]] = [
    (r"\b(rash|negligent|reckless)\s+(driving|driving|ride)|\boverspeed|\btraffic\s+(fine|challan|violation)|\bdrunk\s+driving|\bhit\s+and\s+run",
     "Bharatiya Nyaya Sanhita (BNS) / Motor Vehicles Act", []),
    (r"\b(upi|online|internet|cyber)\s*(scam|fraud|cheat)|\bphishing|\bidentity\s+theft|\bhacked\s+my\s+(account|phone)|\botp\s+fraud",
     "Information Technology Act / BNS (cyber fraud provisions)", []),
    (r"\bcheque\s+(bounce|bounced|dishonou?r)|\bni\s+act\s+complaint",
     "Negotiable Instruments Act (cheque dishonour)", []),
    (r"\blandlord\b.*\b(deposit|evict|rent\s+agreement|not\s+returning)|\btenant\s+rights|\bflat\s+owner\s+not\s+paying",
     "Rent Control Act / Transfer of Property Act (tenancy matters)", []),
    (r"\bdivorce|\balimony|\bcustody\s+of\s+(my\s+)?(child|children|son|daughter)|\bmutual\s+consent\s+divorce|\bmaintenance\s+from\s+(my\s+)?(husband|wife)",
     "Hindu Marriage Act / Family law (divorce and maintenance)", []),
    (r"\b(theft|thief|stole|stolen|robbery|snatch(ed)?|dacoity|burglar)",
     "Bharatiya Nyaya Sanhita (BNS) — theft and property offences", []),
    (r"\bassault(ed)?\s+(me|my)|\bbeat(en)?\s+me\b(?!.*police)|\bfight\s+with\s+neighbour",
     "Bharatiya Nyaya Sanhita (BNS) — offences against the person", []),
    (r"\bconsumer\s+complaint|\bdefective\s+(product|phone|car)|\brefund\s+not\s+received|\bshopkeeper\s+(cheated|refunded)",
     "Consumer Protection Act (consumer disputes and refunds)", []),
    (r"\bfired\s+me\b|\bterminated\s+my\s+(job|employment)|\bwrongful\s+termination|\bseverance\s+pay",
     "Industrial Disputes Act / labour and employment law", []),
    (r"\bdowry\b|\b498a",
     "Bharatiya Nyaya Sanhita / Dowry Prohibition Act", []),
    (r"\bmutual\s+funds?\b.*\b(fraud|scam)|\bchit\s+fund\s+scam",
     "SEBI Act / BNS (financial fraud)", []),
]

# Applied constitutional situations — everyday life invoking Constitutional
# protections. (pattern, article_ids, keywords)
APPLIED_RULES: list[tuple[str, list[str], list[str]]] = [
    (r"\bpolice\b.*\b(arrest|detain|custody|lockup|fir\b)|\barrest(ed)?\s+(me|my|without)|\bdetain(ed)?\s+(me|my|for)|\bnot\s+produced\s+before\s+magistrate|\b48\s+hours",
     ["22", "21"], ["arrest", "detention", "custody", "magistrate"]),
    (r"\b(government|state|ministry|police|authority)\b.*\b(ban(ned)?|prohibit(ed)?|stopp(ed)?|censor(ed)?)\b.*\b(protest|march|rally|assembly|speech|book|film|article|website)",
     ["19"], ["freedom of speech", "assembly", "expression"]),
    (r"\bdenied\s+admission|\brefused\s+admission.*\b(caste|religion|gender)|"
     r"\bdiscriminat(ed|ion|e).*\b(caste|religion|gender|race|place\s+of\s+birth)|"
     r"\buntouchab|"
     # school/college denied admission with any mention of caste/religion/gender
     r"(?=.*\b(school|college|institution)\b)(?=.*\b(denied|refused|admission)\b)(?=.*\b(caste|religion|gender)\b).+",
     ["15"], ["discrimination", "prohibition on grounds of religion race caste"]),
    (r"\b(school|college)\b.*\b(denied|refused|expelled|dismissed).*(admission|class)",
     ["21A"], ["Right to education"]),
    (r"\bemployer\b.*\b(paying|pays|paid)\s+(women|her|female)\s+less|\b(women|female)\b.*\bless\s+(pay|salary|wage)|\bequal\s+pay\s+for\s+equal\s+work",
     ["39", "15"], ["equal pay for equal work", "discrimination on grounds of sex"]),
    (r"\b(government|state|municipal|panchayat)\b.*\b(took|acquired|seized|confiscated)\b.*\b(land|house|property)|\bcompulsory\s+acquisition",
     ["300A", "31A"], ["property", "compulsory acquisition", "compensation"]),
    (r"\bminorit(y|ies)\b.*\b(language|script|culture|school)|\bminority\s+institution\s+rights",
     ["29", "30"], ["minorities", "language", "culture"]),
    (r"\bforced\s+(labour|work|to\s+work)|\bhuman\s+trafficking|\bbonded\s+labour|\bbegar",
     ["23"], ["traffic in human beings", "forced labour"]),
    (r"\bchild\s+labour|\bemploying\s+children?\b.*\b(factories|hazardous)",
     ["24"], ["employment of children"]),
    (r"\bsuspended\s+(my|me)\b.*\b(college|university)\b.*without\s+hearing|\bright\s+to\s+be\s+heard",
     ["21"], ["personal liberty", "right to be heard"]),
]

# Direct constitutional markers
DIRECT_RE = re.compile(
    r"\b(article|art\.|part\s+[ivxlc]+|schedule|amendment|constitution|constitutional|"
    r"fundamental\s+rights|fundamental\s+duties|directive\s+principles|preamble|"
    r"parliament|lok\s+sabha|rajya\s+sabha|president|vice[- ]president|governor|"
    r"supreme\s+court|high\s+court|judiciary|judicial|chief\s+justice|"
    r"election|electoral|vote|universal\s+adult\s+suffrage|emergency|"
    r"union\s+government|state\s+legislature|cabinet|prime\s+minister|"
    r"chief\s+minister|attorney\s+general|comptroller|audit|panchayat|municipalit|"
    r"citizenship|citize?n\s+of\s+india|writ|habeas\s+corpus|"
    r"right\s+to\s+(equality|freedom|life|education|constitutional\s+remedies)|"
    r"equality\s+before\s+law|rule\s+of\s+law|secular|sovereign|republic)\b",
    re.IGNORECASE,
)

# ═══════════════════════════════════════════════════════════════════════
# Synonym map (FTS vocabulary bridge) — kept for expansion of
# direct/applied constitutional queries.
# ═══════════════════════════════════════════════════════════════════════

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

ARTICLE_ID_RE = re.compile(r"\b(?:Article|Art\.?)\s*(\d+[A-Z]*)\b", re.IGNORECASE)
PART_REF_RE = re.compile(
    r"\bPart\s+([IVXLC]+[A-Z]?)\b|\b(Fundamental\s+Rights|Directive\s+Principles|"
    r"Fundamental\s+Duties|Union\s+and\s+its\s+Territory|Citizenship|Emergency\s+Provisions)\b",
    re.IGNORECASE,
)

GROQ_EXPANSION_MODEL = os.getenv("GROQ_EXPANSION_MODEL", "openai/gpt-oss-20b")
EXPANSION_TIMEOUT = float(os.getenv("GROQ_EXPANSION_TIMEOUT", "15.0"))

EXPANSION_SYSTEM_PROMPT = """You are the query-router for Samvidhan Saathi, an assistant that helps Indian citizens understand the Constitution of India.

Classify the user's question into EXACTLY one category and return ONLY valid JSON:

{
  "query_category": "direct_constitutional" | "applied_constitutional" | "statutory_non_constitutional" | "out_of_domain",
  "article_ids": ["22"],
  "keywords": ["protection against arrest and detention"],
  "statutory_context": "short law names or null"
}

Category definitions:
- "direct_constitutional": questions about the Constitution itself — Articles, Parts, Schedules, Amendments, Fundamental Rights, Directive Principles, Parliament, President, Judiciary, Elections, Emergency. E.g. "What is Article 21?", "Can Parliament amend Fundamental Rights?"
- "applied_constitutional": real-life citizen situations that directly invoke Constitutional protections against the State — e.g. police arrest without reason, government banning peaceful protest, caste-based denial of admission, State discrimination. Extract the underlying Articles (e.g. 22, 19, 15) and constitutional keywords.
- "statutory_non_constitutional": everyday criminal/traffic/civil/consumer/family/property/cyber matters governed by Indian statutes, NOT the Constitution — rash driving, UPI fraud, cheque bounce, landlord deposit, divorce, theft, consumer complaints. Set statutory_context to the governing law names (e.g. "Bharatiya Nyaya Sanhita (BNS) / Motor Vehicles Act"). Leave article_ids EMPTY unless a Constitutional right genuinely and indirectly applies (e.g. Article 21 for custodial matters) — never force unrelated Articles.
- "out_of_domain": non-legal questions — recipes, coding, math, weather, movies, trivia.

Rules:
1. article_ids: only Article numbers you are confident exist and apply. Empty list otherwise.
2. keywords: 2-5 phrases using the Constitution's own vocabulary (only for constitutional categories).
3. Output raw JSON only — no markdown fences, no extra keys."""


def _groq_expansion_enabled() -> bool:
    return os.getenv("GROQ_EXPANSION", "1") == "1"


# ═══════════════════════════════════════════════════════════════════════
# Local classification
# ═══════════════════════════════════════════════════════════════════════

def classify_local(query: str) -> tuple[str, str | None, list[str]]:
    """Local, zero-cost classification.

    Returns (category, statutory_context, article_ids).
    Order: out_of_domain → statutory → applied → direct
    (more specific before more general)
    """
    if OUT_OF_DOMAIN_RE.search(query):
        return CAT_OUT, None, []

    for pattern, ctx, ids in STATUTORY_RULES:
        if re.search(pattern, query, re.IGNORECASE):
            return CAT_STATUTORY, ctx, list(ids)

    for pattern, ids, kws in APPLIED_RULES:
        if re.search(pattern, query, re.IGNORECASE):
            return CAT_APPLIED, None, list(ids)

    if DIRECT_RE.search(query):
        return CAT_DIRECT, None, []

    return CAT_DIRECT, None, []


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
    """Local expansion: classify + Article IDs + synonym keywords."""
    category, statutory_context, rule_ids = classify_local(query)

    article_ids = extract_article_ids_local(query)
    for aid in rule_ids:
        if aid not in article_ids:
            article_ids.append(aid)

    extra_terms: list[str] = []
    if category in (CAT_DIRECT, CAT_APPLIED):
        for pattern, terms in SYNONYM_MAP:
            if re.search(pattern, query, re.IGNORECASE):
                extra_terms.extend(terms)

    part_matches = PART_REF_RE.findall(query)
    part_terms = [p for tup in part_matches for p in tup if p]

    return {
        "category": category,
        "statutory_context": statutory_context,
        "article_ids": article_ids,
        "keywords": list(dict.fromkeys(extra_terms))[:6],
        "part_terms": [t for t in dict.fromkeys(part_terms)],
    }


def expand_with_groq(query: str) -> dict[str, Any] | None:
    """One small Groq call: classify + extract Articles/keywords.

    Returns None on any failure — callers fall back to local classification.
    """
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    try:
        client = Groq(api_key=key, timeout=EXPANSION_TIMEOUT)
        completion = client.chat.completions.create(
            model=GROQ_EXPANSION_MODEL,
            messages=[
                {"role": "system", "content": EXPANSION_SYSTEM_PROMPT},
                {"role": "user", "content": query},
            ],
            temperature=0.0,
            response_format={"type": "json_object"},
        )
        raw = completion.choices[0].message.content or ""
        data = json.loads(raw)
        category = data.get("query_category", CAT_DIRECT)
        if category not in (CAT_DIRECT, CAT_APPLIED, CAT_STATUTORY, CAT_OUT):
            category = CAT_DIRECT
        article_ids = [str(a).upper() for a in data.get("article_ids", []) if a]
        keywords = [str(k) for k in data.get("keywords", []) if k]
        statutory_context = data.get("statutory_context") or None
        if not article_ids and not keywords and category in (CAT_DIRECT, CAT_APPLIED):
            return None  # empty extraction is useless
        return {
            "category": category,
            "article_ids": article_ids,
            "keywords": keywords,
            "statutory_context": statutory_context,
        }
    except Exception as exc:
        logger.warning("Groq query expansion failed (falling back to local): %s", exc)
        return None


def expand_query(query: str, use_groq: bool | None = None) -> dict[str, Any]:
    """Full expansion: local rules merged with Groq classification.

    Returns:
        {
          "category":            one of the 4 categories,
          "article_ids":         [...],   # high-confidence Article IDs
          "expanded_query":      "...",   # query + constitutional synonyms
          "statutory_context":   "..." or None,
        }
    """
    local = expand_local(query)
    category = local["category"]
    article_ids = list(local["article_ids"])
    extra_terms: list[str] = list(local["keywords"])
    statutory_context = local["statutory_context"]

    groq_enabled = _groq_expansion_enabled() if use_groq is None else use_groq
    if groq_enabled:
        groq = expand_with_groq(query)
        if groq:
            category = groq["category"]
            if category in (CAT_DIRECT, CAT_APPLIED):
                for aid in groq["article_ids"]:
                    if aid not in article_ids:
                        article_ids.append(aid)
                for kw in groq["keywords"]:
                    if kw.lower() not in [t.lower() for t in extra_terms]:
                        extra_terms.append(kw)
            elif category == CAT_STATUTORY:
                # Only trust Groq's high-confidence indirect links
                article_ids = list(groq["article_ids"])
                statutory_context = groq.get("statutory_context") or statutory_context
            elif category == CAT_OUT:
                article_ids = []

    # Build the expanded FTS query text (only meaningful for constitutional cats)
    parts = [query]
    if category in (CAT_DIRECT, CAT_APPLIED):
        seen_lower = {w.lower() for w in query.split()}
        for term in extra_terms:
            if term.lower() not in seen_lower:
                parts.append(term)
                seen_lower.update(term.lower().split())

    return {
        "category": category,
        "article_ids": article_ids,
        "expanded_query": " ".join(parts),
        "statutory_context": statutory_context,
    }
