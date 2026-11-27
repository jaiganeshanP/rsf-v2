from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.auth import require_permission
from app.database import get_db
from app.models import (
    Category,
    Country,
    CrawlJob,
    CrawlLog,
    CrawlPage,
    DataChangeHistory,
    DataQuality,
    DataSource,
    ExtractedEntity,
    ExtractedRecord,
    ExtractionRule,
    Language,
    NormalizedData,
    ReviewQueue,
    User,
)
from app.services.collection.connectors import list_supported_connectors, UploadConnector
from app.services.collection.crawler import (
    run_source_crawl,
    test_extract_and_activate_source,
    diagnose_source,
)
from app.services.collection.permissions import (
    PERMISSION_STATUSES,
    classify_source_permissions,
    is_job_retry_eligible,
    review_source_permission,
)
from app.services.collection.registry import (
    register_manual_source,
    seed_global_sources_registry,
)
from app.services.collection.scheduler import (
    cancel_crawl_job,
    get_collection_overview,
    render_prometheus_metrics,
    retry_failed_job,
    run_due_crawls,
    update_source_schedule,
)
from app.services.collection.security import (
    encrypt_secret,
    mask_secret_hint,
    write_change_history,
)
from app.services.collection.self_healing import decide_review_queue_item

router = APIRouter(prefix="/collection", tags=["global-collection"])


# ---------------------------------------------------------------------------
# Request / Response Models
# ---------------------------------------------------------------------------


class RegisterSourceRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    base_url: str = Field(..., min_length=4, max_length=512)
    country_code: str = Field(default="GLB", max_length=8)
    language_code: str = Field(default="en", max_length=16)
    category_slug: str = Field(default="job_portals", max_length=64)
    website_type: str = Field(default="public_web", max_length=64)
    collection_method: str = Field(default="html_parser", max_length=32)
    data_type: str = Field(default="job_postings", max_length=64)
    crawl_frequency: str = Field(default="weekly", max_length=32)
    custom_interval_hours: int | None = Field(default=None, ge=1, le=24 * 365)
    priority: int = Field(default=5, ge=1, le=10)
    notes: str | None = None
    raw_credential: str | None = None


class ClassifySourceRequest(BaseModel):
    fetch_live_robots: bool = False
    robots_txt_status: str | None = None
    robots_allowed: bool | None = None
    crawl_delay_seconds: float | None = Field(default=None, ge=0.5, le=120.0)
    requires_login: bool | None = None
    has_paywall: bool | None = None
    has_captcha: bool | None = None
    has_anti_bot: bool | None = None
    public_access_available: bool | None = None
    tos_prohibits_scraping: bool = False
    has_rate_or_usage_restrictions: bool = False
    tos_summary: str | None = None
    privacy_requirements: str | None = None
    data_licensing: str | None = None
    domain_allowlist: list[str] | None = None
    permission_status: str | None = None
    notes: str | None = None


class UpdateSourceConfigRequest(BaseModel):
    crawler_engine: str | None = None
    max_pages_per_run: int | None = Field(default=None, ge=1, le=100)
    max_depth: int | None = Field(default=None, ge=1, le=10)
    request_delay_seconds: float | None = Field(default=None, ge=0.5, le=120.0)
    pagination_selector: str | None = None
    sitemap_url: str | None = None
    use_sitemap: bool | None = None
    stay_within_domain: bool | None = None
    is_enabled: bool | None = None
    raw_credential: str | None = None
    item_selector: str | None = None
    field_selectors_json: dict[str, str] | None = None


class ScheduleUpdateRequest(BaseModel):
    crawl_frequency: str = Field(..., pattern="^(daily|weekly|monthly|custom)$")
    custom_interval_hours: int | None = Field(default=None, ge=1, le=24 * 365)
    priority: int | None = Field(default=None, ge=1, le=10)


class ReviewDecisionRequest(BaseModel):
    approve: bool
    resolution_note: str | None = None


class ReviewSourceRequest(BaseModel):
    decision: str = Field(..., description="APPROVED_PUBLIC, APPROVED_WITH_RESTRICTIONS, REJECTED, DISABLED, MANUAL_REVIEW")
    notes: str | None = None
    crawl_delay_seconds: float | None = Field(default=None, ge=1.0, le=120.0)
    domain_allowlist: list[str] | None = None


class TestRuleRequest(BaseModel):
    item_selector: str
    field_selectors_json: dict[str, str] = Field(default_factory=dict)
    sample_html: str | None = None


class UploadSourceDataRequest(BaseModel):
    csv_content: str
    filename: str | None = None


def _serialize_source_summary(src: DataSource) -> dict[str, Any]:
    perm = src.permission
    health = src.health
    return {
        "id": src.id,
        "source_uid": src.source_uid,
        "name": src.name,
        "domain": src.domain,
        "base_url": src.base_url,
        "country_code": src.country_code,
        "language_code": src.language_code,
        "category_slug": src.category_slug,
        "website_type": src.website_type,
        "status": src.status,
        "permission_status": perm.permission_status if perm else src.status,
        "is_active": src.is_active,
        "collection_method": src.collection_method,
        "data_type": src.data_type,
        "priority": src.priority,
        "crawl_frequency": src.crawl_frequency,
        "custom_interval_hours": src.custom_interval_hours,
        "next_scheduled_crawl": src.next_scheduled_crawl.isoformat() if src.next_scheduled_crawl else None,
        "last_successful_crawl": src.last_successful_crawl.isoformat() if src.last_successful_crawl else None,
        "health_status": health.health_status if health else "UNKNOWN",
        "consecutive_failures": health.consecutive_failures if health else 0,
        "failure_stage": health.failure_stage if health else None,
        "connectivity_health": health.connectivity_health if health else "UNKNOWN",
        "http_health": health.http_health if health else "UNKNOWN",
        "content_health": health.content_health if health else "UNKNOWN",
        "extraction_health": health.extraction_health if health else "UNKNOWN",
        "validation_health": health.validation_health if health else "UNKNOWN",
        "persistence_health": health.persistence_health if health else "UNKNOWN",
        "health_breakdown": health.health_breakdown_json if health else {},
        "avg_completeness": health.avg_completeness if health else 0.0,
        "validation_rate": health.validation_rate if health else 0.0,
        "reviewed_by": perm.reviewed_by if perm else None,
        "reviewed_at": perm.reviewed_at.isoformat() if perm and perm.reviewed_at else None,
        "review_decision": perm.review_decision if perm else None,
        "updated_at": src.updated_at.isoformat(),
    }


def _serialize_job(job: CrawlJob) -> dict[str, Any]:
    src = job.source
    perm = src.permission if src else None
    source_status = (perm.permission_status if perm else src.status) if src else "UNKNOWN"
    eligible, ineligibility_reason = is_job_retry_eligible(job)

    effective_retry_eligible = eligible
    effective_retry_reason = ineligibility_reason if not eligible else None

    policy_checks = {
        "robots_txt_status": perm.robots_txt_status if perm else "not_checked",
        "robots_allowed": perm.robots_allowed if perm else False,
        "crawl_delay_seconds": perm.crawl_delay_seconds if perm else 5.0,
        "requires_login": perm.requires_login if perm else False,
        "has_paywall": perm.has_paywall if perm else False,
        "has_captcha": perm.has_captcha if perm else False,
        "has_anti_bot": perm.has_anti_bot if perm else False,
        "public_access_available": perm.public_access_available if perm else True,
    } if perm else None

    last_review = {
        "reviewer": perm.reviewed_by if perm else None,
        "reviewed_at": perm.reviewed_at.isoformat() if perm and perm.reviewed_at else None,
        "decision": perm.review_decision if perm else None,
    } if perm and perm.reviewed_by else None

    return {
        "id": job.id,
        "job_uid": job.job_uid,
        "source_id": job.source_id,
        "source_name": src.name if src else None,
        "source_url": src.base_url if src else None,
        "source_status": source_status,
        "source_is_active": src.is_active if src else False,
        "source_status_at_start": job.source_status_at_start or source_status,
        "source_active_at_start": job.source_active_at_start if job.source_active_at_start is not None else (src.is_active if src else False),
        "domain": src.domain if src else "",
        "trigger_type": job.trigger_type,
        "crawler_used": job.crawler_used,
        "status": job.status,
        "http_status": job.http_status,
        "policy_decision": job.policy_decision or ("PROHIBITED_BY_POLICY" if job.status == "BLOCKED_BY_POLICY" else ("ACCESS_DENIED_TECHNICAL" if job.status == "HTTP_403_ACCESS_DENIED" else None)),
        "policy_evidence": job.policy_evidence,
        "priority": job.priority,
        "scheduled_for": job.scheduled_for.isoformat(),
        "started_at": job.started_at.isoformat() if job.started_at else None,
        "finished_at": job.finished_at.isoformat() if job.finished_at else None,
        "pages_discovered": job.pages_discovered,
        "pages_fetched": job.pages_fetched,
        "records_extracted": job.records_extracted,
        "records_validated": job.records_validated,
        "duplicates_found": job.duplicates_found,
        "retry_count": job.retry_count,
        "max_retries": job.max_retries,
        "error_summary": job.error_summary,
        "failure_stage": job.failure_stage,
        "extraction_strategy_used": job.extraction_strategy_used,
        "is_retry_eligible": effective_retry_eligible,
        "retry_ineligible_reason": effective_retry_reason,
        "policy_checks": policy_checks,
        "approval_notes": perm.notes if perm else None,
        "last_admin_review": last_review,
        "evaluated_at": perm.evaluated_at.isoformat() if perm and perm.evaluated_at else None,
    }


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get("/overview")
def api_collection_overview(
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    return get_collection_overview(db)


@router.get("/metrics", response_class=PlainTextResponse)
def api_collection_metrics(
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    return PlainTextResponse(content=render_prometheus_metrics(db), media_type="text/plain; version=0.0.4")


@router.get("/lookups")
def api_collection_lookups(
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    countries = db.scalars(select(Country).order_by(Country.name.asc())).all()
    languages = db.scalars(select(Language).order_by(Language.name.asc())).all()
    categories = db.scalars(select(Category).order_by(Category.name.asc())).all()
    return {
        "countries": [{"code": c.code, "name": c.name, "region": c.region} for c in countries],
        "languages": [{"code": l.code, "name": l.name} for l in languages],
        "categories": [{"slug": c.slug, "name": c.name, "description": c.description} for c in categories],
        "permission_statuses": list(PERMISSION_STATUSES),
        "collection_methods": [
            "html_parser",
            "api",
            "feed",
            "structured_data",
            "company_careers",
            "upload",
            "playwright",
            "scrapy",
            "sitemap",
            "manual_review",
        ],
        "connectors": list_supported_connectors(),
        "data_types": [
            "job_postings",
            "skill_trends",
            "learning_curricula",
            "certifications",
            "seo_standards",
            "company_profiles",
            "labor_statistics",
            "skill_taxonomy",
        ],
    }


@router.post("/registry/seed")
def api_seed_registry(
    target_min_sources: int = Query(default=520, ge=50, le=1000),
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    return seed_global_sources_registry(db, target_min_sources=target_min_sources)


@router.get("/sources")
def api_list_sources(
    country: str | None = None,
    category: str | None = None,
    status_filter: str | None = Query(default=None, alias="status"),
    collection_method: str | None = None,
    data_type: str | None = None,
    updated_after: str | None = None,
    active_only: bool | None = None,
    q: str | None = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    stmt = (
        select(DataSource)
        .options(joinedload(DataSource.permission), joinedload(DataSource.health))
        .order_by(DataSource.is_active.desc(), DataSource.priority.asc(), DataSource.id.asc())
    )
    if country:
        stmt = stmt.where(DataSource.country_code == country.upper())
    if category:
        stmt = stmt.where(DataSource.category_slug == category)
    if status_filter:
        stmt = stmt.where(DataSource.status == status_filter.upper())
    if collection_method:
        stmt = stmt.where(DataSource.collection_method == collection_method)
    if data_type:
        stmt = stmt.where(DataSource.data_type == data_type)
    if active_only is not None:
        stmt = stmt.where(DataSource.is_active.is_(active_only))
    if updated_after:
        try:
            dt = datetime.fromisoformat(updated_after)
            stmt = stmt.where(DataSource.updated_at >= dt)
        except ValueError:
            pass
    if q:
        like = f"%{q.strip()}%"
        stmt = stmt.where((DataSource.name.ilike(like)) | (DataSource.domain.ilike(like)))

    total_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
    total = int(db.scalar(total_stmt) or 0)
    rows = db.scalars(stmt.offset(offset).limit(limit)).all()

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [_serialize_source_summary(r) for r in rows],
    }


@router.post("/sources", status_code=status.HTTP_201_CREATED)
def api_register_source(
    payload: RegisterSourceRequest,
    response: Response,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    try:
        src, is_dup = register_manual_source(
            db,
            name=payload.name,
            base_url=payload.base_url,
            country_code=payload.country_code,
            language_code=payload.language_code,
            category_slug=payload.category_slug,
            website_type=payload.website_type,
            collection_method=payload.collection_method,
            data_type=payload.data_type,
            crawl_frequency=payload.crawl_frequency,
            custom_interval_hours=payload.custom_interval_hours,
            priority=payload.priority,
            notes=payload.notes,
            raw_credential=payload.raw_credential,
            actor_user_id=current_user.id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    if is_dup:
        response.status_code = status.HTTP_409_CONFLICT
    return {
        "duplicate_domain_detected": is_dup,
        "source": _serialize_source_summary(src),
    }


@router.get("/sources/{source_id}")
def api_get_source_detail(
    source_id: int,
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    src = db.execute(
        select(DataSource)
        .options(
            joinedload(DataSource.permission),
            joinedload(DataSource.crawler_config),
            joinedload(DataSource.health),
            joinedload(DataSource.extraction_rules),
        )
        .where(DataSource.id == source_id)
    ).unique().scalar_one_or_none()
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")

    jobs = db.scalars(
        select(CrawlJob).where(CrawlJob.source_id == src.id).order_by(CrawlJob.id.desc()).limit(15)
    ).all()
    pages = db.scalars(
        select(CrawlPage).where(CrawlPage.source_id == src.id).order_by(CrawlPage.id.desc()).limit(15)
    ).all()
    logs = db.scalars(
        select(CrawlLog).where(CrawlLog.source_id == src.id).order_by(CrawlLog.id.desc()).limit(25)
    ).all()
    history = db.scalars(
        select(DataChangeHistory)
        .where(DataChangeHistory.source_id == src.id)
        .order_by(DataChangeHistory.id.desc())
        .limit(20)
    ).all()

    perm = src.permission
    cfg = src.crawler_config
    health = src.health
    return {
        "source": _serialize_source_summary(src),
        "notes": src.notes,
        "retention_days": src.retention_days,
        "pii_minimization_enabled": src.pii_minimization_enabled,
        "permission": {
            "permission_status": perm.permission_status,
            "robots_txt_url": perm.robots_txt_url,
            "robots_txt_status": perm.robots_txt_status,
            "robots_allowed": perm.robots_allowed,
            "crawl_delay_seconds": perm.crawl_delay_seconds,
            "requests_per_minute": perm.requests_per_minute,
            "tos_summary": perm.tos_summary,
            "privacy_requirements": perm.privacy_requirements,
            "data_licensing": perm.data_licensing,
            "requires_login": perm.requires_login,
            "has_paywall": perm.has_paywall,
            "has_captcha": perm.has_captcha,
            "has_anti_bot": perm.has_anti_bot,
            "public_access_available": perm.public_access_available,
            "domain_allowlist": perm.domain_allowlist_json,
            "notes": perm.notes,
            "reviewed_by": perm.reviewed_by,
            "reviewed_at": perm.reviewed_at.isoformat() if perm.reviewed_at else None,
            "review_decision": perm.review_decision,
            "evaluated_at": perm.evaluated_at.isoformat(),
        }
        if perm
        else None,
        "crawler_config": {
            "crawler_engine": cfg.crawler_engine,
            "user_agent": cfg.user_agent,
            "respect_robots_txt": cfg.respect_robots_txt,
            "max_pages_per_run": cfg.max_pages_per_run,
            "max_depth": cfg.max_depth,
            "timeout_seconds": cfg.timeout_seconds,
            "request_delay_seconds": cfg.request_delay_seconds,
            "pagination_selector": cfg.pagination_selector,
            "sitemap_url": cfg.sitemap_url,
            "use_sitemap": cfg.use_sitemap,
            "stay_within_domain": cfg.stay_within_domain,
            "has_encrypted_credentials": bool(cfg.encrypted_credentials),
            "credential_hint": cfg.credential_hint,
            "custom_headers_masked": cfg.custom_headers_masked,
            "is_enabled": cfg.is_enabled,
        }
        if cfg
        else None,
        "health": {
            "health_status": health.health_status,
            "consecutive_failures": health.consecutive_failures,
            "failure_stage": health.failure_stage,
            "connectivity_health": health.connectivity_health,
            "http_health": health.http_health,
            "content_health": health.content_health,
            "extraction_health": health.extraction_health,
            "validation_health": health.validation_health,
            "persistence_health": health.persistence_health,
            "health_breakdown": health.health_breakdown_json,
            "last_http_status": health.last_http_status,
            "last_dom_hash": health.last_dom_hash,
            "avg_completeness": health.avg_completeness,
            "validation_rate": health.validation_rate,
            "error_rate": health.error_rate,
            "last_checked_at": health.last_checked_at.isoformat() if health.last_checked_at else None,
            "last_success_at": health.last_success_at.isoformat() if health.last_success_at else None,
            "last_failure_reason": health.last_failure_reason,
            "corrective_action": health.corrective_action,
        }
        if health
        else None,
        "extraction_rules": [
            {
                "id": r.id,
                "version": r.version,
                "rule_name": r.rule_name,
                "target_type": r.target_type,
                "item_selector": r.item_selector,
                "field_selectors_json": r.field_selectors_json,
                "is_active": r.is_active,
                "success_count": r.success_count,
                "failure_count": r.failure_count,
                "created_by_system": r.created_by_system,
            }
            for r in sorted(src.extraction_rules, key=lambda x: -x.version)
        ],
        "recent_jobs": [_serialize_job(j) for j in jobs],
        "recent_pages": [
            {
                "id": p.id,
                "url": p.url,
                "canonical_url": p.canonical_url,
                "http_status": p.http_status,
                "language_detected": p.language_detected,
                "title": p.title,
                "dom_hash": p.dom_hash,
                "fetched_at": p.fetched_at.isoformat(),
            }
            for p in pages
        ],
        "recent_logs": [
            {
                "id": lg.id,
                "level": lg.level,
                "category": lg.category,
                "message": lg.message,
                "suggested_action": lg.suggested_action,
                "created_at": lg.created_at.isoformat(),
            }
            for lg in logs
        ],
        "change_history": [
            {
                "id": h.id,
                "entity_table": h.entity_table,
                "change_type": h.change_type,
                "reason": h.reason,
                "after_json": h.after_json,
                "changed_at": h.changed_at.isoformat(),
            }
            for h in history
        ],
    }


@router.patch("/sources/{source_id}/config")
def api_update_source_config(
    source_id: int,
    payload: UpdateSourceConfigRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    src = db.get(DataSource, source_id)
    if src is None or src.crawler_config is None:
        raise HTTPException(status_code=404, detail="DataSource configuration not found")

    cfg = src.crawler_config
    for field in (
        "crawler_engine",
        "max_pages_per_run",
        "max_depth",
        "request_delay_seconds",
        "pagination_selector",
        "sitemap_url",
        "use_sitemap",
        "stay_within_domain",
        "is_enabled",
    ):
        val = getattr(payload, field)
        if val is not None:
            setattr(cfg, field, val)
    if payload.crawler_engine is not None:
        src.collection_method = payload.crawler_engine

    if payload.raw_credential:
        cfg.encrypted_credentials = encrypt_secret(payload.raw_credential)
        cfg.credential_hint = mask_secret_hint(payload.raw_credential)
        cfg.custom_headers_masked = {"Authorization": "[REDACTED_SECRET]"}

    if payload.item_selector is not None or payload.field_selectors_json is not None:
        old_rules = db.scalars(
            select(ExtractionRule).where(ExtractionRule.source_id == src.id)
        ).all()
        max_ver = max((r.version for r in old_rules), default=0)
        for r in old_rules:
            r.is_active = False
        latest_existing = old_rules[0] if old_rules else None
        new_rule = ExtractionRule(
            source_id=src.id,
            version=max_ver + 1,
            rule_name=f"Operator Rule v{max_ver + 1}",
            target_type=src.data_type,
            item_selector=payload.item_selector
            or (latest_existing.item_selector if latest_existing else ".job-listing, article"),
            field_selectors_json=payload.field_selectors_json
            or (latest_existing.field_selectors_json if latest_existing else {}),
            is_active=True,
            approved_by_user_id=current_user.id,
        )
        db.add(new_rule)

    write_change_history(
        db,
        source_id=src.id,
        entity_table="crawler_configurations",
        entity_id=str(cfg.id),
        change_type="CONFIG_UPDATED",
        actor_user_id=current_user.id,
        after={"crawler_engine": cfg.crawler_engine, "is_enabled": cfg.is_enabled},
        reason="Updated crawler/extraction configuration",
    )
    db.commit()
    return {"status": "updated", "source_id": src.id}


@router.post("/sources/{source_id}/classify")
def api_classify_source(
    source_id: int,
    payload: ClassifySourceRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    signals = payload.model_dump(exclude_none=True)
    perm = classify_source_permissions(
        db,
        src,
        signals=signals,
        actor_user_id=current_user.id,
    )
    db.commit()
    return {
        "source_id": src.id,
        "status": src.status,
        "permission_status": perm.permission_status,
        "robots_txt_status": perm.robots_txt_status,
        "robots_allowed": perm.robots_allowed,
        "crawl_delay_seconds": perm.crawl_delay_seconds,
        "requests_per_minute": perm.requests_per_minute,
    }


@router.post("/sources/{source_id}/test-extract")
def api_test_extract_source(
    source_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    result = test_extract_and_activate_source(db, src, actor_user_id=current_user.id)
    return {
        "activated": result["activated"],
        "reason": result["reason"],
        "source_status": src.status,
        "is_active": src.is_active,
        "job": _serialize_job(result["job"]) if result["job"] else None,
    }


@router.post("/sources/{source_id}/crawl")
def api_trigger_source_crawl(
    source_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    job = run_source_crawl(db, src, trigger_type="manual")
    return _serialize_job(job)


@router.post("/sources/{source_id}/diagnose")
def api_diagnose_source(
    source_id: int,
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    report = diagnose_source(db, src)
    return report


@router.post("/sources/{source_id}/rules/{rule_id}/activate")
def api_activate_extraction_rule(
    source_id: int,
    rule_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    rule = db.get(ExtractionRule, rule_id)
    if rule is None or rule.source_id != src.id:
        raise HTTPException(status_code=404, detail="ExtractionRule not found for this source")

    all_rules = db.scalars(select(ExtractionRule).where(ExtractionRule.source_id == src.id)).all()
    for r in all_rules:
        r.is_active = (r.id == rule.id)
    rule.approved_by_user_id = current_user.id

    write_change_history(
        db,
        source_id=src.id,
        entity_table="extraction_rules",
        entity_id=str(rule.id),
        change_type="RULE_ACTIVATED",
        actor_user_id=current_user.id,
        before={},
        after={"active_rule_id": rule.id, "version": rule.version, "item_selector": rule.item_selector},
        reason=f"Admin activated ExtractionRule v{rule.version}",
    )
    db.commit()
    db.refresh(rule)
    return {
        "status": "ok",
        "activated_rule_id": rule.id,
        "version": rule.version,
        "is_active": rule.is_active,
    }


@router.post("/sources/{source_id}/test-rules")
def api_test_extraction_rules(
    source_id: int,
    payload: TestRuleRequest,
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")

    html_to_test = payload.sample_html
    target_url = src.base_url
    if not html_to_test:
        from app.services.collection.crawler import _default_http_fetcher
        headers = {"User-Agent": src.crawler_config.user_agent if src.crawler_config else "RoleSkillFrameworkBot/1.0"}
        timeout = float(src.crawler_config.timeout_seconds if src.crawler_config else 15.0)
        try:
            _, html_to_test, _ = _default_http_fetcher(target_url, headers, timeout)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to fetch sample HTML: {exc}")

    from app.services.collection.crawler import _extract_items_from_html
    rule_candidate = {
        "item_selector": payload.item_selector,
        "field_selectors_json": payload.field_selectors_json,
    }
    items, parser, strat = _extract_items_from_html(html_to_test, target_url, rule_candidate)
    return {
        "items_extracted": len(items),
        "strategy_used": strat,
        "sample_items": items[:5],
    }


@router.post("/sources/{source_id}/schedule")
def api_update_source_schedule(
    source_id: int,
    payload: ScheduleUpdateRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    updated = update_source_schedule(
        db,
        src,
        crawl_frequency=payload.crawl_frequency,
        custom_interval_hours=payload.custom_interval_hours,
        priority=payload.priority,
        actor_user_id=current_user.id,
    )
    return _serialize_source_summary(updated)


@router.get("/jobs")
def api_list_jobs(
    status_filter: str | None = Query(default=None, alias="status"),
    limit: int = Query(default=40, ge=1, le=200),
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    stmt = (
        select(CrawlJob)
        .options(joinedload(CrawlJob.source).joinedload(DataSource.permission))
        .order_by(CrawlJob.id.desc())
        .limit(limit)
    )
    if status_filter:
        stmt = stmt.where(CrawlJob.status == status_filter.upper())
    jobs = db.scalars(stmt).all()
    return [_serialize_job(j) for j in jobs]


@router.post("/jobs/{job_id}/cancel")
def api_cancel_job(
    job_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    job = db.get(CrawlJob, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="CrawlJob not found")
    return _serialize_job(cancel_crawl_job(db, job, user_id=current_user.id))


@router.post("/jobs/{job_id}/retry")
def api_retry_job(
    job_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    job = (
        db.execute(
            select(CrawlJob)
            .options(joinedload(CrawlJob.source).joinedload(DataSource.permission))
            .where(CrawlJob.id == job_id)
        )
        .scalars()
        .first()
    )
    if job is None:
        raise HTTPException(status_code=404, detail="CrawlJob not found")
    try:
        retried = retry_failed_job(db, job)
        return _serialize_job(retried)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post("/sources/{source_id}/review")
def api_review_source(
    source_id: int,
    payload: ReviewSourceRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin / Super Admin explicit policy review action for a data source.
    Allows approving (public/restricted), rejecting, or disabling with complete audit history.
    """
    src = db.get(DataSource, source_id)
    if src is None:
        raise HTTPException(status_code=404, detail="DataSource not found")
    try:
        perm = review_source_permission(
            db,
            src,
            decision=payload.decision,
            actor_user_id=current_user.id,
            reviewer_name=current_user.full_name or current_user.email,
            notes=payload.notes,
            crawl_delay_seconds=payload.crawl_delay_seconds,
            domain_allowlist=payload.domain_allowlist,
        )
        return {
            "source_id": src.id,
            "source_name": src.name,
            "status": src.status,
            "permission_status": perm.permission_status,
            "is_active": src.is_active,
            "notes": perm.notes,
            "evaluated_at": perm.evaluated_at.isoformat(),
        }
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post("/scheduler/run-due")
def api_run_due_crawls(
    limit: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    _ = current_user
    jobs = run_due_crawls(db, limit=limit)
    return {"executed": len(jobs), "jobs": [_serialize_job(j) for j in jobs]}


@router.get("/review-queue")
def api_list_review_queue(
    status_filter: str = Query(default="PENDING", alias="status"),
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    stmt = select(ReviewQueue).order_by(ReviewQueue.id.desc())
    if status_filter != "ALL":
        stmt = stmt.where(ReviewQueue.status == status_filter.upper())
    items = db.scalars(stmt.limit(50)).all()
    src_map = {
        s.id: s.domain
        for s in db.scalars(select(DataSource).where(DataSource.id.in_([i.source_id for i in items]))).all()
    } if items else {}
    return [
        {
            "id": r.id,
            "review_uid": r.review_uid,
            "source_id": r.source_id,
            "domain": src_map.get(r.source_id, ""),
            "review_type": r.review_type,
            "status": r.status,
            "title": r.title,
            "reason": r.reason,
            "changed_elements": r.changed_elements_json,
            "suggested_rule": r.suggested_rule_json,
            "sample_test_result": r.sample_test_result_json,
            "created_at": r.created_at.isoformat(),
            "resolution_note": r.resolution_note,
        }
        for r in items
    ]


@router.post("/review-queue/{review_uid}/decision")
def api_decide_review_queue(
    review_uid: str,
    payload: ReviewDecisionRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    review = db.execute(
        select(ReviewQueue).where(ReviewQueue.review_uid == review_uid)
    ).scalar_one_or_none()
    if review is None:
        raise HTTPException(status_code=404, detail="ReviewQueue item not found")
    updated = decide_review_queue_item(
        db,
        review=review,
        approve=payload.approve,
        reviewer_user_id=current_user.id,
        resolution_note=payload.resolution_note,
    )
    return {
        "review_uid": updated.review_uid,
        "status": updated.status,
        "resolution_note": updated.resolution_note,
    }


@router.get("/records")
def api_list_records(
    source_id: int | None = None,
    limit: int = Query(default=40, ge=1, le=200),
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    stmt = select(ExtractedRecord).order_by(ExtractedRecord.id.desc()).limit(limit)
    if source_id is not None:
        stmt = stmt.where(ExtractedRecord.source_id == source_id)
    records = db.scalars(stmt).all()
    rec_ids = [r.id for r in records]
    norm_map = {
        n.record_id: n
        for n in db.scalars(select(NormalizedData).where(NormalizedData.record_id.in_(rec_ids))).all()
    } if rec_ids else {}
    dq_map = {
        q.record_id: q
        for q in db.scalars(select(DataQuality).where(DataQuality.record_id.in_(rec_ids))).all()
    } if rec_ids else {}
    ent_count_map = dict(
        db.execute(
            select(ExtractedEntity.record_id, func.count(ExtractedEntity.id))
            .where(ExtractedEntity.record_id.in_(rec_ids))
            .group_by(ExtractedEntity.record_id)
        ).all()
    ) if rec_ids else {}

    out: list[dict[str, Any]] = []
    for r in records:
        norm = norm_map.get(r.id)
        dq = dq_map.get(r.id)
        out.append(
            {
                "id": r.id,
                "record_uid": r.record_uid,
                "source_id": r.source_id,
                "source_url": r.source_url,
                "canonical_url": r.canonical_url,
                "extraction_method": r.extraction_method,
                "is_duplicate": r.is_duplicate,
                "is_potentially_outdated": r.is_potentially_outdated,
                "missing_fields": r.missing_fields_json,
                "entity_count": int(ent_count_map.get(r.id, 0)),
                "collected_at": r.collected_at.isoformat(),
                "normalized": {
                    "canonical_role": norm.canonical_role,
                    "raw_title": norm.raw_title,
                    "normalized_title": norm.normalized_title,
                    "raw_company": norm.raw_company,
                    "normalized_company": norm.normalized_company,
                    "normalized_country": norm.normalized_country,
                    "posted_date": norm.posted_date.isoformat() if norm.posted_date else None,
                    "normalized_skills": norm.normalized_skills_json,
                    "validation_status": norm.validation_status,
                }
                if norm
                else None,
                "quality": {
                    "completeness_score": dq.completeness_score,
                    "validity_score": dq.validity_score,
                    "reliability_score": dq.reliability_score,
                    "freshness_score": dq.freshness_score,
                    "verification_score": dq.verification_score,
                    "confidence_score": dq.confidence_score,
                    "is_factual_accuracy_claim": dq.is_factual_accuracy_claim,
                    "confidence_explanation": dq.confidence_explanation,
                    "provenance": dq.provenance_json,
                }
                if dq
                else None,
            }
        )
    return out


@router.get("/logs")
def api_list_logs(
    level: str | None = None,
    source_id: int | None = None,
    limit: int = Query(default=60, ge=1, le=200),
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    _ = current_user
    stmt = select(CrawlLog).order_by(CrawlLog.id.desc()).limit(limit)
    if level:
        stmt = stmt.where(CrawlLog.level == level.upper())
    if source_id is not None:
        stmt = stmt.where(CrawlLog.source_id == source_id)
    logs = db.scalars(stmt).all()
    src_ids = [lg.source_id for lg in logs if lg.source_id is not None]
    src_map = {
        s.id: s.domain
        for s in db.scalars(select(DataSource).where(DataSource.id.in_(src_ids))).all()
    } if src_ids else {}
    return [
        {
            "id": lg.id,
            "source_id": lg.source_id,
            "domain": src_map.get(lg.source_id) if lg.source_id else None,
            "crawl_job_id": lg.crawl_job_id,
            "level": lg.level,
            "category": lg.category,
            "message": lg.message,
            "suggested_action": lg.suggested_action,
            "context": lg.context_json,
            "created_at": lg.created_at.isoformat(),
        }
        for lg in logs
    ]

