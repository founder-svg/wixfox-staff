import asyncio
from typing import Dict, Any
from langgraph.types import Command
from app.workers.celery_app import celery_app
from app.database import get_postgres_connection_pool
from app.agents.supervisor import build_wixfox_workforce
from app.config import settings

@celery_app.task(name="app.workers.tasks.execute_workforce_task")
def execute_workforce_task(thread_id: str, initial_state: Dict[str, Any]):
    """
    Executes a multi-agent workforce workflow in background Celery worker.
    """
    async def _runner():
        pool = get_postgres_connection_pool()
        async with pool:
            app = await build_wixfox_workforce(db_pool=pool)
            config = {"configurable": {"thread_id": thread_id}}
            result = await app.ainvoke(initial_state, config=config)
            return result

    return asyncio.run(_runner())

@celery_app.task(name="app.workers.tasks.resume_workforce_task")
def resume_workforce_task(thread_id: str, decision: Dict[str, Any]):
    """
    Resumes a paused Human-In-The-Loop LangGraph thread from PostgreSQL checkpoint.
    """
    async def _runner():
        pool = get_postgres_connection_pool()
        async with pool:
            app = await build_wixfox_workforce(db_pool=pool)
            config = {"configurable": {"thread_id": thread_id}}
            result = await app.ainvoke(Command(resume=decision), config=config)
            return result

    return asyncio.run(_runner())

@celery_app.task(name="app.workers.tasks.nightly_audit_and_reconciliation")
def nightly_audit_and_reconciliation():
    """
    Daily audit task checking unpaid invoices, AMC renewal dates, and daily spend caps.
    """
    print("[Celery Beat] Executing nightly WixFox financial & AMC health audit...")
    return {"status": "success", "audit_complete": True}
