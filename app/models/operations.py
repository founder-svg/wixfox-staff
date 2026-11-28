import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, Date, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proposal_id = Column(UUID(as_uuid=True), ForeignKey("proposals_sows.id", ondelete="SET NULL"), nullable=True)
    client_name = Column(String(255), nullable=False)
    project_name = Column(String(255), nullable=False)
    repo_url = Column(String(255), nullable=True)
    start_date = Column(Date, nullable=True)
    target_end_date = Column(Date, nullable=True)
    health_status = Column(String(50), default="on_track")  # 'on_track', 'at_risk', 'delayed', 'completed'
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

class ProjectTask(Base):
    __tablename__ = "project_tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    assigned_team = Column(String(50), nullable=False)  # 'pm_team', 'dev_team', 'human_dev'
    priority = Column(String(20), default="medium")
    status = Column(String(50), default="todo")  # 'todo', 'in_progress', 'pr_opened', 'review', 'done'
    github_pr_url = Column(Text, nullable=True)
    due_date = Column(Date, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)
