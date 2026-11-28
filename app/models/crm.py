import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, JSON, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class Lead(Base):
    __tablename__ = "leads"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    company_name = Column(String(255), nullable=False)
    contact_name = Column(String(255), nullable=True)
    contact_email = Column(String(255), nullable=True)
    contact_phone = Column(String(50), nullable=True)
    website_url = Column(String(255), nullable=True)
    industry = Column(String(100), nullable=True)
    source = Column(String(100), default="wixfox_web")  # 'wixfox_web', 'linkedin', 'apollo', 'referral'
    icp_score = Column(Integer, CheckConstraint("icp_score BETWEEN 0 AND 100"), nullable=True)
    status = Column(String(50), default="new")  # 'new', 'enriched', 'outreach_queued', 'qualified', 'won', 'lost'
    research_notes = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
