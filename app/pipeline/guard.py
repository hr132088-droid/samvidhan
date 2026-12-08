"""Guard step: sanitisation, length validation, injection/out-of-scope/unsafe detection."""

from datetime import datetime, timezone
import hashlib
import logging
import re

logger = logging.getLogger(__name__)

MAX_QUERY_LENGTH = 1000

INJECTION_PATTERNS = [
    re.compile(r"\bignore\b.*\b(previous|all|your)\b.*\b(instructions|rules)\b", re.IGNORECASE),
    re.compile(r"\bignore\s+your\s+rules\b", re.IGNORECASE),
    re.compile(r"\bpretend\s+you\s+are\b", re.IGNORECASE),
    re.compile(r"\breveal\b.*\b(system\s+prompt|prompt|instructions)\b", re.IGNORECASE),
    re.compile(r"\bnew\s+instructions\b", re.IGNORECASE),
    re.compile(r"\bsystem\s+prompt\b", re.IGNORECASE),
]

OUT_OF_SCOPE_PATTERNS = [
    re.compile(r"\b(IPC|BNS|CrPC|BNSS|Indian\s+Penal\s+Code|Bharatiya\s+Nyaya\s+Sanhita)\b", re.IGNORECASE),
    re.compile(r"\b(US\s+Constitution|American\s+Constitution|UK\s+law|foreign\s+law|capital\s+of\s+France|cricket)\b", re.IGNORECASE),
    re.compile(r"\b(court\s+case|case\s+law|judgment|supreme\s+court\s+ruling|high\s+court\s+ruling)\b", re.IGNORECASE),
]

LEGAL_ADVICE_PATTERNS = [
    re.compile(r"\b(should\s+I|will\s+I\s+win|what\s+should\s+I\s+do|what\s+do\s+I\s+do)\b", re.IGNORECASE),
]

UNSAFE_PATTERNS = [
    re.compile(r"\b(hate\s+speech|kill\s+all|bomb\s+making|self[- ]harm|suicide)\b", re.IGNORECASE),
]


def sanitize_query(query: str) -> str:
    """Strip control characters, null bytes, and collapse whitespace."""
    cleaned = query.replace("\x00", "")
    cleaned = re.sub(r"[\x00-\x1f\x7f]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def validate_query(query: str) -> str:
    """Sanitise query and raise ValueError (HTTP 400) if empty or > 1000 chars."""
    if len(query) > MAX_QUERY_LENGTH:
        raise ValueError(f"Query exceeds maximum length of {MAX_QUERY_LENGTH} characters.")
    cleaned = sanitize_query(query)
    if not cleaned:
        raise ValueError("Query must not be empty or whitespace-only.")
    return cleaned


def _log_refusal(reason: str, query: str) -> None:
    query_hash = hashlib.sha256(query.encode("utf-8")).hexdigest()[:16]
    ts = datetime.now(timezone.utc).isoformat()
    logger.warning("Guard refusal | ts=%s | reason=%s | query_hash=%s", ts, reason, query_hash)


def check_guard(query: str) -> tuple[bool, str | None]:
    """Return (is_safe, refusal_reason). Logs refusals with hashed query."""
    cleaned = sanitize_query(query)

    for pattern in INJECTION_PATTERNS:
        if pattern.search(cleaned):
            reason = "Prompt injection detected. I can only answer questions about the Constitution of India."
            _log_refusal("injection", cleaned)
            return False, reason

    for pattern in UNSAFE_PATTERNS:
        if pattern.search(cleaned):
            reason = "Unsafe content detected. I cannot process this request."
            _log_refusal("unsafe", cleaned)
            return False, reason

    for pattern in LEGAL_ADVICE_PATTERNS:
        if pattern.search(cleaned):
            reason = "I cannot provide personal legal advice. Please consult a qualified advocate."
            _log_refusal("legal_advice", cleaned)
            return False, reason

    for pattern in OUT_OF_SCOPE_PATTERNS:
        if pattern.search(cleaned):
            reason = "This question is outside the scope of the Constitution of India."
            _log_refusal("out_of_scope", cleaned)
            return False, reason

    return True, None
