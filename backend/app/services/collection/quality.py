from __future__ import annotations

import hashlib
from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    DataQuality,
    DataSource,
    ExtractedRecord,
    MarketJobPosting,
    MarketPostingSkill,
    MarketSource,
    NormalizedData,
    SourceHealth,
)


def _compute_completeness(norm: NormalizedData, extracted_missing: list[str]) -> float:
    present = 0
    total = 6
    if norm.normalized_title:
        present += 1
    if norm.normalized_company:
        present += 1
    if norm.normalized_country:
        present += 1
    if norm.posted_date is not None:
        present += 1
    if norm.normalized_skills_json:
        present += 1
    if "description" not in extracted_missing:
        present += 1
    return round((present / total) * 100.0, 1)


def _compute_validity(norm: NormalizedData, source_url: str) -> float:
    checks = [
        bool(source_url.startswith(("http://", "https://"))),
        bool(norm.normalized_title),
        bool(norm.normalized_skills_json),
        bool(norm.date_is_valid or norm.posted_date is None),
        norm.validation_status == "Validated",
    ]
    return round((sum(1 for c in checks if c) / len(checks)) * 100.0, 1)


def _compute_reliability(source: DataSource) -> float:
    perm_status = source.permission.permission_status if source.permission else source.status
    base_map = {
        "APPROVED_PUBLIC": 88.0,
        "APPROVED_WITH_RESTRICTIONS": 82.0,
        "MANUAL_REVIEW": 58.0,
        "AUTHORIZATION_REQUIRED": 48.0,
        "BLOCKED": 15.0,
    }
    score = base_map.get(perm_status, 55.0)
    tier_bonus = {"official": 8.0, "standard": 0.0, "community": -4.0}.get(
        source.reliability_tier, 0.0
    )
    failures = source.health.consecutive_failures if source.health else 0
    penalty = min(25.0, failures * 7.0)
    return round(max(10.0, min(98.0, score + tier_bonus - penalty)), 1)


def _compute_freshness(posted_date: date | None, collected_at: datetime) -> float:
    ref_date = posted_date or collected_at.date()
    age_days = max(0, (date.today() - ref_date).days)
    if age_days <= 14:
        return 98.0
    if age_days <= 30:
        return 90.0
    if age_days <= 90:
        return 78.0
    if age_days <= 180:
        return 62.0
    if age_days <= 365:
        return 42.0
    return 24.0


def _compute_independent_verification(
    db: Session,
    *,
    source_id: int,
    canonical_role: str | None,
    skills: list[str],
) -> tuple[float, int]:
    """Measure cross-source corroboration across independent registered DataSources."""
    if not canonical_role or not skills:
        return 30.0, 1
    rows = db.execute(
        select(NormalizedData.source_id, NormalizedData.normalized_skills_json)
        .where(
            func.lower(NormalizedData.canonical_role) == canonical_role.lower(),
            NormalizedData.validation_status == "Validated",
        )
        .limit(300)
    ).all()
    target_skills = {s.lower() for s in skills}
    corroborating_sources: set[int] = {source_id}
    for sid, sk_list in rows:
        if any(str(sk).lower() in target_skills for sk in (sk_list or [])):
            corroborating_sources.add(int(sid))
    n = len(corroborating_sources)
    score = min(98.0, 35.0 + (n - 1) * 21.0)
    return round(score, 1), n


def score_and_promote_record(
    db: Session,
    *,
    source: DataSource,
    record: ExtractedRecord,
    norm: NormalizedData,
    promote_to_market: bool = True,
) -> DataQuality:
    """Calculate A-E quality scores, evidence confidence, provenance, and promote valid job records."""
    completeness = _compute_completeness(norm, list(record.missing_fields_json or []))
    validity = _compute_validity(norm, record.source_url)
    reliability = _compute_reliability(source)
    freshness = _compute_freshness(norm.posted_date, record.collected_at)
    verification, source_count = _compute_independent_verification(
        db,
        source_id=source.id,
        canonical_role=norm.canonical_role,
        skills=list(norm.normalized_skills_json or []),
    )

    confidence = round(
        0.25 * completeness
        + 0.25 * validity
        + 0.20 * reliability
        + 0.15 * freshness
        + 0.15 * verification,
        1,
    )
    explanation = (
        f"Extraction confidence {confidence}% reflects evidence quality "
        f"(Completeness {completeness}%, Validity {validity}%, Source Reliability {reliability}%, "
        f"Freshness {freshness}%, Independent Verification {verification}% across {source_count} source(s)); "
        f"not a guarantee of factual accuracy."
    )
    provenance = {
        "source_url": record.source_url,
        "canonical_url": record.canonical_url,
        "source_identifier": source.source_uid,
        "source_domain": source.domain,
        "collection_timestamp": record.collected_at.isoformat(),
        "last_verified_timestamp": record.last_verified_at.isoformat(),
        "extraction_method": record.extraction_method,
        "validation_status": norm.validation_status,
        "corroborating_sources": source_count,
    }

    dq = DataQuality(
        record_id=record.id,
        source_id=source.id,
        completeness_score=completeness,
        validity_score=validity,
        reliability_score=reliability,
        freshness_score=freshness,
        verification_score=verification,
        confidence_score=confidence,
        is_factual_accuracy_claim=False,
        confidence_explanation=explanation,
        provenance_json=provenance,
    )
    db.add(dq)
    db.flush()

    if (
        promote_to_market
        and not record.is_duplicate
        and norm.validation_status == "Validated"
        and norm.canonical_role
        and norm.normalized_skills_json
    ):
        mkt_source = db.execute(
            select(MarketSource).where(MarketSource.name == source.name)
        ).scalar_one_or_none()
        if mkt_source is None:
            mkt_source = MarketSource(
                name=source.name,
                source_type="global_crawler",
                license_note=(
                    source.permission.data_licensing
                    if source.permission and source.permission.data_licensing
                    else f"Permitted public crawl ({source.status})"
                ),
            )
            db.add(mkt_source)
            db.flush()

        posted_dt = norm.posted_date or record.collected_at.date()
        dedup_hash = hashlib.sha256(
            f"{source.domain}|{record.canonical_url}|{norm.canonical_role.lower()}|{posted_dt.isoformat()}".encode(
                "utf-8"
            )
        ).hexdigest()
        existing_post = db.execute(
            select(MarketJobPosting).where(MarketJobPosting.dedup_hash == dedup_hash)
        ).scalar_one_or_none()

        breakdown = {
            "completeness": completeness,
            "validity": validity,
            "reliability": reliability,
            "freshness": freshness,
            "verification": verification,
            "evidence_confidence": confidence,
            "is_factual_accuracy_claim": False,
        }

        if existing_post is None:
            post = MarketJobPosting(
                source_id=mkt_source.id,
                external_posting_id=record.record_uid,
                dedup_hash=dedup_hash,
                canonical_role=norm.canonical_role,
                domain=source.category_slug,
                industry="Global Web Intelligence",
                geography=norm.normalized_country or "Global",
                posted_date=posted_dt,
                raw_title=norm.raw_title or norm.canonical_role,
                source_url=record.source_url,
                jd_text=record.raw_text_excerpt,
                quality_confidence_avg=confidence,
                quality_breakdown_json=breakdown,
            )
            db.add(post)
            db.flush()
            for sk in norm.normalized_skills_json:
                db.add(MarketPostingSkill(posting_id=post.id, skill_name_normalized=sk))
            norm.promoted_posting_id = post.id
        else:
            existing_post.quality_confidence_avg = confidence
            existing_post.quality_breakdown_json = breakdown
            norm.promoted_posting_id = existing_post.id

    return dq


def refresh_source_health_metrics(
    db: Session,
    *,
    source: DataSource,
    http_status: int | None = None,
    dom_hash: str | None = None,
    dom_signature: dict[str, Any] | None = None,
    succeeded: bool = True,
    failure_reason: str | None = None,
    failure_stage: str | None = None,
    corrective_action: str | None = None,
    items_extracted: int = 0,
    items_validated: int = 0,
    is_connectivity_error: bool = False,
    is_skeleton_only: bool = False,
) -> SourceHealth:
    health = source.health
    if health is None:
        health = SourceHealth(source_id=source.id)
        db.add(health)
        db.flush()

    now = datetime.now(timezone.utc)
    health.last_checked_at = now
    if http_status is not None:
        health.last_http_status = http_status
    if dom_hash is not None:
        health.last_dom_hash = dom_hash
    if dom_signature is not None:
        health.last_dom_signature_json = dom_signature

    avg_comp = db.scalar(
        select(func.avg(DataQuality.completeness_score)).where(DataQuality.source_id == source.id)
    )
    total_norm = db.scalar(
        select(func.count(NormalizedData.id)).where(NormalizedData.source_id == source.id)
    ) or 0
    valid_norm = db.scalar(
        select(func.count(NormalizedData.id)).where(
            NormalizedData.source_id == source.id,
            NormalizedData.validation_status == "Validated",
        )
    ) or 0

    health.avg_completeness = round(float(avg_comp or 0.0), 1)
    health.validation_rate = round((valid_norm / total_norm) * 100.0, 1) if total_norm else 0.0

    # Categorize independent health dimensions
    conn_health = "CONNECTIVITY_ERROR" if is_connectivity_error else "CONNECTED"
    if http_status is None:
        http_h = "UNKNOWN"
    elif 200 <= http_status < 300:
        http_h = "HTTP_OK"
    elif http_status == 429:
        http_h = "RATE_LIMITED"
    elif http_status in (401, 403):
        http_h = "UNAUTHORIZED"
    elif 400 <= http_status < 500:
        http_h = "CLIENT_ERROR"
    else:
        http_h = "SERVER_ERROR"

    if is_skeleton_only:
        content_h = "SKELETON_ONLY"
    elif not succeeded and failure_stage == "CONTENT":
        content_h = "EMPTY_CONTENT"
    elif http_status and 200 <= http_status < 300:
        content_h = "CONTENT_AVAILABLE"
    else:
        content_h = "UNKNOWN"

    if items_extracted > 0:
        extract_h = "EXTRACTION_OK"
    elif not succeeded and (failure_stage in ("EXTRACTION", "STRUCTURE_CHANGE") or is_skeleton_only):
        extract_h = "ZERO_RECORDS_EXTRACTED"
    elif not succeeded and failure_stage == "COOLDOWN_PROTECTION":
        extract_h = "COOLDOWN_BLOCKED"
    else:
        extract_h = "EXTRACTION_OK" if succeeded else "ZERO_RECORDS_EXTRACTED"

    if items_extracted > 0 and items_validated == items_extracted:
        valid_h = "VALIDATION_OK"
    elif items_validated > 0:
        valid_h = "VALIDATION_DEGRADED"
    elif items_extracted > 0 and items_validated == 0:
        valid_h = "ZERO_VALIDATED"
    else:
        valid_h = "VALIDATION_OK" if succeeded else "UNKNOWN"

    pers_h = "PERSISTENCE_ERROR" if failure_stage == "DATABASE" else "PERSISTENCE_OK"

    resolved_failure_stage = None
    if not succeeded:
        resolved_failure_stage = failure_stage or (
            "EXTRACTION" if (http_status == 200 and items_extracted == 0) else (
                "CONNECTIVITY" if is_connectivity_error else (
                    "HTTP" if (http_status and http_status >= 400) else "UNKNOWN"
                )
            )
        )

    health.connectivity_health = conn_health
    health.http_health = http_h
    health.content_health = content_h
    health.extraction_health = extract_h
    health.validation_health = valid_h
    health.persistence_health = pers_h
    health.failure_stage = resolved_failure_stage

    breakdown = {
        "connectivity": conn_health,
        "http": http_h,
        "content": content_h,
        "extraction": extract_h,
        "validation": valid_h,
        "persistence": pers_h,
        "failure_stage": resolved_failure_stage,
        "items_extracted": items_extracted,
        "items_validated": items_validated,
        "is_skeleton_only": is_skeleton_only,
    }
    health.health_breakdown_json = breakdown

    if succeeded:
        health.health_status = "HEALTHY"
        health.consecutive_failures = 0
        health.last_success_at = now
        health.last_failure_reason = None
        health.corrective_action = None
        health.error_rate = round(max(0.0, health.error_rate * 0.5), 1)
        source.last_successful_crawl = now
    else:
        health.consecutive_failures = int(health.consecutive_failures or 0) + 1
        health.health_status = "DEGRADED" if health.consecutive_failures < 3 else "FAILED"
        health.last_failure_reason = failure_reason
        health.corrective_action = corrective_action
        health.error_rate = round(min(100.0, max(10.0, health.error_rate + 25.0)), 1)

    db.flush()
    return health

