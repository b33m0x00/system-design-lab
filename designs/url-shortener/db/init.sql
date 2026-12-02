-- Schema for the URL shortener.
-- Runs once, when the postgres volume is empty
-- (after changes: docker compose down -v && docker compose up -d).

-- Global counter for link ids.
-- Starts at 62^6 so base62(id) is always exactly 7 characters
-- (62^6 -> "1000000" ... 62^7 - 1 -> "zzzzzzz").
-- The API calls nextval('short_link_id_seq'), encodes the number to base62,
-- and inserts id + code in one statement.
CREATE SEQUENCE short_link_id_seq
    START WITH 56800235584
    MINVALUE   56800235584
    MAXVALUE   3521614606207;

CREATE TABLE short_links (
    id           BIGINT        PRIMARY KEY DEFAULT nextval('short_link_id_seq'),
    code         VARCHAR(7)    NOT NULL UNIQUE,              -- base62(id); the redirect looks up by this
    long_url     VARCHAR(2048) NOT NULL,                     -- same limit the API validates (422)
    campaign_id  TEXT          NOT NULL,
    created_at   TIMESTAMPTZ   NOT NULL DEFAULT now()
);

ALTER SEQUENCE short_link_id_seq OWNED BY short_links.id;

CREATE TABLE link_stats (
    id             BIGINT       GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    short_link_id  BIGINT       NOT NULL UNIQUE              -- UNIQUE makes it 1:1
                                REFERENCES short_links (id) ON DELETE CASCADE,
    clicks         BIGINT       NOT NULL DEFAULT 0,          -- "count" in the ER diagram
    created_at     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ  NOT NULL DEFAULT now()       -- set by the worker on every flush
);
