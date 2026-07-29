-- 003_conversation_state.sql
-- Per-chef conversation state (draft order) keyed by WhatsApp number,
-- plus a uniqueness guarantee on customers.phone for upserts.

CREATE UNIQUE INDEX IF NOT EXISTS customers_phone_key ON customers (phone);

CREATE TABLE conversation_state (
    phone VARCHAR(50) PRIMARY KEY,
    state JSONB NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
