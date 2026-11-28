# WixFox Autonomous Multi-Agent Workforce

Self-hosted, 24/7 autonomous multi-agent workforce for **WixFox** ([www.wixfox.com](https://www.wixfox.com)) operating at **₹0/Month** using **GitHub as Primary Compute & State Store** or via Docker VPS.

---

## 25 AI Employees across 5 Autonomous Teams

| Team | Focus Area | Deliverables & Responsibilities |
| :--- | :--- | :--- |
| **Team 1: Sales & Marketing** | B2B Lead Gen & Content | Market gap research, LinkedIn thought-leadership hooks, SEO copy, ICP 0-100 scoring, hyper-personalized cold outreach. |
| **Team 2: Quotations & SOW** | Scoping & Commercials | RAG analysis over past WixFox projects, Rate Card mapping, 18% GST calculation, 40/30/30 milestones, MSA clauses, and Telegram quote approval cards. |
| **Team 3: Project Management** | Sprints & Velocity | SOW-to-sprint task breakdowns, git commit velocity auditing, client dependency reminders, weekly progress summaries, scope-creep guards. |
| **Team 4: Dev & Programming** | Engineering & QA | GitHub issue triaging, React/Next.js/Tailwind components, FastAPI async endpoints, pytest unit test suites, and GitHub Pull Request packaging. |
| **Team 5: Revenue & Finance** | FinOps & Health | Invoices reconciliation, AMC maintenance contract renewal watchdogs, polite payment nudges, free-quota tracking (0 INR spend guarantee), and CFO monthly P&L digests. |

---

## ⚡ Offline Autonomous Task Assignment (Agents Work While You Sleep)

You can assign tasks to any agent at any time. The agents will **continue executing them autonomously in the background even when you are offline or close your laptop**:

### 1. Assign via GitHub Issue (Easiest & Free)
1. Open a new Issue in `founder-svg/wixfox-staff`.
2. Add label: `assign:dev`, `assign:sales`, `assign:docs`, `assign:pm`, or `assign:finance` (or add `agent-task`).
3. Title & description: State what you want built or researched.
4. **Result:** GitHub Actions boots automatically, assigns the agent, posts step-by-step progress comments on the issue, generates deliverables in `deliverables/<team>/`, commits them, and alerts your Telegram when finished!

### 2. Assign via Telegram Bot (From Your Phone)
Send a direct message to your WixFox Telegram Bot:
```text
/assign dev Build Stripe payment webhook with HMAC validation
/assign sales Enrich 5 chemical manufacturer leads in Vadodara
/assign docs Generate SOW for AI chatbot with ₹1.5L budget
/tasks  (Lists all pending background tasks)
```
The Cloudflare Worker edge proxy instantly dispatches the task to the autonomous worker queue.

### 3. Assign via CLI (Local / Terminal)
```bash
# Assign and queue for offline background execution:
python src/assign_task.py --team dev --title "JWT Middleware" --desc "Add bearer token auth to FastAPI"

# Assign and run immediately:
python src/assign_task.py --team sales --title "Target Surat SMBs" --desc "Enrich textile exporters" --run

# List active offline tasks:
python src/assign_task.py --list
```

---

## Zero-Cost ("₹0/Month") Architecture

```
┌────────────────────────────────────────────────────────────────────────────┐
│                   FREE TRIGGERS & EXTERNAL CHANNELS                        │
│  • GitHub Actions Cron (Runs every 4 hrs + 9 PM Daily Digest + Hourly)     │
│  • Cloudflare Workers (Free Webhook Proxy: wixfox.com / Telegram / Gmail)  │
│  • GitHub Issues (Assign task -> Agents execute offline)                   │
└─────────────────────────────────────┬──────────────────────────────────────┘
                                      │ repository_dispatch / cron
                                      ▼
┌────────────────────────────────────────────────────────────────────────────┐
│             GITHUB REPOSITORY = SERVER + CODE + AUDIT STORAGE              │
│                                                                            │
│  [GitHub Actions Linux Runners — 2,000 Free Mins/Month on Private Repo]    │
│   Runs Python LangGraph Engine -> Executes 5 Teams (25 AI Employees)       │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │  Team 1: Sales & Marketing (5 Agents)  ──► commits /reports/sales/   │  │
│  │  Team 2: Docs, Quotes & SOW (5 Agents) ──► commits /reports/docs/    │  │
│  │  Team 3: Project Management (5 Agents) ──► commits /reports/pm/      │  │
│  │  Team 4: Dev & Programming  (5 Agents) ──► opens GitHub PRs          │  │
│  │  Team 5: Revenue & Finance  (5 Agents) ──► commits /reports/finance/ │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└───────────────┬───────────────────────────────────────────┬────────────────┘
                │                                           │
                ▼                                           ▼
┌───────────────────────────────────────┐ ┌──────────────────────────────────┐
│     FREE DATABASE & AI BRAIN          │ │   FREE APPROVAL & REPORT BOT     │
│  • Supabase Free (500MB Postgres +     │ │  • Telegram Bot API (100% Free)  │
│    pgvector) — auto-pinged on cron    │ │  • Sends 9 PM Daily Team Reports │
│  • Free LLMs: Google Gemini Flash,    │ │  • Inline [Approve]/[Reject]     │
│    Groq (Llama 3.3), GitHub Models    │ │    buttons trigger GitHub action │
└───────────────────────────────────────┘ └──────────────────────────────────┘
```

---

## Repository Structure

```text
wixfox-staff/
├── .github/
│   └── workflows/
│       ├── 01_sales_marketing_cycle.yml   # Cron: Runs every 4 hrs
│       ├── 02_pm_finance_check.yml        # Cron: Runs daily at 10:00 AM IST
│       ├── 03_dev_quote_on_demand.yml     # Triggered by GitHub Issue or webhook
│       ├── 04_daily_ceo_report.yml        # Cron: Runs daily at 9:00 PM IST -> Telegram digest
│       └── 05_autonomous_task_worker.yml  # Executes assigned offline tasks (hourly + issues)
│
├── .tasks/
│   └── tasks.json                         # Persistent offline task ledger & queue
│
├── deliverables/                          # Output artifacts from assigned offline tasks
│   ├── dev/
│   ├── sales/
│   ├── docs/
│   ├── pm/
│   └── finance/
│
├── reports/                               # Daily Markdown team reports
│   └── 2026-11-28/
│       ├── 01_sales_marketing_report.md
│       ├── 02_docs_quotes_report.md
│       ├── 03_project_mgmt_report.md
│       ├── 04_dev_engineering_report.md
│       ├── 05_revenue_finance_report.md
│       └── EXECUTIVE_DAILY_BRIEF.md
│
├── src/
│   ├── core/
│   │   ├── llm_router.py                  # Multi-model router (Gemini Flash + Groq fallback)
│   │   ├── db.py                          # Supabase client + keep-alive ping
│   │   ├── task_manager.py                # Persistent offline task ledger
│   │   ├── autonomous_worker.py           # Multi-step autonomous task executor
│   │   └── telegram_notifier.py           # Telegram notification & HITL cards
│   ├── teams/
│   │   ├── sales_marketing/               # 5 agents + LangGraph parallel graph
│   │   ├── docs_quotes/                   # 5 agents + RateCard calculator
│   │   ├── project_mgmt/                  # 5 agents + sprint velocity tracker
│   │   ├── dev_engineering/               # 5 agents + GitHub PR packager
│   │   └── revenue_finance/               # 5 agents + MRR/invoice auditor
│   ├── assign_task.py                     # CLI task assignment utility
│   ├── run_workforce.py                   # Master CLI runner called by cron
│   └── run_sales_test.py                  # Standalone test runner for Team 1
│
├── cloudflare_worker/
│   └── webhook_bridge.js                  # Free edge proxy -> triggers GitHub Actions
│
├── docker-compose.yml                     # Optional self-hosted VPS alternative
└── pyproject.toml / requirements.txt
```

---

## Free-Tier Secrets Configuration

Add these in GitHub under **Settings > Secrets and variables > Actions**:
- `GEMINI_API_KEY`: Google AI Studio Key (free)
- `GROQ_API_KEY`: Groq API Key (free)
- `SUPABASE_URL` & `SUPABASE_KEY`: Supabase Project credentials (free)
- `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID`: Telegram Bot API credentials
- `GH_TOKEN`: GitHub Personal Access Token (or uses default `GITHUB_TOKEN`)
