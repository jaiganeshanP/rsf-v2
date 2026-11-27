from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    CrawlJob,
    CrawlLog,
    CrawlPage,
    DataQuality,
    DataSource,
    ExtractedRecord,
    NormalizedData,
    ReviewQueue,
    SourceHealth,
)
from app.services.collection.crawler import FetcherFn, run_source_crawl
from app.services.collection.permissions import ALLOWED_CRAWL_STATUSES, is_job_retry_eligible
from app.services.collection.security import apply_retention_policy, write_change_history, write_crawl_log

FREQUENCY_HOURS: dict[str, int] = {
    "daily": 24,
    "weekly": 24 * 7,
    "monthly": 24 * 30,
}


def compute_next_schedule(
    crawl_frequency: str,
    *,
    custom_interval_hours: int | None = None,
    from_dt: datetime | None = None,
) -> datetime:
    base = from_dt or datetime.now(timezone.utc)
    if crawl_frequency == "custom" and custom_interval_hours:
        hours = max(1, int(custom_interval_hours))
    else:
        hours = FREQUENCY_HOURS.get(crawl_frequency, 24 * 7)
    return base + timedelta(hours=hours)


def update_source_schedule(
    db: Session,
    source: DataSource,
    *,
    crawl_frequency: str,
    custom_interval_hours: int | None = None,
    priority: int | None = None,
    next_run_at: datetime | None = None,
    actor_user_id: int | None = None,
) -> DataSource:
    if crawl_frequency not in {"daily", "weekly", "monthly", "custom"}:
        raise ValueError("crawl_frequency must be daily, weekly, monthly, or custom")
    before = {
        "crawl_frequency": source.crawl_frequency,
        "custom_interval_hours": source.custom_interval_hours,
        "priority": source.priority,
    }
    source.crawl_frequency = crawl_frequency
    source.custom_interval_hours = custom_interval_hours
    if priority is not None:
        source.priority = max(1, min(10, int(priority)))
    source.next_scheduled_crawl = next_run_at or compute_next_schedule(
        crawl_frequency, custom_interval_hours=custom_interval_hours
    )
    write_change_history(
        db,
        source_id=source.id,
        entity_table="data_sources",
        entity_id=str(source.id),
        change_type="SCHEDULE_UPDATED",
        actor_user_id=actor_user_id,
        before=before,
        after={
            "crawl_frequency": source.crawl_frequency,
            "custom_interval_hours": source.custom_interval_hours,
            "priority": source.priority,
            "next_scheduled_crawl": source.next_scheduled_crawl.isoformat()
            if source.next_scheduled_crawl
            else None,
        },
        reason="Updated automated crawl schedule",
    )
    db.commit()
    db.refresh(source)
    return source


def run_due_crawls(
    db: Session,
    *,
    limit: int = 10,
    now: datetime | None = None,
    fetcher: FetcherFn | None = None,
) -> list[CrawlJob]:
    """Execute scheduled crawls ordered by priority, strictly respecting permissions & frequency."""
    current = now or datetime.now(timezone.utc)
    due_sources = db.scalars(
        select(DataSource)
        .where(
            DataSource.is_active.is_(True),
            DataSource.status.in_(tuple(ALLOWED_CRAWL_STATUSES)),
            (
                DataSource.next_scheduled_crawl.is_(None)
                | (DataSource.next_scheduled_crawl <= current)
            ),
        )
        .order_by(DataSource.priority.asc(), DataSource.id.asc())
        .limit(max(1, limit))
    ).all()

    jobs: list[CrawlJob] = []
    for src in due_sources:
        apply_retention_policy(db, src)
        job = run_source_crawl(db, src, trigger_type="scheduled", fetcher=fetcher)
        src.next_scheduled_crawl = compute_next_schedule(
            src.crawl_frequency,
            custom_interval_hours=src.custom_interval_hours,
            from_dt=current,
        )
        db.commit()
        jobs.append(job)
    return jobs


def cancel_crawl_job(
    db: Session,
    job: CrawlJob,
    *,
    user_id: int | None = None,
) -> CrawlJob:
    if job.status in {"SUCCEEDED", "FAILED", "CANCELLED", "BLOCKED_BY_POLICY"}:
        return job
    job.status = "CANCELLED"
    job.cancelled_by_user_id = user_id
    job.finished_at = datetime.now(timezone.utc)
    job.error_summary = "Cancelled by operator."
    write_crawl_log(
        db,
        level="WARNING",
        category="JOB_CANCELLED",
        source_id=job.source_id,
        crawl_job_id=job.id,
        message=f"Crawl job {job.job_uid} cancelled by user {user_id}.",
    )
    db.commit()
    db.refresh(job)
    return job


def retry_failed_job(
    db: Session,
    job: CrawlJob,
    *,
    fetcher: FetcherFn | None = None,
) -> CrawlJob:
    source = db.get(DataSource, job.source_id)
    if source is None:
        raise ValueError("Associated DataSource no longer exists")

    eligible, ineligibility_reason = is_job_retry_eligible(job)
    if not eligible:
        write_crawl_log(
            db,
            level="WARNING",
            category="RETRY_INELIGIBLE",
            source_id=job.source_id,
            crawl_job_id=job.id,
            message=f"Retry refused for job {job.job_uid}: {ineligibility_reason}",
            suggested_action="Review and approve the source in Admin Sources before attempting a retry.",
        )
        db.commit()
        raise ValueError(f"Retry ineligible: {ineligibility_reason}")

    new_job = run_source_crawl(db, source, trigger_type="retry", fetcher=fetcher)
    new_job.retry_count = job.retry_count + 1
    new_job.max_retries = job.max_retries
    db.commit()
    db.refresh(new_job)
    return new_job


def get_collection_overview(db: Session) -> dict[str, Any]:
    total_sources = int(db.scalar(select(func.count(DataSource.id))) or 0)
    approved_sources = int(
        db.scalar(
            select(func.count(DataSource.id)).where(
                DataSource.status.in_(("APPROVED_PUBLIC", "APPROVED_WITH_RESTRICTIONS"))
            )
        )
        or 0
    )
    active_sources = int(
        db.scalar(select(func.count(DataSource.id)).where(DataSource.is_active.is_(True))) or 0
    )
    restricted_sources = int(
        db.scalar(
            select(func.count(DataSource.id)).where(
                DataSource.status.in_(("APPROVED_WITH_RESTRICTIONS", "AUTHORIZATION_REQUIRED", "BLOCKED"))
            )
        )
        or 0
    )
    failed_sources = int(
        db.scalar(
            select(func.count(SourceHealth.id)).where(SourceHealth.health_status.in_(("FAILED", "DEGRADED")))
        )
        or 0
    )
    review_required_sources = int(
        db.scalar(
            select(func.count(ReviewQueue.id)).where(ReviewQueue.status == "PENDING")
        )
        or 0
    )
    manual_review_sources = int(
        db.scalar(
            select(func.count(DataSource.id)).where(
                DataSource.status == "MANUAL_REVIEW"
            )
        )
        or 0
    )
    rejected_sources = int(
        db.scalar(
            select(func.count(DataSource.id)).where(
                DataSource.status == "REJECTED"
            )
        )
        or 0
    )
    disabled_sources = int(
        db.scalar(
            select(func.count(DataSource.id)).where(
                (DataSource.status == "DISABLED") | (DataSource.is_active.is_(False))
            )
        )
        or 0
    )

    total_pages_collected = int(db.scalar(select(func.count(CrawlPage.id))) or 0)
    total_records_extracted = int(db.scalar(select(func.count(ExtractedRecord.id))) or 0)
    duplicate_records = int(
        db.scalar(
            select(func.count(ExtractedRecord.id)).where(ExtractedRecord.is_duplicate.is_(True))
        )
        or 0
    )

    total_norm = int(db.scalar(select(func.count(NormalizedData.id))) or 0)
    valid_norm = int(
        db.scalar(
            select(func.count(NormalizedData.id)).where(
                NormalizedData.validation_status == "Validated"
            )
        )
        or 0
    )
    validation_rate = round((valid_norm / total_norm) * 100.0, 1) if total_norm else 0.0

    avg_comp = db.scalar(select(func.avg(DataQuality.completeness_score)))
    avg_conf = db.scalar(select(func.avg(DataQuality.confidence_score)))

    last_success = db.scalar(select(func.max(DataSource.last_successful_crawl)))
    next_sched = db.scalar(
        select(func.min(DataSource.next_scheduled_crawl)).where(DataSource.is_active.is_(True))
    )

    return {
        "total_registered_websites": total_sources,
        "approved_sources": approved_sources,
        "manual_review_sources": manual_review_sources,
        "rejected_sources": rejected_sources,
        "disabled_sources": disabled_sources,
        "active_sources": active_sources,
        "restricted_sources": restricted_sources,
        "failed_sources": failed_sources,
        "sources_requiring_review": review_required_sources,
        "total_pages_collected": total_pages_collected,
        "total_records_extracted": total_records_extracted,
        "duplicate_records": duplicate_records,
        "data_validation_rate": validation_rate,
        "extraction_completeness": round(float(avg_comp or 0.0), 1),
        "avg_evidence_confidence": round(float(avg_conf or 0.0), 1),
        "last_successful_crawl": last_success.isoformat() if last_success else None,
        "next_scheduled_crawl": next_sched.isoformat() if next_sched else None,
    }


def render_prometheus_metrics(db: Session) -> str:
    ov = get_collection_overview(db)
    error_logs = int(
        db.scalar(select(func.count(CrawlLog.id)).where(CrawlLog.level == "ERROR")) or 0
    )
    lines = [
        "# HELP rsf_collection_sources_total Total registered global data sources",
        "# TYPE rsf_collection_sources_total gauge",
        f"rsf_collection_sources_total {ov['total_registered_websites']}",
        "# HELP rsf_collection_sources_active Active permitted data sources",
        "# TYPE rsf_collection_sources_active gauge",
        f"rsf_collection_sources_active {ov['active_sources']}",
        "# HELP rsf_collection_pages_collected_total Total crawled pages stored",
        "# TYPE rsf_collection_pages_collected_total counter",
        f"rsf_collection_pages_collected_total {ov['total_pages_collected']}",
        "# HELP rsf_collection_records_extracted_total Total extracted records",
        "# TYPE rsf_collection_records_extracted_total counter",
        f"rsf_collection_records_extracted_total {ov['total_records_extracted']}",
        "# HELP rsf_collection_duplicates_total Total detected duplicate records",
        "# TYPE rsf_collection_duplicates_total counter",
        f"rsf_collection_duplicates_total {ov['duplicate_records']}",
        "# HELP rsf_collection_validation_rate Percentage of validated normalized records",
        "# TYPE rsf_collection_validation_rate gauge",
        f"rsf_collection_validation_rate {ov['data_validation_rate']}",
        "# HELP rsf_collection_completeness_avg Average extraction completeness score",
        "# TYPE rsf_collection_completeness_avg gauge",
        f"rsf_collection_completeness_avg {ov['extraction_completeness']}",
        "# HELP rsf_collection_error_logs_total Total error log entries",
        "# TYPE rsf_collection_error_logs_total counter",
        f"rsf_collection_error_logs_total {error_logs}",
    ]
    return "\n".join(lines) + "\n"

