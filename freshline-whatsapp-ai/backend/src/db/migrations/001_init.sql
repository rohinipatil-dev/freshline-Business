-- 001_init.sql
-- Initial schema for the Freshline WhatsApp AI Ordering System.

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255),
    phone VARCHAR(20),
    default_address INT
);

CREATE TABLE addresses (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    address_text TEXT,
    is_default BOOLEAN
);

CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(id),
    order_id VARCHAR(50),
    status VARCHAR(50),
    delivery_slot VARCHAR(50),
    payment_method VARCHAR(50),
    total NUMERIC,
    vat NUMERIC
);

CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INT REFERENCES orders(id),
    sku VARCHAR(50),
    name VARCHAR(255),
    qty NUMERIC,
    price NUMERIC
);

CREATE TABLE catalog (
    sku VARCHAR(50) PRIMARY KEY,
    name VARCHAR(255),
    category VARCHAR(255),
    brand VARCHAR(255),
    moq NUMERIC,
    price NUMERIC
);
