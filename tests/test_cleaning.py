"""Tests for PDF text cleaning in scripts/ingest.py (T-01-01 to T-01-05)."""

from scripts.ingest import clean_text


def test_strip_page_header():
    raw = "PART III — FUNDAMENTAL RIGHTS\nArticle 14. Equality before law."
    cleaned = clean_text(raw)
    assert "PART III" not in cleaned
    assert "Article 14." in cleaned


def test_strip_footnotes():
    raw = "Article 21. Protection of life.\n1 Ins. by Act 44 of 1978, s. 2."
    cleaned = clean_text(raw)
    assert "Ins. by Act 44" not in cleaned
    assert "Protection of life." in cleaned


def test_normalise_unicode_quotes_dash_nbsp():
    raw = "“Right\u00a0to\u00a0life”\u2014liberty"
    cleaned = clean_text(raw)
    assert cleaned == '"Right to life"-liberty'
