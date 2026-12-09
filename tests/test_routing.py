"""4-tier query routing tests.

Covers all categories with Groq expansion DISABLED (conftest sets
GROQ_EXPANSION=0) so classification uses local rules only — deterministic
and no API calls.

Test coverage:
  Tier 1  direct_constitutional  — Article lookup, constitutional questions
  Tier 2  applied_constitutional — citizen situations invoking Constitutional
                                   protections against the State
  Tier 3  statutory_non_constitutional — criminal/civil/traffic/consumer
                                   queries; NO unrelated Articles cited
  Tier 4  out_of_domain           — recipes, coding, general trivia
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.pipeline.expand import (
    CAT_APPLIED,
    CAT_DIRECT,
    CAT_OUT,
    CAT_STATUTORY,
    classify_local,
    expand_query,
)
from app.pipeline.retrieve import retrieve
from scripts.ingest import insert_articles

client = TestClient(app)


# ══════════════════════════════════════════════════════════════════════
# Tier 1 — direct_constitutional
# ══════════════════════════════════════════════════════════════════════

class TestDirectConstitutional:
    def test_classify_article_number(self):
        result = expand_query("What is Article 21?", use_groq=False)
        assert result["category"] == CAT_DIRECT
        assert "21" in result["article_ids"]

    def test_classify_right_to_equality(self):
        result = expand_query("What does the Right to Equality mean?", use_groq=False)
        assert result["category"] == CAT_DIRECT

    def test_classify_parliament_query(self):
        result = expand_query("Can Parliament amend Fundamental Rights?", use_groq=False)
        assert result["category"] == CAT_DIRECT

    def test_classify_preamble(self):
        result = expand_query("What does the Preamble to the Constitution say?", use_groq=False)
        assert result["category"] == CAT_DIRECT

    def test_chat_direct_article_returns_answer(self, monkeypatch):
        monkeypatch.setattr(
            "app.pipeline.generate_explanations",
            lambda q, arts, **kw: {a["article_id"]: "Plain explanation." for a in arts},
        )
        r = client.post("/chat", json={"query": "What does Article 14 say?", "session_id": "rt-d1"})
        d = r.json()
        assert d["type"] == "answer"
        assert d["articles"][0]["article_no"] == "14"
        assert d["disclaimer"]

    def test_chat_freedom_of_speech_returns_article_19(self, monkeypatch):
        monkeypatch.setattr(
            "app.pipeline.generate_explanations",
            lambda q, arts, **kw: {a["article_id"]: "Plain explanation." for a in arts},
        )
        r = client.post(
            "/chat",
            json={"query": "Which Articles cover freedom of speech?", "session_id": "rt-d2"},
        )
        d = r.json()
        assert d["type"] == "answer"
        ids = [a["article_no"] for a in d["articles"]]
        assert "19" in ids, f"Expected Article 19 in {ids}"


# ══════════════════════════════════════════════════════════════════════
# Tier 2 — applied_constitutional
# ══════════════════════════════════════════════════════════════════════

class TestAppliedConstitutional:
    def test_classify_police_arrest(self):
        result = expand_query(
            "Police arrested me without telling me why and held me for 48 hours",
            use_groq=False,
        )
        assert result["category"] == CAT_APPLIED
        assert any(aid in result["article_ids"] for aid in ["22", "21"])

    def test_classify_government_banned_protest(self):
        result = expand_query(
            "The government banned our peaceful protest march",
            use_groq=False,
        )
        assert result["category"] == CAT_APPLIED
        assert "19" in result["article_ids"]

    def test_classify_caste_discrimination_admission(self):
        # Use a query that cannot match DIRECT_RE (no "government"/"state" words)
        # but clearly invokes Article 15 (school + caste + denied admission)
        result = expand_query(
            "My child was denied school admission because of our caste",
            use_groq=False,
        )
        assert result["category"] == CAT_APPLIED
        assert "15" in result["article_ids"]

    def test_classify_equal_pay(self):
        result = expand_query(
            "My employer pays women less than men for the same work",
            use_groq=False,
        )
        assert result["category"] == CAT_APPLIED

    def test_chat_detained_without_magistrate(self, monkeypatch):
        """Police detained me for 48 hours without producing before magistrate
        → must return Article 22 (and not unrelated Articles)."""
        monkeypatch.setattr(
            "app.pipeline.generate_explanations",
            lambda q, arts, **kw: {a["article_id"]: "Plain explanation." for a in arts},
        )
        r = client.post(
            "/chat",
            json={
                "query": "Police detained me for 48 hours without producing me before a magistrate — what are my rights?",
                "session_id": "rt-a1",
            },
        )
        d = r.json()
        assert d["type"] == "answer"
        ids = [a["article_no"] for a in d["articles"]]
        assert "22" in ids, f"Expected Article 22 in {ids}"


# ══════════════════════════════════════════════════════════════════════
# Tier 3 — statutory_non_constitutional
# ══════════════════════════════════════════════════════════════════════

class TestStatutoryNonConstitutional:
    def test_classify_rash_driving(self):
        result = expand_query("I was booked for rash driving", use_groq=False)
        assert result["category"] == CAT_STATUTORY
        assert "Motor Vehicles" in (result["statutory_context"] or "") or \
               "BNS" in (result["statutory_context"] or "")

    def test_classify_upi_fraud(self):
        result = expand_query("Someone did an online UPI scam and stole money from me", use_groq=False)
        assert result["category"] == CAT_STATUTORY
        assert "IT Act" in (result["statutory_context"] or "") or \
               "cyber" in (result["statutory_context"] or "").lower()

    def test_classify_cheque_bounce(self):
        result = expand_query("My cheque bounced and I need to file a complaint", use_groq=False)
        assert result["category"] == CAT_STATUTORY

    def test_classify_landlord_deposit(self):
        result = expand_query("My landlord is not returning my security deposit", use_groq=False)
        assert result["category"] == CAT_STATUTORY

    def test_classify_divorce(self):
        result = expand_query("How do I file for divorce by mutual consent?", use_groq=False)
        assert result["category"] == CAT_STATUTORY

    def test_statutory_no_unrelated_articles_retrieved(self, tmp_path):
        """Rash driving must NOT retrieve unrelated constitutional Articles."""
        db_file = str(tmp_path / "db.db")
        insert_articles(db_file, [
            {
                "article_id": "14",
                "article_num": "Article 14",
                "part_num": "III",
                "part_name": "Fundamental Rights",
                "title": "Equality before law",
                "body": "The State shall not deny to any person equality before the law.",
                "is_omitted": 0,
                "created_at": "2026-01-01T00:00:00Z",
            },
            {
                "article_id": "19",
                "article_num": "Article 19",
                "part_num": "III",
                "part_name": "Fundamental Rights",
                "title": "Freedom of speech",
                "body": "All citizens shall have the right to freedom of speech and expression.",
                "is_omitted": 0,
                "created_at": "2026-01-01T00:00:00Z",
            },
        ], rebuild=True)
        expanded = expand_query("I was booked for rash driving", use_groq=False)
        assert expanded["category"] == CAT_STATUTORY
        results = retrieve(
            query="I was booked for rash driving",
            expanded=expanded,
            db_path=db_file,
        )
        # Statutory with no high-confidence indirect link → zero Articles
        assert results == [], f"Rash driving must not retrieve Articles 14/19; got {results}"

    def test_statutory_no_unrelated_articles_chat(self, monkeypatch):
        """End-to-end: rash driving → type=statutory, no false-positive Articles."""
        r = client.post(
            "/chat",
            json={"query": "I was booked for rash driving, what should I do?", "session_id": "rt-s1"},
        )
        d = r.json()
        # Must NOT be an "answer" type with random constitutional Articles
        assert d["type"] == "statutory", f"Expected statutory, got {d['type']}"
        assert d["message"]
        assert "statutory" in d["message"].lower() or "BNS" in d["message"] or \
               "Motor Vehicles" in d["message"] or "Constitution" in d["message"]
        # Articles list must be empty (no indirect link for rash driving)
        assert d["articles"] == [], f"Must not return unrelated Articles; got {d['articles']}"

    def test_statutory_upi_fraud_chat(self):
        """UPI fraud → statutory guidance, no random constitutional Articles."""
        r = client.post(
            "/chat",
            json={"query": "Someone did online UPI fraud and stole Rs 5000 from me", "session_id": "rt-s2"},
        )
        d = r.json()
        assert d["type"] == "statutory"
        assert d["articles"] == [], f"UPI fraud must return no Articles; got {d['articles']}"


# ══════════════════════════════════════════════════════════════════════
# Tier 4 — out_of_domain
# ══════════════════════════════════════════════════════════════════════

class TestOutOfDomain:
    def test_classify_recipe(self):
        result = expand_query("How to make dosa at home?", use_groq=False)
        assert result["category"] == CAT_OUT

    def test_classify_coding(self):
        result = expand_query("How do I reverse a list in Python?", use_groq=False)
        assert result["category"] == CAT_OUT

    def test_classify_weather(self):
        result = expand_query("What is the weather in Mumbai today?", use_groq=False)
        assert result["category"] == CAT_OUT

    def test_retrieve_returns_empty_for_out_of_domain(self):
        expanded = expand_query("How to make dosa?", use_groq=False)
        assert expanded["category"] == CAT_OUT
        results = retrieve("How to make dosa?", expanded=expanded)
        assert results == []

    def test_chat_out_of_domain_returns_invite(self):
        r = client.post(
            "/chat",
            json={"query": "How to make dosa at home?", "session_id": "rt-o1"},
        )
        d = r.json()
        assert d["type"] == "out_of_domain"
        assert d["articles"] == []
        # Must invite the user to ask a constitutional question
        msg = d["message"].lower()
        assert "constitution" in msg or "constitutional" in msg or "samvidhan" in msg.lower()

    def test_chat_coding_query_returns_invite(self):
        r = client.post(
            "/chat",
            json={"query": "How do I reverse a list in Python?", "session_id": "rt-o2"},
        )
        d = r.json()
        assert d["type"] == "out_of_domain"
        assert d["articles"] == []
