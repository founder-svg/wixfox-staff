import uuid
from datetime import datetime
from sqlalchemy import Column, String, BigInteger, Integer, Numeric, Text, DateTime, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    langgraph_thread_id = Column(String(255), nullable=False)
    requesting_team = Column(String(50), nullable=False)  # 'sales', 'docs', 'pm', 'dev', 'finance'
    action_type = Column(String(100), nullable=False)  # 'send_quote', 'send_cold_batch', 'open_pr', 'overdue_notice'
    summary_text = Column(Text, nullable=False)
    payload = Column(JSON, nullable=False)
    channel_sent = Column(String(50), nullable=True)  # 'telegram', 'whatsapp'
    external_message_id = Column(String(255), nullable=True)
    status = Column(String(50), default="pending")  # 'pending', 'approved', 'rejected', 'edited'
    reviewer_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
    resolved_at = Column(DateTime(timezone=True), nullable=True)

class AgentAuditLog(Base):
    __tablename__ = "agent_audit_logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    thread_id = Column(String(255), nullable=True)
    team_name = Column(String(50), nullable=False)
    agent_name = Column(String(100), nullable=False)
    action_taken = Column(String(255), nullable=False)
    model_used = Column(String(100), nullable=True)
    tokens_used = Column(Integer, default=0)
    estimated_cost_inr = Column(Numeric(8, 4), default=0)
    status = Column(String(50), default="success")
    details = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
