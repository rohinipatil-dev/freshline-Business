# Freshline WhatsApp AI — Pending Items

**Prepared by:** Rohini Patil — AI Architect  
**Date:** 30 July 2026  
**Status:** Reflects gaps vs the live production stack  

This list is the working backlog after the current live release (WhatsApp ordering, ops dashboard with login + catalog upload, order-sync + invoice JSON Functions).

---

## Product / WhatsApp experience

| # | Item | Notes |
|---|---|---|
| 1 | Native WhatsApp buttons & list pickers for checkout | Slots and payment currently use numbered text choices |
| 2 | Richer confirmation UX (quick-reply buttons) | Design intended buttons; text confirmation works today |
| 3 | Address-validator Azure Function | Folder stub only; address flow is backend-local today |
| 4 | Dynamic delivery-slot checker Azure Function | Folder stub only; slots are not yet a live availability service |
| 5 | Rich customer profiles | Dashboard/API do not yet expose a full customer profile surface |

---

## Finance / ops artifacts

| # | Item | Notes |
|---|---|---|
| 6 | PDF invoice generation | Live path stores invoice **JSON** in Blob only |
| 7 | Monthly KPI pack vs CFO planning model | Compare actual Azure/Twilio/OpenAI spend to `$85` fixed + `$0.022`/msg blended model |
| 8 | `catalog-update` Azure Function (if still desired) | Catalog Excel upload already live via dashboard → backend; Function may be redundant or reserved for automation |

---

## Dashboard / access control

| # | Item | Notes |
|---|---|---|
| 9 | Multi-user role-based accounts (RBAC) | Single admin login is live (`freshlineadmin@autothinker.org`) |
| 10 | Customer profile pages in the ops desk | Called out in Phase 5 plan; not shipped |
| 11 | Stronger session/auth hardening | Password auth is live; expand roles, audit, secret rotation as needed |

---

## Reliability / hardening (Phase 6)

| # | Item | Notes |
|---|---|---|
| 12 | Full end-to-end test suite | Ordering → confirm → dashboard → Blob invoice |
| 13 | Load testing | Voice-heavy and high message-volume scenarios |
| 14 | Security review | API keys, dashboard auth, Function auth, webhook validation |
| 15 | UAE data-residency verification | Confirm residency story for Azure UAE North + Twilio/OpenAI data paths |

---

## Documentation / architecture cleanup

| # | Item | Notes |
|---|---|---|
| 16 | Align docs/scaffold with live Orchestrator path | Some docs still mention LangGraph as the live webhook path |
| 17 | Refresh `docs/governance/PLAN.md` phase status | Phases 1–5 largely delivered in current form; mark remaining Phase 5/6 items explicitly |

---

## Suggested priority order

1. **PDF invoices** — finance/ops ask  
2. **WhatsApp list pickers / buttons** — chef UX polish  
3. **RBAC + customer profiles** — ops desk maturity  
4. **Address-validator + delivery-slot Functions** — fulfillment accuracy  
5. **E2E / load / security pack** — production hardening  
6. **CFO monthly KPI pack** — close the finance planning loop  

---

## Related documents

- Architecture brief: `docs/architecture/founder-architecture-design.md`  
- CFO cost note: `docs/cfo-cost-profitability.md`  
- Roadmap phases: `docs/governance/PLAN.md`  
- Presentations: `docs/presentations/`  
