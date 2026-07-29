# System Architecture

## High-level flow

```
Chef → WhatsApp → Twilio → Backend → LangGraph Agents → DB → Dashboard
```

## Components

| Component | Technology |
|---|---|
| Messaging | Twilio WhatsApp API (Conversations API) |
| AI | Azure OpenAI (Whisper + GPT-4o) |
| Orchestration | LangGraph multi-agent StateGraph |
| Backend | FastAPI on Azure Container Apps |
| Database | Azure Postgres |
| Serverless | Azure Functions (order sync, catalog update, invoices, address validation, delivery slots) |
| Invoice storage | Azure Storage |
| Dashboard | Next.js + Tailwind CSS + Supabase/Postgres |

## Deployment architecture

- Azure Container Apps backend
- Azure OpenAI Whisper + GPT-4o
- Azure Postgres DB
- Azure Storage for invoices
- Twilio WhatsApp subaccount for Freshline

## Security & compliance

- UAE data residency
- Encrypted storage
- Role-based access
- Secure webhook endpoints
