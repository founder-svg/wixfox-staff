# WixFox Autonomous Multi-Agent Workforce

Self-hosted, 24/7 autonomous multi-agent workforce for **WixFox** ([www.wixfox.com](https://www.wixfox.com)).

The system decouples **event ingestion and scheduling** (`n8n` + `Redis`) from **stateful AI reasoning and human approvals** (`FastAPI` + `LangGraph` + `PostgreSQL 16/pgvector`), ensuring uninterrupted background execution while offline.

---

## Architecture Overview

```
                         ┌─────────────────────────────────────────┐
                         │       EXTERNAL TRIGGERS & CHANNELS      │
                         │  • wixfox.com Lead Form / Webhooks      │
                         │  • Gmail / LinkedIn / Apollo Scrapers   │
                         │  • GitHub Webhooks / Razorpay Webhooks  │
                         │  • n8n Cron Jobs (Daily/Monthly Audits) │
                         └────────────────────┬────────────────────┘
                                              │
                                              ▼
┌───────────────────────────────────────────────────────────────────────────────────┐
│                         n8n (Event Ingestion & Action Bus)                        │
│  • Receives webhooks & schedules cron triggers (9 AM lead run, 1st-of-month P&L)  │
│  • Pushes jobs to FastAPI / Redis Queue                                           │
│  • Executes approved external actions (Send Gmail, Create Doc, Post WhatsApp)    │
└───────────────────┬───────────────────────────────────────────▲───────────────────┘
                    │ POST /api/v1/workflows/trigger            │ Outbound Action
                    ▼                                           │ Webhook
┌───────────────────────────────────────────────────────────────┴───────────────────┐
│                   PYTHON CORE ENGINE (FastAPI + Celery + LangGraph)               │
│                                                                                   │
│  ┌─────────────────────────────────────────────────────────────────────────────┐  │
│  │                    TOP-LEVEL SUPERVISOR AGENT (CEO Router)                  │  │
│  │   Reads shared state -> Delegates via handoff tools -> Enforces HITL gates  │  │
│  └───┬─────────────────┬─────────────────┬─────────────────┬───────────────────┘  │
│      │                 │                 │                 │                      │
│      ▼                 ▼                 ▼                 ▼                      │
│  [1. Sales]        [2. Docs/SOW]     [3. PM Team]      [4. Dev Team]   [5. FinOps]│
│  Subgraph          Subgraph          Subgraph          Subgraph        Subgraph   │
│  (Scraper,         (Rate Card,       (Sprint Splitter, (Docker Sandbox,(Invoices, │
│   Qualifier)        PDF/Doc Builder)  Status Tracker)   GitHub PR Bot)  MRR/AMC)  │
│                                                                                   │
│  ══════════════ HUMAN-IN-THE-LOOP (HITL) INTERRUPT CHECKPOINT ══════════════════  │
│  LangGraph pauses execution (`interrupt`) & saves state to PostgreSQL             │
└───────────────────────────────────────┬───────────────────────────────────────────┘
                                        │
                    ┌───────────────────┴───────────────────┐
                    ▼                                       ▼
┌───────────────────────────────────────┐ ┌─────────────────────────────────────────┐
│     POSTGRESQL 16 + pgvector          │ │   APPROVAL BOT (Telegram / WhatsApp)    │
│  • LangGraph Checkpointer (State)     │ │  • Sends summary + PDF/PR link to Akash │
│  • CRM Leads, Quotes, SOWs, Projects  │ │  • Inline Buttons: [Approve] [Reject]   │
│  • Invoices, AMCs, Audit & Spend Logs │ │  • Callback resumes LangGraph thread_id │
│  • Vector Embeddings (Past 20 SOWs)   │ │                                         │
└───────────────────────────────────────┘ └─────────────────────────────────────────┘
```

---

## 5 Specialized Team Subgraphs

1. **Sales Team (`app/agents/teams/sales_team.py`)**:
   - Enriches incoming leads & calculates ICP score (0-100).
   - Drafts hyper-personalized cold outreach emails.
   - Enforces human approval before sending cold batches.

2. **Docs / SOW Team (`app/agents/teams/docs_team.py`)**:
   - RAG similarity search over past 15-20 WixFox SOWs + dynamic Rate Cards.
   - Generates detailed scopes with subtotal, 18% GST, and deliverables.
   - Pauses via `interrupt()` and pings Akash on Telegram/WhatsApp with a 1-tap approval card.

3. **PM Team (`app/agents/teams/pm_team.py`)**:
   - Splits approved SOWs into modular sprint tasks (`dev_team` vs `pm_team`).
   - Monitors project health status and milestones.

4. **Dev Team (`app/agents/teams/dev_team.py`)**:
   - Reads specifications/issues, writes clean async code & unit test suites.
   - Pauses at HITL approval gate before touching branches or opening PRs.
   - Creates GitHub Pull Requests on `founder-svg/wixfox-staff`.

5. **FinOps Team (`app/agents/teams/finance_team.py`)**:
   - Tracks overdue invoices and recurring AMC retainers.
   - Aggregates monthly revenue snapshots, MRR, and AI API operational costs.

---

## Quickstart & Local Deployment

### 1. Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Git

### 2. Configure Environment
```bash
cp .env.example .env
# Fill in your OpenAI API Key, Telegram Bot Token, WhatsApp credentials, and GitHub Token
```

### 3. Start Single VPS Stack via Docker Compose
```bash
docker compose up -d --build
```

Services will boot up:
- **FastAPI API & Engine:** [http://localhost:8000](http://localhost:8000) (Docs at `/docs`)
- **n8n Automation Engine:** [http://localhost:5678](http://localhost:5678)
- **PostgreSQL 16 + pgvector:** `localhost:5432`
- **Redis 7:** `localhost:6379`
- **Celery Worker & Beat:** Background execution daemon

---

## API Endpoints

- `POST /api/v1/workflows/trigger`: Ingests events from n8n or webhooks into Celery.
- `GET /api/v1/approvals/pending`: Lists all items paused at Human-In-The-Loop checkpoints.
- `POST /api/v1/approvals/{approval_id}/resolve`: 1-tap resume endpoint called by Telegram/WhatsApp bots.
- `POST /api/v1/webhooks/telegram`: Receives Telegram `[Approve]` and `[Reject]` callback queries.
- `GET/POST /api/v1/webhooks/whatsapp`: Meta WhatsApp Cloud API verification and interactive button listener.
- `GET /health`: Service health status.
