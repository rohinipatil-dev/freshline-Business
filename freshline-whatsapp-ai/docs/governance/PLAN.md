# PLAN

## Phase 1 — Foundations
- Repository scaffolding, CI, environments
- Twilio WhatsApp subaccount + webhook endpoint
- Azure Postgres schema (`001_init.sql`) and catalog import (`002_catalog_import.sql`)

**Deliverables**
- Monorepo structure created
- Twilio webhook reachable
- Database running with initial schema + catalog

---

## Phase 2 — Core ordering loop (text)
- Intent Agent (GPT-4o) and Catalog Agent (vector search, MOQ)
- Quantity Agent and Order Builder state machine
- Confirmation buttons via Twilio

**Deliverables**
- Full text-based ordering flow
- SKU matching + MOQ enforcement
- Multi-turn order building
- Chef confirmation via buttons

---

## Phase 3 — Voice
- Whisper transcription service and Transcription Agent
- Accent normalization and noise handling

**Deliverables**
- Voice notes → clean text
- Robust transcription for noisy kitchens
- Unified text + voice ordering loop

---

## Phase 4 — Fulfillment
- Address Agent (saved address memory, validation)
- Delivery Slot Agent (list pickers, payment methods)
- Invoice Agent (order ID, VAT, invoice JSON, Azure Storage)

**Deliverables**
- Address memory + validation
- Delivery slot + payment selection
- Invoice JSON stored in Azure Storage

---

## Phase 5 — Dashboard
- Next.js dashboard (login, conversations, orders, order details, customer profile, settings)
- Dashboard Sync Agent and Azure Functions (order-sync, catalog-update, invoice-generator, address-validator, delivery-slot-checker)

**Deliverables**
- Staff dashboard with real-time orders
- Conversation viewer
- Customer profiles
- Azure Functions connected to backend

---

## Phase 6 — Hardening
- End-to-end tests, load tests, security review, UAE data-residency verification

**Deliverables**
- E2E test suite
- Load test results
- Security + residency compliance
- Production readiness
