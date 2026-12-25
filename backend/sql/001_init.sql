-- Corpus schema. Safe to run repeatedly.
CREATE TABLE IF NOT EXISTS corpus_versions (
    id          serial PRIMARY KEY,
    created_at  timestamptz NOT NULL DEFAULT now(),
    note        text NOT NULL DEFAULT '',
    active      boolean NOT NULL DEFAULT false
);
-- at most one active corpus version
CREATE UNIQUE INDEX IF NOT EXISTS one_active_corpus
    ON corpus_versions (active) WHERE active;

CREATE TABLE IF NOT EXISTS acts (
    act_id      text PRIMARY KEY,
    title       text NOT NULL,
    number      text NOT NULL,
    language    text NOT NULL DEFAULT 'ru',
    source_url  text
);

CREATE TABLE IF NOT EXISTS norms (
    id                      bigserial PRIMARY KEY,
    corpus_version          integer NOT NULL REFERENCES corpus_versions(id),
    record_id               text NOT NULL,
    act_id                  text NOT NULL REFERENCES acts(act_id),
    revision                text NOT NULL,
    effective_from          date,
    effective_to            date,
    commencement_conditions text,
    source_url              text,
    chapter                 text,
    article                 text NOT NULL,
    article_title           text NOT NULL DEFAULT '',
    paragraph               text,
    subparagraph            text,
    unit                    integer,
    status                  text NOT NULL DEFAULT 'active',
    text                    text NOT NULL,
    parent_text             text,
    article_notes           jsonb NOT NULL DEFAULT '[]',
    locator                 text NOT NULL,
    UNIQUE (corpus_version, record_id)
);
CREATE INDEX IF NOT EXISTS norms_lookup
    ON norms (corpus_version, act_id, article, paragraph, subparagraph);
