"""Initial schema for WixFox workforce

Revision ID: 001_initial_schema
Revises: 
Create Date: 2026-11-28 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import pgvector

revision: str = '001_initial_schema'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "vector"')

    # Leads table
    op.create_table(
        'leads',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('company_name', sa.String(255), nullable=False),
        sa.Column('contact_name', sa.String(255), nullable=True),
        sa.Column('contact_email', sa.String(255), nullable=True),
        sa.Column('contact_phone', sa.String(50), nullable=True),
        sa.Column('website_url', sa.String(255), nullable=True),
        sa.Column('industry', sa.String(100), nullable=True),
        sa.Column('source', sa.String(100), nullable=True, server_default='wixfox_web'),
        sa.Column('icp_score', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(50), nullable=True, server_default='new'),
        sa.Column('research_notes', postgresql.JSONB(astext_type=sa.Text()), server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.CheckConstraint('icp_score BETWEEN 0 AND 100', name='check_icp_score_range')
    )

    # Rate cards table
    op.create_table(
        'rate_cards',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('service_code', sa.String(50), unique=True, nullable=False),
        sa.Column('service_name', sa.String(255), nullable=False),
        sa.Column('base_rate_inr', sa.Numeric(12, 2), nullable=False),
        sa.Column('billing_unit', sa.String(50), nullable=False),
        sa.Column('estimated_days', sa.Integer(), nullable=False),
        sa.Column('default_deliverables', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default='true')
    )

    # Proposals SOWs table
    op.create_table(
        'proposals_sows',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('reference_no', sa.String(50), unique=True, nullable=False),
        sa.Column('lead_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('leads.id', ondelete='SET NULL'), nullable=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('scope_markdown', sa.Text(), nullable=False),
        sa.Column('subtotal_inr', sa.Numeric(12, 2), nullable=False),
        sa.Column('gst_inr', sa.Numeric(12, 2), nullable=False),
        sa.Column('total_inr', sa.Numeric(12, 2), nullable=False),
        sa.Column('google_doc_url', sa.Text(), nullable=True),
        sa.Column('pdf_storage_path', sa.Text(), nullable=True),
        sa.Column('status', sa.String(50), server_default='draft'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )

    # Knowledge vectors
    op.create_table(
        'company_knowledge_vectors',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('doc_type', sa.String(50), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default='{}'),
        sa.Column('embedding', pgvector.sqlalchemy.Vector(1536), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )
    op.execute('CREATE INDEX IF NOT EXISTS company_knowledge_vectors_embedding_idx ON company_knowledge_vectors USING hnsw (embedding vector_cosine_ops)')

    # Projects
    op.create_table(
        'projects',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('proposal_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('proposals_sows.id', ondelete='SET NULL'), nullable=True),
        sa.Column('client_name', sa.String(255), nullable=False),
        sa.Column('project_name', sa.String(255), nullable=False),
        sa.Column('repo_url', sa.String(255), nullable=True),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('target_end_date', sa.Date(), nullable=True),
        sa.Column('health_status', sa.String(50), server_default='on_track'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )

    # Project Tasks
    op.create_table(
        'project_tasks',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('project_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('assigned_team', sa.String(50), nullable=False),
        sa.Column('priority', sa.String(20), server_default='medium'),
        sa.Column('status', sa.String(50), server_default='todo'),
        sa.Column('github_pr_url', sa.Text(), nullable=True),
        sa.Column('due_date', sa.Date(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )

    # Invoices
    op.create_table(
        'invoices',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('invoice_no', sa.String(50), unique=True, nullable=False),
        sa.Column('project_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('projects.id', ondelete='SET NULL'), nullable=True),
        sa.Column('client_name', sa.String(255), nullable=False),
        sa.Column('milestone_label', sa.String(255), nullable=True),
        sa.Column('amount_inr', sa.Numeric(12, 2), nullable=False),
        sa.Column('gst_inr', sa.Numeric(12, 2), server_default='0'),
        sa.Column('total_inr', sa.Numeric(12, 2), nullable=False),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('paid_date', sa.Date(), nullable=True),
        sa.Column('status', sa.String(50), server_default='unpaid'),
        sa.Column('is_recurring_amc', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )

    # Monthly revenue snapshots
    op.create_table(
        'monthly_revenue_snapshots',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('month_year', sa.String(7), unique=True, nullable=False),
        sa.Column('total_billed_inr', sa.Numeric(12, 2), server_default='0'),
        sa.Column('total_collected_inr', sa.Numeric(12, 2), server_default='0'),
        sa.Column('recurring_mrr_inr', sa.Numeric(12, 2), server_default='0'),
        sa.Column('ai_api_cost_inr', sa.Numeric(10, 2), server_default='0'),
        sa.Column('pending_receivables_inr', sa.Numeric(12, 2), server_default='0'),
        sa.Column('executive_summary', sa.Text(), nullable=True),
        sa.Column('generated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )

    # Approval requests
    op.create_table(
        'approval_requests',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('uuid_generate_v4()')),
        sa.Column('langgraph_thread_id', sa.String(255), nullable=False),
        sa.Column('requesting_team', sa.String(50), nullable=False),
        sa.Column('action_type', sa.String(100), nullable=False),
        sa.Column('summary_text', sa.Text(), nullable=False),
        sa.Column('payload', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('channel_sent', sa.String(50), nullable=True),
        sa.Column('external_message_id', sa.String(255), nullable=True),
        sa.Column('status', sa.String(50), server_default='pending'),
        sa.Column('reviewer_notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True)
    )

    # Agent audit logs
    op.create_table(
        'agent_audit_logs',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('thread_id', sa.String(255), nullable=True),
        sa.Column('team_name', sa.String(50), nullable=False),
        sa.Column('agent_name', sa.String(100), nullable=False),
        sa.Column('action_taken', sa.String(255), nullable=False),
        sa.Column('model_used', sa.String(100), nullable=True),
        sa.Column('tokens_used', sa.Integer(), server_default='0'),
        sa.Column('estimated_cost_inr', sa.Numeric(8, 4), server_default='0'),
        sa.Column('status', sa.String(50), server_default='success'),
        sa.Column('details', postgresql.JSONB(astext_type=sa.Text()), server_default='{}'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'))
    )

def downgrade() -> None:
    op.drop_table('agent_audit_logs')
    op.drop_table('approval_requests')
    op.drop_table('monthly_revenue_snapshots')
    op.drop_table('invoices')
    op.drop_table('project_tasks')
    op.drop_table('projects')
    op.drop_table('company_knowledge_vectors')
    op.drop_table('proposals_sows')
    op.drop_table('rate_cards')
    op.drop_table('leads')
