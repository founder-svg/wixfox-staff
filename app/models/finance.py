import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Numeric, Date, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    invoice_no = Column(String(50), unique=True, nullable=False)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    client_name = Column(String(255), nullable=False)
    milestone_label = Column(String(255), nullable=True)  # e.g., '40% Advance', 'Monthly AMC'
    amount_inr = Column(Numeric(12, 2), nullable=False)
    gst_inr = Column(Numeric(12, 2), default=0)
    total_inr = Column(Numeric(12, 2), nullable=False)
    due_date = Column(Date, nullable=False)
    paid_date = Column(Date, nullable=True)
    status = Column(String(50), default="unpaid")  # 'unpaid', 'overdue', 'paid', 'cancelled'
    is_recurring_amc = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

class MonthlyRevenueSnapshot(Base):
    __tablename__ = "monthly_revenue_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    month_year = Column(String(7), unique=True, nullable=False)  # '2026-11'
    total_billed_inr = Column(Numeric(12, 2), default=0)
    total_collected_inr = Column(Numeric(12, 2), default=0)
    recurring_mrr_inr = Column(Numeric(12, 2), default=0)
    ai_api_cost_inr = Column(Numeric(10, 2), default=0)
    pending_receivables_inr = Column(Numeric(12, 2), default=0)
    executive_summary = Column(Text, nullable=True)
    generated_at = Column(DateTime(timezone=True), default=datetime.utcnow)
