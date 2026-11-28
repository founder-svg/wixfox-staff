-- Enable required PostgreSQL extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "vector";

-- ============================================================================
-- 1. SALES & CRM (Team 1)
-- ============================================================================
CREATE TABLE IF NOT EXISTS leads (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    company_name VARCHAR(255) NOT NULL,
    contact_name VARCHAR(255),
    contact_email VARCHAR(255),
    contact_phone VARCHAR(50),
    website_url VARCHAR(255),
    industry VARCHAR(100),
    source VARCHAR(100), -- 'wixfox_web', 'linkedin', 'apollo', 'referral'
    icp_score INTEGER CHECK (icp_score BETWEEN 0 AND 100),
    status VARCHAR(50) DEFAULT 'new', -- 'new', 'enriched', 'outreach_queued', 'qualified', 'won', 'lost'
    research_notes JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- 2. QUOTATIONS, SOWs & RAG KNOWLEDGE BASE (Team 2)
-- ============================================================================
CREATE TABLE IF NOT EXISTS rate_cards (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    service_code VARCHAR(50) UNIQUE NOT NULL, -- e.g., 'WEB_NEXTJS', 'CUSTOM_ERP', 'AMC_BASIC'
    service_name VARCHAR(255) NOT NULL,
    base_rate_inr NUMERIC(12, 2) NOT NULL,
    billing_unit VARCHAR(50) NOT NULL, -- 'fixed', 'per_hour', 'per_month'
    estimated_days INTEGER NOT NULL,
    default_deliverables JSONB NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS proposals_sows (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    reference_no VARCHAR(50) UNIQUE NOT NULL, -- e.g., 'WF-PROP-2026-001'
    lead_id UUID REFERENCES leads(id) ON DELETE SET NULL,
    title VARCHAR(255) NOT NULL,
    scope_markdown TEXT NOT NULL,
    subtotal_inr NUMERIC(12, 2) NOT NULL,
    gst_inr NUMERIC(12, 2) NOT NULL,
    total_inr NUMERIC(12, 2) NOT NULL,
    google_doc_url TEXT,
    pdf_storage_path TEXT,
    status VARCHAR(50) DEFAULT 'draft', -- 'draft', 'pending_approval', 'approved', 'sent', 'signed'
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Vector store of past 15-20 WixFox projects for accurate scoping & pricing
CREATE TABLE IF NOT EXISTS company_knowledge_vectors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    doc_type VARCHAR(50) NOT NULL, -- 'past_sow', 'case_study', 'sop', 'code_pattern'
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    embedding vector(1536),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS company_knowledge_vectors_embedding_idx 
    ON company_knowledge_vectors USING hnsw (embedding vector_cosine_ops);

-- ============================================================================
-- 3. PROJECT MANAGEMENT & DEVELOPMENT (Teams 3 & 4)
-- ============================================================================
CREATE TABLE IF NOT EXISTS projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID REFERENCES proposals_sows(id),
    client_name VARCHAR(255) NOT NULL,
    project_name VARCHAR(255) NOT NULL,
    repo_url VARCHAR(255),
    start_date DATE,
    target_end_date DATE,
    health_status VARCHAR(50) DEFAULT 'on_track', -- 'on_track', 'at_risk', 'delayed', 'completed'
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS project_tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    project_id UUID REFERENCES projects(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    assigned_team VARCHAR(50) NOT NULL, -- 'pm_team', 'dev_team', 'human_dev'
    priority VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(50) DEFAULT 'todo', -- 'todo', 'in_progress', 'pr_opened', 'review', 'done'
    github_pr_url TEXT,
    due_date DATE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- 4. FINANCE, INVOICES & MONTHLY REVENUE MONITOR (Team 5)
-- ============================================================================
CREATE TABLE IF NOT EXISTS invoices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    invoice_no VARCHAR(50) UNIQUE NOT NULL,
    project_id UUID REFERENCES projects(id) ON DELETE SET NULL,
    client_name VARCHAR(255) NOT NULL,
    milestone_label VARCHAR(255), -- e.g., '40% Advance', 'Monthly AMC'
    amount_inr NUMERIC(12, 2) NOT NULL,
    gst_inr NUMERIC(12, 2) DEFAULT 0,
    total_inr NUMERIC(12, 2) NOT NULL,
    due_date DATE NOT NULL,
    paid_date DATE,
    status VARCHAR(50) DEFAULT 'unpaid', -- 'unpaid', 'overdue', 'paid', 'cancelled'
    is_recurring_amc BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS monthly_revenue_snapshots (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    month_year VARCHAR(7) UNIQUE NOT NULL, -- '2026-11'
    total_billed_inr NUMERIC(12, 2) DEFAULT 0,
    total_collected_inr NUMERIC(12, 2) DEFAULT 0,
    recurring_mrr_inr NUMERIC(12, 2) DEFAULT 0,
    ai_api_cost_inr NUMERIC(10, 2) DEFAULT 0,
    pending_receivables_inr NUMERIC(12, 2) DEFAULT 0,
    executive_summary TEXT,
    generated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- 5. HUMAN-IN-THE-LOOP APPROVALS & AUDIT GOVERNANCE
-- ============================================================================
CREATE TABLE IF NOT EXISTS approval_requests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    langgraph_thread_id VARCHAR(255) NOT NULL,
    requesting_team VARCHAR(50) NOT NULL, -- 'sales', 'docs', 'pm', 'dev', 'finance'
    action_type VARCHAR(100) NOT NULL, -- 'send_quote', 'send_cold_batch', 'open_pr', 'overdue_notice'
    summary_text TEXT NOT NULL,
    payload JSONB NOT NULL,
    channel_sent VARCHAR(50), -- 'telegram', 'whatsapp'
    external_message_id VARCHAR(255),
    status VARCHAR(50) DEFAULT 'pending', -- 'pending', 'approved', 'rejected', 'edited'
    reviewer_notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS agent_audit_logs (
    id BIGSERIAL PRIMARY KEY,
    thread_id VARCHAR(255),
    team_name VARCHAR(50) NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    action_taken VARCHAR(255) NOT NULL,
    model_used VARCHAR(100),
    tokens_used INTEGER DEFAULT 0,
    estimated_cost_inr NUMERIC(8, 4) DEFAULT 0,
    status VARCHAR(50) DEFAULT 'success',
    details JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Initial seed data for Rate Cards
INSERT INTO rate_cards (service_code, service_name, base_rate_inr, billing_unit, estimated_days, default_deliverables)
VALUES
('WEB_FULLSTACK', 'Fullstack Web App (Next.js + FastAPI + Postgres)', 150000.00, 'fixed', 21, 
 '["Responsive frontend with Next.js 14", "Robust FastAPI backend with async SQLAlchemy", "PostgreSQL database design", "Authentication & RBAC", "Docker & deployment setup"]'::jsonb),
('AI_AGENT_SYSTEM', 'Autonomous AI Multi-Agent System (LangGraph + RAG)', 250000.00, 'fixed', 30, 
 '["Hierarchical multi-agent supervisor with LangGraph", "pgvector similarity search RAG pipeline", "Human-in-the-loop Telegram/WhatsApp approvals", "Celery & Redis async execution", "Production monitoring & audit logs"]'::jsonb),
('CUSTOM_ERP_CRM', 'Custom Enterprise ERP / CRM System', 350000.00, 'fixed', 45, 
 '["Custom sales & pipeline management", "Automated invoicing & financial ledger", "Customer portal with auth", "Document generation & digital signatures", "Admin reporting dashboard"]'::jsonb),
('AMC_BASIC', 'Monthly Maintenance & AI Operations Retainer', 35000.00, 'per_month', 30, 
 '["24/7 Server & database uptime monitoring", "Security patches & dependency updates", "Prompt tuning & model optimization", "Up to 15 hours custom feature enhancements"]'::jsonb)
ON CONFLICT (service_code) DO NOTHING;
