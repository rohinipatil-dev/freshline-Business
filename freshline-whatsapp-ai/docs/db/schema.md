# Database Schema

Azure Postgres. Defined in `backend/src/db/migrations/001_init.sql`.

## customers

| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | |
| name | VARCHAR(255) | |
| phone | VARCHAR(20) | WhatsApp number |
| default_address | INT | FK-like pointer to addresses.id |

## addresses

| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | |
| customer_id | INT → customers.id | |
| address_text | TEXT | |
| is_default | BOOLEAN | |

## orders

| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | |
| customer_id | INT → customers.id | |
| order_id | VARCHAR(50) | human-readable ID from Invoice Agent |
| status | VARCHAR(50) | |
| delivery_slot | VARCHAR(50) | |
| payment_method | VARCHAR(50) | |
| total | NUMERIC | includes VAT |
| vat | NUMERIC | 5% UAE VAT |

## order_items

| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | |
| order_id | INT → orders.id | |
| sku | VARCHAR(50) | |
| name | VARCHAR(255) | snapshot at order time |
| qty | NUMERIC | normalized SKU units |
| price | NUMERIC | unit price at order time |

## catalog

| Column | Type | Notes |
|---|---|---|
| sku | VARCHAR(50) PK | |
| name | VARCHAR(255) | |
| category | VARCHAR(255) | |
| brand | VARCHAR(255) | |
| moq | NUMERIC | minimum order quantity |
| price | NUMERIC | |
