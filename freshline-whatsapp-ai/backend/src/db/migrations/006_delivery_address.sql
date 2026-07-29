-- 006_delivery_address.sql
-- Snapshot the delivery address on each order (the addresses table keeps
-- the customer's reusable saved addresses; orders keep what was used).

ALTER TABLE orders ADD COLUMN delivery_address TEXT;
