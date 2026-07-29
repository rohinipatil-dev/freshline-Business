# Freshline Ops Dashboard

Next.js staff UI for WhatsApp orders and conversations.

## Setup

```bash
cd dashboard
cp .env.example .env.local
npm install
npm run dev
```

Open http://localhost:3000

`.env.local` must match the backend:

```
BACKEND_API_URL=http://localhost:8000
DASHBOARD_API_KEY=<same value as backend DASHBOARD_API_KEY>
```

For the Azure-deployed backend, point `BACKEND_API_URL` at your Container App
URL and set the same API key as a Container App secret (`DASHBOARD_API_KEY`).

## Pages

- `/` — Orders list (filter by status)
- `/orders/[id]` — Order detail + status update
- `/conversations` — Recent WhatsApp threads
- `/conversations/[phone]` — Full message history
