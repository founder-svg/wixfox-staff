import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Numeric, Text, DateTime, JSON, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
from app.database import Base

class RateCard(Base):
    __tablename__ = "rate_cards"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    service_code = Column(String(50), unique=True, nullable=False)
    service_name = Column(String(255), nullable=False)
    base_rate_inr = Column(Numeric(12, 2), nullable=False)
    billing_unit = Column(String(50), nullable=False)  # 'fixed', 'per_hour', 'per_month'
    estimated_days = Column(Integer, nullable=False)
    default_deliverables = Column(JSON, nullable=False)
    is_active = Column(Boolean, default=True)

class ProposalSOW(Base):
    __tablename__ = "proposals_sows"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reference_no = Column(String(50), unique=True, nullable=False)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(255), nullable=False)
    scope_markdown = Column(Text, nullable=False)
    subtotal_inr = Column(Numeric(12, 2), nullable=False)
    gst_inr = Column(Numeric(12, 2), nullable=False)
    total_inr = Column(Numeric(12, 2), nullable=False)
    google_doc_url = Column(Text, nullable=True)
    pdf_storage_path = Column(Text, nullable=True)
    status = Column(String(50), default="draft")  # 'draft', 'pending_approval', 'approved', 'sent', 'signed'
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

class CompanyKnowledgeVector(Base):
    __tablename__ = "company_knowledge_vectors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    doc_type = Column(String(50), nullable=False)  # 'past_sow', 'case_study', 'sop', 'code_pattern'
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    metadata_ = Column("metadata", JSON, default=dict)
    embedding = Column(Vector(1536), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
