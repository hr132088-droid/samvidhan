"""Integration tests for FastAPI UI and /chat endpoint (Phase 7)."""

from fastapi.testclient import TestClient

from app.main import app
from app.pipeline.explain import FALLBACK_EXPLANATION

client = TestClient(app)


def test_static_and_index_served():
    res = client.get("/")
    assert res.status_code == 200
    assert "Samvidhan Saathi" in res.text
    assert 'id="mic-btn"' in res.text
    assert client.get("/static/styles.css").status_code == 200
    js_res = client.get("/static/app.js")
    assert js_res.status_code == 200
    assert "SpeechRecognition" in js_res.text
    assert "speechSynthesis" in js_res.text


def test_health_reports_sqlite_count():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert "sqlite_articles" in data
    assert data["sqlite_articles"] > 0
    assert "chroma_chunks" not in data


def test_chat_direct_article_14(monkeypatch):
    monkeypatch.setattr(
        "app.pipeline.generate_explanations",
        lambda q, arts, **kw: {a["article_id"]: "Plain explanation." for a in arts},
    )
    res = client.post("/chat", json={"query": "What does Article 14 say?", "session_id": "ui-1"})
    assert res.status_code == 200
    data = res.json()
    assert data["type"] == "answer"
    assert len(data["articles"]) >= 1
    assert data["articles"][0]["article_no"] == "14"
    assert data["disclaimer"]


def test_chat_topic_query_returns_part_three(monkeypatch):
    monkeypatch.setattr(
        "app.pipeline.generate_explanations",
        lambda q, arts, **kw: {a["article_id"]: "Plain explanation." for a in arts},
    )
    res = client.post(
        "/chat",
        json={"query": "Which Articles cover freedom of speech?", "session_id": "ui-topic"},
    )
    data = res.json()
    assert data["type"] == "answer"
    ids = [a["article_no"] for a in data["articles"]]
    assert ids, "topic query returned no articles"
    assert "19" in ids


def test_chat_clarify_refuse_insufficient_and_llm_failure(monkeypatch):
    r_clarify = client.post("/chat", json={"query": "Help me", "session_id": "ui-clarify"})
    assert r_clarify.status_code == 200
    assert r_clarify.json()["type"] == "clarify"

    r_refuse = client.post(
        "/chat", json={"query": "Which cricket team will win?", "session_id": "ui-refuse"}
    )
    assert r_refuse.status_code == 200
    # cricket is out_of_domain — guard may pass it, pipeline routes it
    assert r_refuse.json()["type"] in ("refuse", "out_of_domain")

    r_999 = client.post("/chat", json={"query": "Article 999", "session_id": "ui-999"})
    assert r_999.status_code == 200
    assert r_999.json()["type"] in ("insufficient", "not_found")

    monkeypatch.setattr(
        "app.pipeline.generate_explanations",
        lambda q, arts, **kw: {a["article_id"]: FALLBACK_EXPLANATION for a in arts},
    )
    r_llm_fail = client.post(
        "/chat", json={"query": "What does Article 14 say?", "session_id": "ui-fail"}
    )
    assert r_llm_fail.status_code == 200
    assert r_llm_fail.json()["articles"][0]["explanation"] is None

    r_empty = client.post("/chat", json={"query": "   ", "session_id": "ui-empty"})
    assert r_empty.status_code == 400


def test_chat_returns_non_empty_summary_for_all_languages(monkeypatch):
    seen_langs = []

    def fake_explain(q, arts, **kw):
        lang = kw.get("lang", "en")
        seen_langs.append(lang)
        return {a["article_id"]: f"Summary in {lang}" for a in arts}

    monkeypatch.setattr("app.pipeline.generate_explanations", fake_explain)

    for lang in ("en", "hi", "kn", "ta", "te"):
        res = client.post(
            "/chat",
            json={"query": "What does Article 14 say?", "session_id": f"ui-lang-{lang}", "lang": lang},
        )
        assert res.status_code == 200
        data = res.json()
        assert data["type"] == "answer"
        assert isinstance(data.get("summary"), str) and data["summary"].strip()
        assert lang in seen_langs


def test_multiturn_followup_resolution():
    from app.pipeline.understand import resolve_followup_query

    history = [
        {"question": "Explain Article 21", "summary": "Life and liberty", "primary_articles": ["21"]}
    ]
    resolved = resolve_followup_query("What are its exceptions?", history)
    assert "Article 21" in resolved

    non_followup = resolve_followup_query("Explain Article 14", history)
    assert non_followup == "Explain Article 14"


def test_chat_accepts_history_payload(monkeypatch):
    monkeypatch.setattr(
        "app.pipeline.generate_explanations",
        lambda q, arts, **kw: {a["article_id"]: "Plain explanation." for a in arts},
    )
    res = client.post(
        "/chat",
        json={
            "query": "What are its exceptions?",
            "session_id": "ui-mt",
            "lang": "en",
            "history": [
                {"question": "Explain Article 21", "summary": "Life and liberty", "primary_articles": ["21"]}
            ],
        },
    )
    assert res.status_code == 200
    assert res.json()["type"] == "answer"
