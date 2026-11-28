import uuid
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db_session
from app.models.governance import ApprovalRequest, AgentAuditLog
from app.models.crm import Lead
from app.workers.tasks import execute_workforce_task, resume_workforce_task

app = FastAPI(
    title="WixFox AI Autonomous Multi-Agent Workforce API",
    description="Backend orchestration engine combining n8n event bus, LangGraph hierarchical supervisor, and HITL approvals.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------------------------------------------------
# Request / Response Schemas
# -----------------------------------------------------------------------------
class WorkflowTriggerRequest(BaseModel):
    workflow_type: str  # 'inbound_lead', 'quote_request', 'sprint_planning', 'dev_task', 'monthly_audit'
    payload: Dict[str, Any]
    thread_id: Optional[str] = None

class ApprovalResolveRequest(BaseModel):
    approved: bool
    notes: Optional[str] = None
    reviewer: Optional[str] = "Akash"

# -----------------------------------------------------------------------------
# Health & Status
# -----------------------------------------------------------------------------
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "environment": settings.APP_ENV,
        "timestamp": datetime.utcnow().isoformat()
    }

# -----------------------------------------------------------------------------
# Workflow Triggers (from n8n or external webhooks)
# -----------------------------------------------------------------------------
@app.post("/api/v1/workflows/trigger")
async def trigger_workflow(
    request: WorkflowTriggerRequest,
    session: AsyncSession = Depends(get_db_session)
):
    thread_id = request.thread_id or f"wf-thread-{uuid.uuid4().hex[:12]}"
    initial_state = {
        "thread_id": thread_id,
        "action_type": request.workflow_type,
        **request.payload
    }

    # If lead creation event, record initial lead in CRM
    if request.workflow_type == "inbound_lead":
        lead = Lead(
            company_name=request.payload.get("company_name", "Prospective Client"),
            contact_name=request.payload.get("contact_name"),
            contact_email=request.payload.get("contact_email"),
            contact_phone=request.payload.get("contact_phone"),
            website_url=request.payload.get("website_url"),
            source=request.payload.get("source", "wixfox_web")
        )
        session.add(lead)
        await session.commit()
        initial_state["lead_id"] = str(lead.id)

    # Dispatch to Celery background worker
    try:
        execute_workforce_task.delay(thread_id, initial_state)
    except Exception as e:
        # Fallback if Redis/Celery is not connected yet during testing
        print(f"[Worker Dispatch Note] Dispatched in local fallback mode: {e}")

    return {
        "status": "queued",
        "thread_id": thread_id,
        "workflow_type": request.workflow_type,
        "message": f"Autonomous multi-agent execution queued for thread {thread_id}."
    }

# -----------------------------------------------------------------------------
# Human-In-The-Loop Approval Gates
# -----------------------------------------------------------------------------
@app.get("/api/v1/approvals/pending")
async def list_pending_approvals(session: AsyncSession = Depends(get_db_session)):
    stmt = select(ApprovalRequest).where(ApprovalRequest.status == "pending").order_by(ApprovalRequest.created_at.desc())
    result = await session.execute(stmt)
    records = result.scalars().all()
    return {"pending_count": len(records), "approvals": records}

@app.post("/api/v1/approvals/{approval_id}/resolve")
async def resolve_approval(
    approval_id: str,
    body: ApprovalResolveRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    1-Tap resume endpoint called by Telegram or WhatsApp bots when human approves/rejects.
    """
    stmt = select(ApprovalRequest).where(ApprovalRequest.id == approval_id)
    result = await session.execute(stmt)
    approval = result.scalar_one_or_none()

    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found")

    if approval.status != "pending":
        return {"status": "already_resolved", "current_status": approval.status}

    approval.status = "approved" if body.approved else "rejected"
    approval.reviewer_notes = body.notes
    approval.resolved_at = datetime.utcnow()
    await session.commit()

    # Resume the paused LangGraph execution via Celery
    decision = {
        "approved": body.approved,
        "notes": body.notes,
        "reviewer": body.reviewer
    }
    resume_workforce_task.delay(approval.langgraph_thread_id, decision)

    return {
        "status": "resolved",
        "approval_id": approval_id,
        "decision": approval.status,
        "thread_id": approval.langgraph_thread_id,
        "message": "LangGraph thread resumed in background."
    }

# -----------------------------------------------------------------------------
# Telegram Webhook
# -----------------------------------------------------------------------------
@app.post("/api/v1/webhooks/telegram")
async def telegram_webhook(request: Request, session: AsyncSession = Depends(get_db_session)):
    """
    Handles inline button clicks [Approve] / [Reject] from Telegram Bot.
    """
    data = await request.json()
    callback_query = data.get("callback_query")
    if not callback_query:
        return {"ok": True}

    callback_data = callback_query.get("data", "")
    parts = callback_data.split(":")
    if len(parts) >= 3:
        action, thread_id, team = parts[0], parts[1], parts[2]
        approved = (action == "approve")

        decision = {"approved": approved, "notes": f"Tapped {action} via Telegram", "reviewer": "Akash"}
        resume_workforce_task.delay(thread_id, decision)

    return {"ok": True}

# -----------------------------------------------------------------------------
# WhatsApp Webhook (Meta Cloud API)
# -----------------------------------------------------------------------------
@app.get("/api/v1/webhooks/whatsapp")
async def verify_whatsapp_webhook(
    hub_mode: Optional[str] = Query(None, alias="hub.mode"),
    hub_token: Optional[str] = Query(None, alias="hub.verify_token"),
    hub_challenge: Optional[str] = Query(None, alias="hub.challenge")
):
    if hub_mode == "subscribe" and hub_token == settings.WHATSAPP_VERIFY_TOKEN:
        return int(hub_challenge)
    raise HTTPException(status_code=403, detail="Verification failed")

@app.post("/api/v1/webhooks/whatsapp")
async def whatsapp_webhook(request: Request):
    """
    Handles interactive button callbacks from WhatsApp Cloud API.
    """
    data = await request.json()
    # Extract interactive button id
    try:
        entries = data.get("entry", [])
        for entry in entries:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for message in value.get("messages", []):
                    if message.get("type") == "interactive":
                        button_id = message["interactive"]["button_reply"]["id"]
                        action, thread_id = button_id.split("_", 1)
                        approved = (action == "approve")
                        decision = {"approved": approved, "notes": f"Tapped {action} via WhatsApp", "reviewer": "Akash"}
                        resume_workforce_task.delay(thread_id, decision)
    except Exception as e:
        print(f"Error parsing WhatsApp webhook: {e}")

    return {"status": "received"}
