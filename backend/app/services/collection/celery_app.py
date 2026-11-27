"""Optional Celery + Redis worker & Celery Beat scheduler wiring for horizontal scaling.

Gracefully degrades cleanly when Celery is not installed in lightweight dev/test environments,
while providing full task & Beat schedule definitions for production Redis+Celery deployments.
"""
from __future__ import annotations

from typing import Any

from app.config import get_settings
from app.database import SessionLocal
from app.models import DataSource
from app.services.collection.crawler import run_source_crawl
from app.services.collection.scheduler import run_due_crawls

settings = get_settings()

try:
    from celery import Celery
    from celery.schedules import crontab
except ImportError:  # pragma: no cover - optional worker runtime
    Celery = None
    crontab = None


def create_celery_app() -> Any:
    if Celery is None:
        return None
    app = Celery("rsf_collection", broker=settings.redis_url, backend=settings.redis_url)
    app.conf.update(
        task_serializer="json",
        result_serializer="json",
        accept_content=["json"],
        timezone="UTC",
        enable_utc=True,
        worker_prefetch_multiplier=1,
        task_acks_late=True,
        beat_schedule={
            "run-due-crawls-every-hour": {
                "task": "collection.run_due_crawls_task",
                "schedule": crontab(minute=0) if crontab else 3600.0,
                "args": (25,),
            },
        },
    )
    return app


celery_app = create_celery_app()


def execute_source_crawl_task(source_id: int) -> dict[str, Any]:
    with SessionLocal() as db:
        source = db.get(DataSource, source_id)
        if source is None:
            return {"status": "not_found", "source_id": source_id}
        job = run_source_crawl(db, source, trigger_type="scheduled")
        return {
            "job_uid": job.job_uid,
            "status": job.status,
            "records_extracted": job.records_extracted,
        }


def execute_due_crawls_task(limit: int = 25) -> dict[str, Any]:
    with SessionLocal() as db:
        jobs = run_due_crawls(db, limit=limit)
        return {"executed_jobs": [j.job_uid for j in jobs], "count": len(jobs)}


if celery_app is not None:  # pragma: no cover - wired when Celery runtime installed
    celery_app.task(name="collection.run_source_crawl_task")(execute_source_crawl_task)
    celery_app.task(name="collection.run_due_crawls_task")(execute_due_crawls_task)

