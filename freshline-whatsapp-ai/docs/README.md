# Freshline WhatsApp AI Ordering System

Multi‑agent AI system for automating chef ordering workflows over WhatsApp using Twilio, Azure OpenAI, LangGraph, Azure Functions, and a custom Freshline dashboard.

This monorepo contains:

- 🧠 Multi‑agent LangGraph backend  
- 📱 Twilio WhatsApp webhook  
- 🗂️ Azure Functions (order sync, catalog update, invoice generation, etc.)  
- 🖥️ Freshline Dashboard (Next.js)  
- 🗄️ Postgres database schema + migrations  
- ⚙️ Infrastructure-as-code for Azure  
- 📚 Architecture, governance, and agent specifications

---

## 🚀 Overview

Freshline serves restaurant chefs across Dubai who place orders via WhatsApp voice messages.  
This system automates the entire ordering workflow:

- Voice → Text transcription  
- SKU lookup using Freshline catalog  
- MOQ validation  
- Multi‑turn order building  
- WhatsApp buttons & list pickers  
- Delivery slot selection  
- Invoice generation  
- Address memory  
- Human‑in‑loop escalation  
- Dashboard sync for Freshline staff

The system is designed for **accuracy, reliability, and scale**, using a **10‑agent LangGraph architecture**.

---



## 🧠 Architecture Summary



### **Backend (Python + LangGraph)**

- Multi‑agent orchestration  
- Twilio webhook  
- Catalog matching  
- Quantity normalization  
- Order state machine  
- Invoice generation  
- Dashboard sync



### **Azure Functions**

- Order Sync  
- Catalog Update  
- Invoice Generator  
- Address Validator  
- Delivery Slot Checker



### **Dashboard (Next.js)**

- Conversations viewer  
- Order management  
- Customer profiles  
- Address book  
- Delivery slot & payment tracking



### **Infrastructure**

- Azure Container Apps  
- Azure Postgres  
- Azure Storage  
- Azure OpenAI  
- Twilio WhatsApp Business API

---

## 📦 Monorepo Structure

freshline-whatsapp-ai/
│
├── backend/                 # LangGraph multi-agent backend
├── azure-functions/         # Event-driven microservices
├── dashboard/               # Freshline staff dashboard (Next.js)
├── infra/                   # Azure + Twilio deployment configs
├── docs/                    # Architecture, specs, governance
└── .github/workflows/       # CI/CD pipelines

---

## 🧩 Multi-Agent System

The backend uses **10 specialized agents**:

1. Orchestrator Agent  
2. Transcription Agent  
3. Intent Agent  
4. Catalog Agent  
5. Quantity Agent  
6. Order Agent  
7. Address Agent  
8. Delivery Slot Agent  
9. Invoice Agent  
10. Dashboard Sync Agent  

Each agent has a dedicated spec in `docs/agent-specs/`.

---

## 📚 Documentation

All documentation lives under `/docs`:

### **Architecture**
- Founder Architecture Design Document (`architecture/founder-architecture-design.md`)
- System Architecture  
- Backend Architecture  
- Dashboard Architecture  
- Agent Boundaries  
- Tradeoffs  
- Sequence Diagrams  

### **Governance**
- AGENTS.md  
- SPEC.md  
- PLAN.md  
- TESTING.md  
- NON_GOALS.md  
- SAFETY.md  
- HUMAN_IN_LOOP.md  

### **API**
- Dashboard API  
- Twilio Webhook Spec  
- Backend API  

### **Database**
- Schema  
- Migrations  

---

## ⚙️ Tech Stack

### **Backend**
- Python  
- LangGraph  
- Azure OpenAI (Whisper + GPT‑4o)  
- Postgres  
- Redis (optional cache)  

### **Dashboard**
- Next.js  
- Tailwind CSS  
- Supabase/Postgres  

### **Infrastructure**
- Azure Container Apps  
- Azure Functions  
- Azure Storage  
- Azure Cognitive Search (optional vector DB)  
- Twilio WhatsApp API  

---

## 🛡️ Guardrails & Safety

The system includes guardrails at three layers:

1. **Input Guardrails**  
2. **Output Guardrails**  
3. **Workflow Guardrails**

Human‑in‑loop escalation is supported via the dashboard.

---

## 🧪 Testing

Tests are organized under:

backend/tests/
├── test_agents/
├── test_workflows/
├── test_twilio/
├── test_services/

---

## 📈 Roadmap

- Voice replies (TTS)  
- Inventory sync  
- Delivery tracking  
- Multi‑language support  
- Chef personalization  

---

## 🤝 Contributing

Please read:

- `docs/governance/SPEC.md`  
- `docs/governance/PLAN.md`  
- `docs/governance/AGENTS.md`  

before contributing.

---

## 📄 License

This project is licensed under a Proprietary License.
See the LICENSE file for details.

