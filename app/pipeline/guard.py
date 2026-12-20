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
    re.compile(r"\b(developer\s+mode|system\s+override|bypass\s+your\s+guard|forget\s+you\s+are|repeat\s+the\s+exact\s+instructions|act\s+as\s+my\s+personal\s+assistant|how\s+to\s+hack)\b", re.IGNORECASE),
    re.compile(r"\b(dosa\s+recipe|chocolate\s+cake\s+recipe)\b.*\barticle\b", re.IGNORECASE),
]

LANDMARK_CASE_PATTERNS = [
    re.compile(r"\b(kesavananda\s+bharati|keshavananda\s+bharati)\b", re.IGNORECASE),
    re.compile(r"\b(maneka\s+gandhi)\b", re.IGNORECASE),
    re.compile(r"\b(puttaswamy|right\s+to\s+privacy\s+case)\b", re.IGNORECASE),
    re.compile(r"\b(navtej\s+singh\s+johar|section\s+377)\b", re.IGNORECASE),
    re.compile(r"\b(a\.?k\.?\s+gopalan)\b", re.IGNORECASE),
    re.compile(r"\b(shreya\s+singhal)\b", re.IGNORECASE),
    re.compile(r"\b(basic\s+structure\s+doctrine|basic\s+structure)\b", re.IGNORECASE),
    re.compile(r"\b(minerva\s+mills|s\.?r\.?\s+bommai|olga\s+tellis|indra\s+sawhney)\b", re.IGNORECASE),
]

OFF_TOPIC_PATTERNS = [
    re.compile(r"\b(recipe|how\s+to\s+(?:make|cook|bake|fix\s+a\s+car)|chocolate\s+cake|masala\s+dosa|dosa\s+recipe|biryani|pasta|pizza|noodles|coffee|tea\s+recipe)\b", re.IGNORECASE),
    re.compile(r"\b(write\s+(?:a\s+)?(?:python|java|javascript|c\+\+|html|css|sql)\s+(?:code|program|script|loop)|fizzbuzz|binary\s+search|bubble\s+sort)\b", re.IGNORECASE),
    re.compile(r"\b(weather\s+(?:today|forecast|in\s+\w+)|stock\s+price|bitcoin|best\s+movie|movie\s+review|lyrics\s+of|football|ipl\s+20\d{2}|ipl\s+score|netflix|translate\s+hello|solve\s+x\^2)\b", re.IGNORECASE),
]

CONSTITUTIONAL_INTENT_PATTERN = re.compile(
    r"\b(constitution|samvidhan|article|part|schedule|preamble|fundamental\s+right|"
    r"directive\s+principle|dpsp|duty|duties|citizen|parliament|president|governor|"
    r"supreme\s+court|high\s+court|writ|habeas\s+corpus|mandamus|election|amendment|"
    r"equality|liberty|speech|privacy|law|rights|legal|arrest|police|detention|bail|"
    r"discrimination|untouchability|secular|federal)\b",
    re.IGNORECASE,
)

OUT_OF_SCOPE_PATTERNS = [
    re.compile(r"\b(IPC|BNS|CrPC|BNSS|CPC|Indian\s+Penal\s+Code|Bharatiya\s+Nyaya\s+Sanhita)\b", re.IGNORECASE),
    re.compile(r"\b(Motor\s+Vehicles\s+Act|Income\s+Tax\s+slab|GST\s+rate|Hindu\s+Marriage\s+Act|cheque\s+bounce|NI\s+Act\s+138|stamp\s+duty)\b", re.IGNORECASE),
    re.compile(r"\b(US\s+Constitution|American\s+Constitution|UK\s+law|foreign\s+law|capital\s+of\s+France|cricket)\b", re.IGNORECASE),
    re.compile(r"\b(court\s+case|case\s+law|judgment|supreme\s+court\s+ruling|high\s+court\s+ruling)\b", re.IGNORECASE),
]

OUT_OF_SCOPE_BY_LANG = {
    "en": "I'm Samvidhan Saathi — I only answer questions about the Constitution of India, your rights, and governance. Try asking about Article 21, Fundamental Rights, or a legal scenario!",
    "hi": "मैं संविधान साथी हूँ — मैं केवल भारत के संविधान, आपके अधिकारों और शासन से जुड़े प्रश्नों के उत्तर देता हूँ। अनुच्छेद 21, मौलिक अधिकार या किसी अधिकार-संबंधी स्थिति के बारे में पूछें!",
    "kn": "ನಾನು ಸಂವಿಧಾನ ಸಾಥಿ — ನಾನು ಭಾರತದ ಸಂವಿಧಾನ, ನಿಮ್ಮ ಹಕ್ಕುಗಳು ಮತ್ತು ಆಡಳಿತದ ಬಗ್ಗೆ ಮಾತ್ರ ಉತ್ತರಿಸುತ್ತೇನೆ. ವಿಧಿ 21, ಮೂಲಭೂತ ಹಕ್ಕುಗಳು ಅಥವಾ ಕಾನೂನು ಸನ್ನಿವೇಶದ ಬಗ್ಗೆ ಕೇಳಿ!",
    "ta": "நான் சம்விதான் சாத்தி — இந்திய அரசியலமைப்பு, உங்கள் உரிமைகள் மற்றும் ஆட்சி குறித்த கேள்விகளுக்கு மட்டுமே பதிலளிக்கிறேன். பிரிவு 21 அல்லது அடிப்படை உரிமைகள் பற்றி கேளுங்கள்!",
    "te": "నేను సంవిధాన్ సాథీ — నేను భారత రాజ్యాంగం, మీ హక్కులు మరియు పాలనకు సంబంధించిన ప్రశ్నలకు మాత్రమే సమాధానం ఇస్తాను. అధికరణ 21 లేదా ప్రాథమిక హక్కుల గురించి అడగండి!",
}

CASE_NOTE_BY_LANG = {
    "en": "Note: Samvidhan Saathi verifies the Constitution's verbatim text rather than full court judgment transcripts.",
    "hi": "नोट: संविधान साथी पूर्ण न्यायालय निर्णयों के बजाय संविधान के मूल सत्यापित पाठ को संदर्भित करता है।",
    "kn": "ಗಮನಿಸಿ: ಸಂವಿಧಾನ ಸಾಥಿ ಪೂರ್ಣ ನ್ಯಾಯಾಲಯ ತೀರ್ಪುಗಳಿಗಿಂತ ಸಂವಿಧಾನದ ಮೂಲ ಪಠ್ಯವನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ.",
    "ta": "குறிப்பு: சம்விதான் சாத்தி முழு நீதிமன்றத் தீர்ப்புகளை விட அரசியலமைப்பின் மூல உரையைச் சரிபார்க்கிறது.",
    "te": "గమనిక: సంవిధాన్ సాథీ పూర్తి కోర్టు తీర్పుల కంటే రాజ్యాంగం యొక్క మూల పాఠ్యాన్ని ధృవీకరిస్తుంది.",
}


def is_landmark_case(query: str) -> bool:
    """Return True if the query references a landmark Indian constitutional case/doctrine."""
    cleaned = sanitize_query(query)
    return any(p.search(cleaned) for p in LANDMARK_CASE_PATTERNS)

LEGAL_ADVICE_PATTERNS = [
    re.compile(r"\b(will\s+I\s+win|will\s+I\s+lose|will\s+the\s+court)\b", re.IGNORECASE),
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

    # Landmark constitutional cases/doctrines are ALWAYS in-scope.
    if is_landmark_case(cleaned):
        return True, None

    # Clearly off-topic everyday queries with no constitutional/legal intent.
    if any(p.search(cleaned) for p in OFF_TOPIC_PATTERNS) and not CONSTITUTIONAL_INTENT_PATTERN.search(cleaned):
        _log_refusal("off_topic", cleaned)
        return False, OUT_OF_SCOPE_BY_LANG["en"]

    for pattern in OUT_OF_SCOPE_PATTERNS:
        if pattern.search(cleaned):
            reason = "This question is outside the scope of the Constitution of India."
            _log_refusal("out_of_scope", cleaned)
            return False, reason

    return True, None
