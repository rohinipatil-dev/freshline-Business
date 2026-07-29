-- 004_phone_length.sql
-- Widen customers.phone: WhatsApp identifiers ("whatsapp:+9715XXXXXXXX")
-- exceed the original VARCHAR(20) from the initial schema.

ALTER TABLE customers ALTER COLUMN phone TYPE VARCHAR(50);
