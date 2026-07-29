# Dashboard Architecture

## Tech stack

- Next.js
- Tailwind CSS
- Supabase/Postgres
- Twilio Conversations API
- Azure Functions

## UI pages

- **Login Page** — employee authentication
- **Conversations Page** — view chef–AI chat history
- **Orders Page** — list of all orders
- **Order Details Page** — items, address, delivery slot, invoice
- **Customer Profile Page** — saved addresses, past orders
- **Settings Page** — catalog sync, employee roles

## API endpoints

```
GET  /orders
GET  /orders/{id}
POST /orders/{id}/status
GET  /customers/{id}
GET  /conversations/{customer_id}
POST /address
```
