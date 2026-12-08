"""Tests for Article parsing and PDF error handling in scripts/ingest.py."""

import pytest

from scripts.ingest import clean_text, extract_pdf_text, parse_articles


def test_missing_pdf_raises_file_not_found():
    with pytest.raises(FileNotFoundError):
        extract_pdf_text("data/nonexistent_constitution.pdf")


def test_parse_omitted_article():
    text = clean_text("PART III\nFUNDAMENTAL RIGHTS\nArticle 31. [Omitted.]")
    articles = parse_articles(text)
    assert len(articles) == 1
    assert articles[0]["article_id"] == "31"
    assert articles[0]["is_omitted"] == 1


def test_parse_lettered_and_compound_articles():
    text = clean_text(
        "PART III\nFUNDAMENTAL RIGHTS\n"
        "Article 21A. Right to education\nThe State shall provide free education.\n"
        "Article 243ZT. Continuance of existing laws\nNotwithstanding anything in this Part."
    )
    articles = parse_articles(text)
    ids = [a["article_id"] for a in articles]
    assert ids == ["21A", "243ZT"]
    assert articles[0]["title"] == "Right to education"


def test_parse_subclauses_preserved():
    text = clean_text(
        "PART III\nFUNDAMENTAL RIGHTS\n"
        "Article 19. Protection of certain rights\n"
        "(1) All citizens shall have the right-\n"
        "(a) to freedom of speech and expression;\n"
        "(i) subject to reasonable restrictions."
    )
    articles = parse_articles(text)
    assert len(articles) == 1
    assert "(1)" in articles[0]["body"]
    assert "(a)" in articles[0]["body"]
    assert "(i)" in articles[0]["body"]
