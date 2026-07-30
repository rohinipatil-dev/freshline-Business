# Freshline WhatsApp AI Ordering System
## Architecture Design Document (Founder Brief)

**Prepared by:** Rohini Patil — AI Architect  
**Version:** 1.0  
**Date:** 30 July 2026  
**Audience:** Founder / executive stakeholders  
**Status:** Reflects the **live production architecture** as of this date  

---

## 1. Executive Summary

Freshline’s WhatsApp AI ordering system lets restaurant chefs place and confirm
orders through WhatsApp — by text or voice note — without calling a sales desk
or using a separate app.

The system:

1. Receives the chef’s WhatsApp message via Twilio  
2. Understands intent with Azure OpenAI (and Whisper for voice)  
3. Matches products against the live Freshline catalog in Azure Postgres  
4. Builds a multi-turn cart with quantities, address, delivery slot, and payment  
5. Persists a confirmed order with UAE VAT totals  
6. Surfaces the order and conversation to Freshline staff in an ops dashboard  
7. Stores invoice JSON asynchronously in Azure Blob Storage  

**Core design principle:** the chef’s confirmation reply is never blocked by
background sync. Orders are saved to Postgres first; invoice sync happens
fire-and-forget.

---

## 2. Problem Statement

Freshline serves chefs across the UAE who already order over WhatsApp. Manual
handling creates:

- Slow order capture during busy kitchen hours  
- Misheard quantities and product variants (e.g. eggs vs eggplant)  
- Inconsistent address / delivery / payment capture  
- Limited visibility for ops staff into live carts and conversations  

This architecture automates the ordering loop while keeping a human ops desk
in control via a protected dashboard.

---

## 3. System Context

```
┌────────────┐     WhatsApp      ┌──────────┐     HTTPS webhook     ┌─────────────────────┐
│   Chef     │ ────────────────► │  Twilio  │ ────────────────────► │  Freshline Backend  │
│ (WhatsApp) │ ◄──────────────── │          │ ◄──────────────────── │  (Azure Container   │
└────────────┘     TwiML reply   └──────────┘                       │   Apps + FastAPI)   │
                                                                    └──────────┬──────────┘
                                                                               │
                     ┌────────────────────────────┬────────────────────────────┤
                     │                            │                            │
                     ▼                            ▼                            ▼
          ┌──────────────────┐       ┌────────────────────┐       ┌──────────────────────┐
          │ Azure OpenAI     │       │ Azure Postgres     │       │ Azure Functions      │
          │ GPT-5.1 + Whisper│       │ catalog, orders,   │       │ order-sync / invoice │
          └──────────────────┘       │ messages, state    │       │ → Blob invoices/*.json│
                                     └─────────┬──────────┘       └──────────────────────┘
                                               │
                                               │ X-API-Key
                                               ▼
                                     ┌────────────────────┐
                                     │ Ops Dashboard      │
                                     │ (Next.js on ACA)   │
                                     │ login + orders +   │
                                     │ conversations +    │
                                     │ catalog upload     │
                                     └────────────────────┘
```

---

## 4. High-Level Components

| Layer | Technology | Role |
|---|---|---|
| Messaging | Twilio WhatsApp Business API | Inbound/outbound chef messages |
| Backend API | FastAPI on Azure Container Apps | Webhook, agents, order logic |
| AI | Azure OpenAI GPT-5.1 + Whisper | Intent understanding + voice transcription |
| Database | Azure PostgreSQL Flexible Server | Catalog, carts, orders, messages |
| Serverless | Azure Functions (Consumption) | Post-confirm invoice sync |
| Storage | Azure Blob Storage | Invoice JSON artifacts |
| Ops UI | Next.js + Tailwind on Container Apps | Staff order & catalog operations |
| Registry | Azure Container Registry | Backend/dashboard images |

**Region:** `uaenorth` (UAE North) for Azure resources.

---

## 5. Runtime Architecture (What Actually Runs)

### 5.1 Important clarification

Early design docs described a full **LangGraph multi-agent StateGraph**.

**Live production path today** is:

```
Twilio webhook → OrchestratorAgent.handle() → specialized agents/services
```

Agents are still modular and single-responsibility, but orchestration is
implemented explicitly in `OrchestratorAgent` for reliability and simpler
debugging. A LangGraph scaffold exists in the repo but is **not** on the
live webhook path.

### 5.2 Agent responsibilities (live)

| Component | Responsibility |
|---|---|
| **Orchestrator** | Entry point; routes intents; manages checkout FSM; renders replies |
| **Transcription** | Downloads WhatsApp audio; calls Whisper; returns transcript |
| **Intent** | GPT-5.1 classifies intent and extracts product/quantity entities |
| **Catalog** | Fuzzy + exact SKU matching against Postgres catalog |
| **Quantity** | Parses “2 kg”, “2 boxes”, “200 gms”, etc. into units + hints |
| **Order** | Cart add/edit/remove; enforces MOQ |
| **Address** | Saved address memory + heuristic validation |
| **Delivery** | Offers next-day delivery windows + payment methods |
| **Invoice service** | Order ID, VAT math, Postgres persistence |
| **Dashboard sync** | Async POST to Azure Functions after confirm |

---

## 6. End-to-End Order Journey

### 6.1 Text order

1. Chef sends WhatsApp text (e.g. `Tomato 2 kg`)  
2. Twilio posts to `/freshline/whatsapp/webhook`  
3. Intent agent extracts product + quantity  
4. Quantity agent interprets weight/packaging  
5. Catalog agent matches SKU(s); auto-selects when confident, else asks for a number  
6. Order agent updates the draft cart in `conversation_state`  
7. Chef can add/remove/edit items, ask availability, or view cart  
8. Chef says `CONFIRM`  

### 6.2 Voice order

Same as text, except:

1. Voice note media is fetched from Twilio  
2. Whisper produces a transcript  
3. Reply starts with `I heard: "..."` so the chef can correct misunderstandings  

### 6.3 Checkout (confirm flow)

```
CONFIRM
  → Address choice (saved address / new address)
  → Delivery slot choice (numbered text options)
  → Payment method choice (Cash / Card / Bank transfer)
  → Persist order + invoice totals to Postgres
  → Clear draft conversation state
  → Fire-and-forget order-sync Function
  → WhatsApp confirmation with order ID and totals
```

### 6.4 Catalog matching highlights

- Exact catalog names bypass ambiguity lists  
- Weight phrases like `2 kg` map to pack count from pack size  
- Packaging words like `box` prefer SKUs with “box” in the name  
- Egg queries avoid eggplant false matches  
- Generic short queries (e.g. `tomato 1`) auto-pick a sensible default (cheapest)  

---

## 7. Data Architecture

### 7.1 Core tables

| Table | Purpose |
|---|---|
| `catalog` | Live SKUs, names, MOQ, VAT-inclusive prices |
| `customers` | Phone-keyed customer records |
| `addresses` | Saved delivery addresses |
| `conversation_state` | Draft cart + pending selection + checkout stage (JSONB) |
| `orders` | Confirmed orders (status, slot, payment, totals, address) |
| `order_items` | Line items snapped at confirmation time |
| `messages` | In/out WhatsApp log for Conversations UI |

### 7.2 Order ID format

Human-readable IDs: `FL-YYYYMMDD-NNNN`  
Example: `FL-20260730-4821`

### 7.3 VAT model (UAE)

Catalog prices are **VAT-inclusive shelf prices (RSP with VAT)**.

On confirmation:

- `total` = sum of line totals (incl. VAT)  
- `subtotal` = `total / 1.05`  
- `vat` = `total − subtotal` (5%)  

---

## 8. Ops Dashboard Architecture

### 8.1 Pages (live)

| Page | Purpose |
|---|---|
| Login | Email + password staff access |
| Orders | Live confirmed orders + status filters |
| Order detail | Items, address, slot, payment, status updates |
| Conversations | Chef ↔ AI message history |
| Settings | Catalog Excel upload + live SKU stats |

### 8.2 Access control

- Staff login: `DASHBOARD_EMAIL` + `DASHBOARD_PASSWORD`  
- Session cookie (HTTP-only) protected by middleware  
- Backend APIs protected by `X-API-Key`  
- Default staff email: `freshlineadmin@autothinker.org`  

### 8.3 Catalog update path

1. Admin uploads Freshline Excel export in Settings  
2. Dashboard server action posts multipart file to backend  
3. Backend upserts catalog rows by SKU  
4. Optional prune deletes SKUs missing from the sheet  
5. WhatsApp matching uses the updated Postgres catalog immediately  

Required Excel columns:

- `Sku Code FreshLine`  
- `Product Description`  
- `Category`  
- `Brand`  
- `Customer MOQ`  
- `RSP With VAT`  

---

## 9. Azure Functions & Invoice Sync

### 9.1 Live functions

| Function | Method | Purpose |
|---|---|---|
| `order-sync` | POST | Post-confirm sync + invoice JSON write |
| `invoice-generator` | POST | Standalone invoice JSON write |

Auth: shared `x-api-key` (`FUNCTION_API_KEY` / dashboard API key).

### 9.2 Invoice artifact

- Container: `invoices`  
- Object: `{order_id}.json`  
- Contents: items, totals, address, slot, payment, phone, timestamps  

**Note:** PDF invoices are not yet generated; JSON is the durable artifact.

### 9.3 Stubs (not live yet)

- `address-validator`  
- `delivery-slot-checker`  
- `catalog-update` (catalog updates already work via dashboard/CLI)  

---

## 10. Deployment Topology

| Resource | Name / pattern |
|---|---|
| Resource group | `freshline-rg` |
| Region | `uaenorth` |
| ACR | `freshlineacr4603` |
| Backend app | `freshline-backend` |
| Dashboard app | `freshline-dashboard` |
| Container Apps env | `freshline-env` |
| Function app | `freshline-functions` |
| Function storage | `flfreshlinefunc01` |

### Key public endpoints

- Backend health: `https://freshline-backend.jollywave-c78faff3.uaenorth.azurecontainerapps.io/health`  
- WhatsApp webhook: `…/freshline/whatsapp/webhook`  
- Ops dashboard: `https://freshline-dashboard.jollywave-c78faff3.uaenorth.azurecontainerapps.io`  
- order-sync: `https://freshline-functions.azurewebsites.net/api/order-sync`  

Deploy scripts:

- `backend/scripts/Deploy-Aca.ps1`  
- `dashboard/scripts/Deploy-Dashboard.ps1`  
- `azure-functions/scripts/Deploy-Functions.ps1`  

---

## 11. Security & Reliability Design

| Concern | Approach |
|---|---|
| Webhook authenticity | Twilio request signature validation |
| Dashboard access | Password login + HTTP-only session cookie |
| API access | Shared secret `X-API-Key` between dashboard and backend |
| Function access | Shared API key header |
| Data residency | Azure UAE North resources |
| Confirm path reliability | Persist order first; sync asynchronously |
| Catalog integrity | Upsert by SKU; optional prune for delisted items |
| Voice safety | Transcript echo (“I heard…”) for correction |

Human-in-the-loop remains available: staff can view conversations and update
order fulfillment status in the dashboard.

---

## 12. Architecture Trade-offs (Founder View)

| Decision | Why | Trade-off |
|---|---|---|
| Twilio WhatsApp | Faster go-live, mature webhook tooling | Per-message cost |
| Azure Container Apps | Simple ops, good for early scale | Less control than full Kubernetes |
| Explicit Orchestrator (not LangGraph live) | Easier debugging & production reliability | Docs/scaffold still mention LangGraph |
| Postgres as system of record | Strong consistency for orders/catalog | Dashboard depends on backend API |
| Numbered text choices for slots/payment | Works today without Twilio UI complexity | Less polished than native list pickers |
| Invoice JSON (not PDF yet) | Fast durable record for ops/automation | Finance may still want PDF later |
| Voice via Whisper | Handles noisy kitchen audio | Higher cost/latency on voice notes |

---

## 13. Current Capability Status

### Live today

- Text + voice WhatsApp ordering  
- Intent understanding with GPT-5.1  
- Catalog matching with exact-name, weight, packaging, eggs/eggplant handling  
- Multi-turn cart editing  
- Address + slot + payment checkout  
- Order persistence with VAT totals  
- Ops dashboard (orders, conversations, login, catalog upload)  
- Async invoice JSON sync to Blob  

### Not live / next phase

- Native WhatsApp buttons & list pickers in checkout  
- Address-validator Azure Function  
- Dynamic delivery-slot checker Function  
- Rich customer profiles  
- PDF invoice generation  
- Multi-user role-based dashboard accounts  
- Full E2E / load / security hardening pack  

---

## 14. Suggested Founder Narrative

> Freshline now has a production WhatsApp ordering brain: chefs can speak or
> type an order, the system understands it against the live catalog, walks
> them through address/delivery/payment, saves the order, and shows it to
> staff in a protected ops dashboard. Background invoice sync keeps the
> confirmation path fast. Catalog prices can be updated by uploading Excel
> in Settings — and WhatsApp matching uses the new prices immediately.

---

## 15. Related Documents

- Cost & profitability note: `docs/cfo-cost-profitability.md`  
- Pending items backlog: `docs/pending-items.md`  
- Agent specs: `docs/agent-specs/`  
- Sequence diagrams: `docs/architecture/sequence-diagrams/`  
- Governance / roadmap: `docs/governance/PLAN.md`  
- Safety / human-in-loop: `docs/governance/SAFETY.md`, `HUMAN_IN_LOOP.md`  

---

## 16. Appendix — Monorepo Map

```
freshline-whatsapp-ai/
├── backend/                 # FastAPI + agents + Postgres
├── dashboard/               # Next.js ops desk
├── azure-functions/         # order-sync + invoice-generator
├── docs/                    # Architecture, governance, specs
└── .github/workflows/       # CI / deploy workflows
```

---

*End of founder architecture design document.*
