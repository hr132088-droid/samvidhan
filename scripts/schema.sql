CREATE TABLE IF NOT EXISTS articles (
    article_id   TEXT PRIMARY KEY,   -- e.g. "21", "21A", "31B"
    article_num  TEXT NOT NULL,       -- display label "Article 21"
    part_num     TEXT NOT NULL,       -- "III"
    part_name    TEXT NOT NULL,       -- "Fundamental Rights"
    title        TEXT,                -- marginal heading, nullable
    body         TEXT NOT NULL,       -- verbatim constitutional text
    is_omitted   INTEGER NOT NULL DEFAULT 0,
    created_at   TEXT NOT NULL        -- ISO-8601 timestamp of ingestion
);

CREATE VIRTUAL TABLE IF NOT EXISTS article_fts USING fts5(
    article_id,
    title,
    body,
    content='articles',
    content_rowid='rowid',
    tokenize='porter unicode61'
);

-- trigger to keep FTS in sync
CREATE TRIGGER IF NOT EXISTS articles_ai AFTER INSERT ON articles BEGIN
    INSERT INTO article_fts(rowid, article_id, title, body)
    VALUES (new.rowid, new.article_id, new.title, new.body);
END;
