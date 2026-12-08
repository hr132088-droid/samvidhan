"""Tests for app/pipeline/explain.py (T-05-01 to T-05-05)."""

from types import SimpleNamespace

from app.pipeline.explain import FALLBACK_EXPLANATION, generate_explanations


def _sample_article(art_id: str = "21") -> dict:
    return {
        "article_id": art_id,
        "article_num": f"Article {art_id}",
        "part_num": "III",
        "part_name": "Fundamental Rights",
        "title": "Protection of life",
        "body": "No person shall be deprived of his life or personal liberty.",
    }


def test_explain_valid_json(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content='{"explanations": [{"article_id": "21", "explanation": "Protects life and liberty."}]}'
                        )
                    )
                ]
            )

    class FakeGroq:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr("app.pipeline.explain.Groq", FakeGroq)
    res = generate_explanations("What is Article 21?", [_sample_article("21")], api_key="test-key")
    assert res["21"] == "Protects life and liberty."


def test_explain_invalid_json_returns_fallback(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content="not json"))]
            )

    class FakeGroq:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr("app.pipeline.explain.Groq", FakeGroq)
    res = generate_explanations("What is Article 21?", [_sample_article("21")], api_key="test-key")
    assert res["21"] == FALLBACK_EXPLANATION


def test_explain_mismatched_article_id_returns_fallback(monkeypatch):
    class FakeCompletions:
        def create(self, **kwargs):
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(
                            content='{"explanations": [{"article_id": "999", "explanation": "Wrong id."}]}'
                        )
                    )
                ]
            )

    class FakeGroq:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr("app.pipeline.explain.Groq", FakeGroq)
    res = generate_explanations("What is Article 21?", [_sample_article("21")], api_key="test-key")
    assert res["21"] == FALLBACK_EXPLANATION
