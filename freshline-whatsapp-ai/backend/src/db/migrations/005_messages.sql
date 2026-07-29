-- 005_messages.sql
-- Conversation log: every inbound chef message and outbound AI reply.
-- Feeds the dashboard Conversations page and debugging.

CREATE TABLE messages (
    id SERIAL PRIMARY KEY,
    phone VARCHAR(50) NOT NULL,
    direction VARCHAR(10) NOT NULL,   -- 'in' or 'out'
    msg_type VARCHAR(20) NOT NULL,    -- text / voice / button / list_picker / reply
    body TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX messages_phone_idx ON messages (phone, id);
