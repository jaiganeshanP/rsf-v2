"""Background Job Tracking & Processing Service (Capability 10)

Coordinates long-running background tasks (imports, bulk recalculation, exports)
with PostgreSQL durable job tracking and Redis/Celery queueing.
"""
from __future__ import annotations

import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import BackgroundJob, User


def create_job(
    db: Session,
    *,
    job_type: str,
    tenant_id: str | None = None,
    initial_payload: dict[str, Any] | None = None,
) -> BackgroundJob:
    """Create a durable background job record in QUEUED state."""
    job_id = f"job-{uuid.uuid4().hex[:16]}"
    job = BackgroundJob(
        job_id=job_id,
        tenant_id=tenant_id,
        job_type=job_type,
        status="QUEUED",
        progress_percent=0,
        result_payload=initial_payload or {},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def get_job(db: Session, job_id: str, tenant_id: str | None = None) -> dict[str, Any]:
    """Retrieve current status and progress of a background job."""
    job = db.get(BackgroundJob, job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    if tenant_id and job.tenant_id and job.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to job from different tenant",
        )
    return {
        "job_id": job.job_id,
        "tenant_id": job.tenant_id,
        "job_type": job.job_type,
        "status": job.status,
        "progress_percent": job.progress_percent,
        "result_payload": job.result_payload,
        "error_details": job.error_details,
        "created_at": job.created_at.isoformat(),
        "updated_at": job.updated_at.isoformat(),
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }


def update_job_progress(
    job_id: str,
    *,
    status: str,
    progress_percent: int,
    result_payload: dict[str, Any] | None = None,
    error_details: str | None = None,
):
    """Update job progress and status in an isolated database session."""
    with SessionLocal() as db:
        job = db.get(BackgroundJob, job_id)
        if job:
            job.status = status
            job.progress_percent = progress_percent
            if result_payload is not None:
                job.result_payload = result_payload
            if error_details is not None:
                job.error_details = error_details
            if status in ("COMPLETED", "FAILED", "CANCELLED"):
                job.completed_at = datetime.now(timezone.utc)
            db.commit()


def execute_bulk_import_task(job_id: str, items: list[dict[str, Any]], tenant_id: str | None = None):
    """Execute bulk import of skills in background thread with progress updates."""
    from app.models import Skill

    def _worker():
        try:
            update_job_progress(job_id, status="PROCESSING", progress_percent=10)
            total = len(items)
            processed = 0

            with SessionLocal() as db:
                for idx, item in enumerate(items):
                    s_name = item.get("name") or item.get("skill_name")
                    if s_name:
                        s_id = item.get("id") or item.get("skill_id") or f"S{uuid.uuid4().hex[:6].upper()}"
                        existing = db.execute(select(Skill).where(Skill.name == s_name)).scalars().first()
                        if not existing:
                            s_obj = Skill(
                                id=s_id,
                                name=s_name,
                                category=item.get("category", "Technical"),
                                definition=item.get("definition", f"Proficiency in {s_name}"),
                                skill_type=item.get("skill_type", "Technical"),
                            )
                            db.add(s_obj)
                            processed += 1
                    if idx % 25 == 0 and total > 0:
                        pct = int(10 + (idx / total) * 80)
                        update_job_progress(job_id, status="PROCESSING", progress_percent=pct)
                        db.flush()

                db.commit()

            update_job_progress(
                job_id,
                status="COMPLETED",
                progress_percent=100,
                result_payload={"total_submitted": total, "processed": processed, "message": f"Successfully processed {total} skills"},
            )
        except Exception as e:
            update_job_progress(job_id, status="FAILED", progress_percent=100, error_details=str(e))

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()
