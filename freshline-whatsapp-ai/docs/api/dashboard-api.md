# Dashboard API

Endpoints consumed by the Next.js dashboard.

| Method | Path | Purpose |
|---|---|---|
| GET | `/orders` | Orders Page — list all orders |
| GET | `/orders/{id}` | Order Details Page — items, address, delivery slot, invoice |
| POST | `/orders/{id}/status` | Update order status (e.g. preparing, out for delivery, delivered) |
| GET | `/customers/{id}` | Customer Profile Page — saved addresses, past orders |
| GET | `/conversations/{customer_id}` | Conversations Page — chef–AI chat history |
| POST | `/address` | Add or update a customer address |

## Auth

Employees authenticate on the Login Page; the dashboard calls the API with a
session token. Employee roles (Settings Page) gate write operations.

## Sync direction

The backend's Dashboard Sync Agent pushes orders, conversation logs, and
status changes; the dashboard reads from Supabase/Postgres.
