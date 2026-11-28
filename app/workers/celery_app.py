from celery import Celery
from app.config import settings

celery_app = Celery(
    "wixfox_workers",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,  # 30 min max per task
    beat_schedule={
        "daily-revenue-audit-nightly": {
            "task": "app.workers.tasks.nightly_audit_and_reconciliation",
            "schedule": 86400.0,  # Run daily
        },
    }
)
