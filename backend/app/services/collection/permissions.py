from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Callable
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import CrawlJob, DataSource, SourcePermission
from app.services.collection.security import is_domain_allowed, write_change_history, write_crawl_log

PERMISSION_STATUSES: tuple[str, ...] = (
    "APPROVED_PUBLIC",
    "APPROVED_WITH_RESTRICTIONS",
    "AUTHORIZATION_REQUIRED",
    "MANUAL_REVIEW",
    "BLOCKED",
    "REJECTED",
    "DISABLED",
)

ALLOWED_CRAWL_STATUSES: frozenset[str] = frozenset({"APPROVED_PUBLIC", "APPROVED_WITH_RESTRICTIONS"})


def parse_robots_txt(
    robots_body: str,
    *,
    user_agent: str,
    target_url: str,
) -> dict[str, Any]:
    """Evaluate robots.txt directives strictly without bypassing Disallow or Crawl-delay."""
    parser = RobotFileParser()
    parser.parse(robots_body.splitlines())
    allowed = parser.can_fetch(user_agent, target_url)
    delay = parser.crawl_delay(user_agent)
    if delay is None:
        delay = parser.crawl_delay("*")
    try:
        delay_seconds = float(delay) if delay is not None else None
    except (TypeError, ValueError):
        delay_seconds = None
    return {
        "allowed": bool(allowed),
        "crawl_delay": delay_seconds,
        "has_disallow_all": "disallow: /" in robots_body.lower() and not allowed,
    }


def classify_source_permissions(
    db: Session,
    source: DataSource,
    *,
    robots_fetcher: Callable[[str], tuple[int, str]] | None = None,
    signals: dict[str, Any] | None = None,
    actor_user_id: int | None = None,
) -> SourcePermission:
    """Inspect robots.txt, ToS, login/paywall/CAPTCHA/anti-bot signals & classify source access."""
    settings = get_settings()
    sig = signals or {}
    perm = source.permission
    if perm is None:
        perm = SourcePermission(
            source_id=source.id,
            domain_allowlist_json=[source.domain],
        )
        db.add(perm)
        db.flush()

    before = {"permission_status": perm.permission_status, "robots_allowed": perm.robots_allowed}
    robots_url = perm.robots_txt_url or urljoin(source.base_url.rstrip("/") + "/", "robots.txt")
    perm.robots_txt_url = robots_url

    user_agent = (
        source.crawler_config.user_agent
        if source.crawler_config
        else settings.collection_default_user_agent
    )

    robots_status = str(sig.get("robots_txt_status") or perm.robots_txt_status or "not_checked")
    robots_allowed = bool(sig.get("robots_allowed", perm.robots_allowed))
    robots_delay: float | None = None

    if robots_fetcher is not None:
        try:
            http_status, body = robots_fetcher(robots_url)
            if http_status == 200:
                parsed = parse_robots_txt(body, user_agent=user_agent, target_url=source.base_url)
                robots_status = "parsed"
                robots_allowed = parsed["allowed"]
                robots_delay = parsed["crawl_delay"]
            elif http_status in (401, 403):
                robots_status = f"http_{http_status}"
                robots_allowed = False
            elif http_status == 404:
                robots_status = "missing_404"
                robots_allowed = bool(sig.get("robots_allowed", True))
            else:
                robots_status = f"http_{http_status}"
                robots_allowed = False
        except Exception as exc:
            robots_status = "fetch_error"
            robots_allowed = False
            write_crawl_log(
                db,
                level="WARNING",
                category="PERMISSION_CHECK",
                source_id=source.id,
                message=f"Failed to fetch robots.txt for {source.domain}: {exc}",
                suggested_action="Inspect domain connectivity and keep source in MANUAL_REVIEW until robots.txt is reachable.",
            )
    elif sig.get("fetch_live_robots"):
        try:
            with httpx.Client(timeout=8.0, follow_redirects=True) as client:
                resp = client.get(robots_url, headers={"User-Agent": user_agent})
            if resp.status_code == 200:
                parsed = parse_robots_txt(resp.text, user_agent=user_agent, target_url=source.base_url)
                robots_status = "parsed"
                robots_allowed = parsed["allowed"]
                robots_delay = parsed["crawl_delay"]
            elif resp.status_code in (401, 403):
                robots_status = f"http_{resp.status_code}"
                robots_allowed = False
            elif resp.status_code == 404:
                robots_status = "missing_404"
                robots_allowed = True
            else:
                robots_status = f"http_{resp.status_code}"
                robots_allowed = False
        except Exception as exc:
            robots_status = "fetch_error"
            robots_allowed = False
            write_crawl_log(
                db,
                level="WARNING",
                category="PERMISSION_CHECK",
                source_id=source.id,
                message=f"Live robots.txt check failed for {source.domain}: {exc}",
                suggested_action="Verify DNS/TLS reachability or review site permissions manually.",
            )

    requires_login = bool(sig.get("requires_login", perm.requires_login))
    has_paywall = bool(sig.get("has_paywall", perm.has_paywall))
    has_captcha = bool(sig.get("has_captcha", perm.has_captcha))
    has_anti_bot = bool(sig.get("has_anti_bot", perm.has_anti_bot))
    public_access = bool(sig.get("public_access_available", perm.public_access_available))
    tos_prohibits = bool(sig.get("tos_prohibits_scraping", False))
    restricted_terms = bool(sig.get("has_rate_or_usage_restrictions", False))
    explicit_override = sig.get("permission_status")

    if robots_delay is not None:
        effective_delay = max(1.0, robots_delay)
    elif sig.get("crawl_delay_seconds") is not None:
        effective_delay = max(1.0, float(sig["crawl_delay_seconds"]))
    else:
        effective_delay = max(1.0, float(perm.crawl_delay_seconds or 5.0))

    # Strict compliance decision tree: NEVER bypass login, paywall, CAPTCHA, anti-bot, or robots.txt disallow.
    if explicit_override in PERMISSION_STATUSES and explicit_override in {"BLOCKED", "MANUAL_REVIEW"}:
        classified = str(explicit_override)
    elif tos_prohibits or has_captcha or has_anti_bot or (robots_status == "parsed" and not robots_allowed):
        classified = "BLOCKED"
    elif has_paywall or requires_login or not public_access:
        classified = "AUTHORIZATION_REQUIRED"
    elif explicit_override in ALLOWED_CRAWL_STATUSES:
        classified = str(explicit_override)
    elif restricted_terms or (robots_delay is not None and robots_delay >= 5.0) or sig.get("data_licensing"):
        classified = "APPROVED_WITH_RESTRICTIONS"
    elif robots_allowed and robots_status in {"parsed", "missing_404"}:
        classified = "APPROVED_PUBLIC"
    else:
        classified = "MANUAL_REVIEW"

    perm.permission_status = classified
    perm.robots_txt_status = robots_status
    perm.robots_allowed = robots_allowed
    perm.crawl_delay_seconds = effective_delay
    perm.requests_per_minute = max(1, min(60, int(60.0 / effective_delay)))
    perm.requires_login = requires_login
    perm.has_paywall = has_paywall
    perm.has_captcha = has_captcha
    perm.has_anti_bot = has_anti_bot
    perm.public_access_available = public_access
    if "tos_summary" in sig:
        perm.tos_summary = sig["tos_summary"]
    if "privacy_requirements" in sig:
        perm.privacy_requirements = sig["privacy_requirements"]
    if "data_licensing" in sig:
        perm.data_licensing = sig["data_licensing"]
    if "notes" in sig:
        perm.notes = sig["notes"]
    if sig.get("domain_allowlist"):
        perm.domain_allowlist_json = list(dict.fromkeys([source.domain, *sig["domain_allowlist"]]))
    elif not perm.domain_allowlist_json:
        perm.domain_allowlist_json = [source.domain]
    perm.evaluated_at = datetime.now(timezone.utc)

    source.status = classified
    if classified not in ALLOWED_CRAWL_STATUSES:
        source.is_active = False

    if source.crawler_config is not None:
        source.crawler_config.request_delay_seconds = max(
            float(source.crawler_config.request_delay_seconds or 1.0),
            effective_delay,
        )

    write_change_history(
        db,
        source_id=source.id,
        entity_table="source_permissions",
        entity_id=str(perm.id),
        change_type="PERMISSION_CLASSIFIED",
        actor_user_id=actor_user_id,
        before=before,
        after={
            "permission_status": classified,
            "robots_txt_status": robots_status,
            "robots_allowed": robots_allowed,
            "crawl_delay_seconds": effective_delay,
        },
        reason=sig.get("notes") or f"Permission classified as {classified}",
    )
    db.flush()
    return perm


def ensure_crawl_allowed(
    db: Session,
    source: DataSource,
    target_url: str,
    *,
    crawl_job: CrawlJob | None = None,
    allow_inactive: bool = False,
) -> tuple[bool, str | None]:
    """Pre-crawl compliance & allowlist gate. Never bypasses access restrictions."""
    perm = source.permission
    if perm is None:
        reason = (
            f"Crawl blocked: Source '{source.name}' ({source.base_url}) has no permission record. "
            "Permissions must be classified and reviewed by an Administrator before crawling."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="PERMISSION_CHECK",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Perform permission classification and admin review before attempting to crawl.",
        )
        return False, reason

    status = perm.permission_status

    if status == "MANUAL_REVIEW":
        reason = (
            f"Crawl blocked: Source '{source.name}' ({source.base_url}) is pending Admin Review (status: MANUAL_REVIEW). "
            "An authorized Admin or Super Admin must inspect source permissions and approve the source before automated crawling can proceed."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="PERMISSION_BLOCKED",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Navigate to Admin Global Sources > Review to inspect source permissions and approve or reject.",
            context={"permission_status": status, "url": target_url, "source_id": source.id},
        )
        return False, reason

    if status == "REJECTED":
        reason = (
            f"Crawl blocked: Source '{source.name}' ({source.base_url}) was REJECTED during policy review. "
            "Automated crawling is prohibited for rejected sources."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="PERMISSION_BLOCKED",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Source is prohibited from crawling due to policy/ToS rejection. Do not retry.",
            context={"permission_status": status, "url": target_url, "source_id": source.id},
        )
        return False, reason

    if status == "DISABLED":
        reason = (
            f"Crawl blocked: Source '{source.name}' ({source.base_url}) is currently DISABLED. "
            "An Administrator must enable the source in Admin Sources configuration to allow crawling."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="PERMISSION_BLOCKED",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Re-enable source in source settings if crawling is required.",
            context={"permission_status": status, "url": target_url, "is_active": source.is_active},
        )
        return False, reason

    if status == "AUTHORIZATION_REQUIRED":
        reason = (
            f"Crawl blocked: Source '{source.name}' requires authentication or credentials (status: AUTHORIZATION_REQUIRED). "
            "Public automated web collection is prohibited without configured access."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="PERMISSION_BLOCKED",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Provide authenticated API credentials or obtain data licensing before crawling.",
            context={"permission_status": status, "url": target_url},
        )
        return False, reason

    if status == "BLOCKED":
        block_reasons = []
        if perm.robots_txt_status == "parsed" and not perm.robots_allowed:
            block_reasons.append("robots.txt Disallow directive")
        if perm.has_captcha:
            block_reasons.append("CAPTCHA challenge protection")
        if perm.has_anti_bot:
            block_reasons.append("Anti-bot / Cloudflare challenge")
        if not perm.public_access_available:
            block_reasons.append("Private/non-public access")
        reason_desc = ", ".join(block_reasons) if block_reasons else "site policy or ToS restriction"
        reason = (
            f"Crawl blocked: Target {target_url} on '{source.name}' is prohibited by {reason_desc}. "
            "Never solve, bypass, or circumvent robots.txt, CAPTCHA, or anti-bot protections."
        )
        write_crawl_log(
            db,
            level="ERROR",
            category="PERMISSION_BLOCKED",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Respect robots.txt and site protections. Automated crawling cannot proceed on this domain.",
            context={"permission_status": status, "url": target_url},
        )
        return False, reason

    if status not in ALLOWED_CRAWL_STATUSES:
        reason = (
            f"Crawl blocked: Source '{source.name}' has unapproved status ({status}). "
            "Only APPROVED_PUBLIC or APPROVED_WITH_RESTRICTIONS sources may be crawled."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="PERMISSION_BLOCKED",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Review SourcePermission status and approve if eligible.",
            context={"permission_status": status, "url": target_url},
        )
        return False, reason

    # Check access protection flags strictly
    active_protections = []
    if perm.has_captcha:
        active_protections.append("CAPTCHA")
    if perm.has_anti_bot:
        active_protections.append("Anti-Bot Protection")
    if perm.has_paywall:
        active_protections.append("Paywall Gate")
    if perm.requires_login:
        active_protections.append("Login Required")

    if active_protections:
        prot_str = ", ".join(active_protections)
        reason = (
            f"Crawl refused: Source '{source.name}' has active protection mechanism ({prot_str}). "
            "Automated collection cannot bypass CAPTCHAs, paywalls, or authentication gates."
        )
        write_crawl_log(
            db,
            level="ERROR",
            category="ACCESS_RESTRICTION",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Keep source disabled from automated crawling; use licensed export or manual upload.",
        )
        return False, reason

    if not allow_inactive and not source.is_active:
        reason = (
            f"Crawl blocked: Source '{source.name}' ({source.base_url}) is currently inactive. "
            "An Administrator must activate the source before crawling can proceed."
        )
        write_crawl_log(
            db,
            level="WARNING",
            category="SOURCE_INACTIVE",
            source_id=source.id,
            crawl_job_id=crawl_job.id if crawl_job else None,
            message=reason,
            suggested_action="Activate the source in Admin Global Sources if collection is required.",
            context={"is_active": source.is_active, "url": target_url},
        )
        return False, reason

    # Domain allowlist check
    if source.crawler_config and source.crawler_config.stay_within_domain:
        if not is_domain_allowed(target_url, source.domain, perm.domain_allowlist_json):
            reason = f"Crawl blocked: Target URL {target_url} is outside source domain allowlist ({source.domain})."
            write_crawl_log(
                db,
                level="WARNING",
                category="ALLOWLIST_VIOLATION",
                source_id=source.id,
                crawl_job_id=crawl_job.id if crawl_job else None,
                message=reason,
                suggested_action="Restrict crawler pagination/links to approved domains in SourcePermission.",
            )
            return False, reason

    return True, None


def is_job_retry_eligible(job: CrawlJob) -> tuple[bool, str]:
    """Determine whether a crawl job can be retried based on source status, policy compliance, and failure type."""
    # 1. No automatic retry for persistent HTTP 403 access denial
    if job.status == "HTTP_403_ACCESS_DENIED":
        return False, "Source approved, but website returned HTTP 403. Automatic retry disabled pending authorized access verification."

    # 2. Check retry count limits
    if job.retry_count >= job.max_retries:
        return False, f"Job has reached the maximum retry limit ({job.max_retries})."

    source = job.source
    if source is None:
        return False, "Associated DataSource no longer exists."

    perm = source.permission
    if perm is None:
        return False, f"Source '{source.name}' has no permissions classified (MANUAL_REVIEW required)."

    # 3. Check current source status
    status = perm.permission_status
    if status == "MANUAL_REVIEW":
        return False, f"Source '{source.name}' is in MANUAL_REVIEW. An Admin must approve the source before retrying."

    if status == "REJECTED":
        return False, f"Source '{source.name}' was REJECTED by policy review. Retrying is prohibited."

    if status == "DISABLED":
        return False, f"Source '{source.name}' is currently DISABLED. Enable the source before retrying."

    if status == "AUTHORIZATION_REQUIRED":
        return False, f"Source '{source.name}' requires authorization/login credentials."

    if status == "BLOCKED":
        return False, f"Source '{source.name}' is BLOCKED by robots.txt or site policy. Retrying is prohibited."

    if status not in ALLOWED_CRAWL_STATUSES:
        return False, f"Source '{source.name}' status ({status}) is not approved for crawling."

    if not source.is_active:
        return False, f"Source '{source.name}' is currently inactive. An Administrator must activate the source before crawling."

    if perm.has_captcha or perm.has_anti_bot or perm.has_paywall or perm.requires_login:
        return False, f"Source '{source.name}' has active protection mechanisms (CAPTCHA / anti-bot / paywall / login). Retrying is prohibited."

    if perm.robots_txt_status == "parsed" and not perm.robots_allowed:
        return False, f"Source '{source.name}' is prohibited by robots.txt Disallow directive. Retrying is prohibited."

    # 4. If the job was BLOCKED_BY_POLICY:
    if job.status == "BLOCKED_BY_POLICY":
        # If the historical job was blocked due to MANUAL_REVIEW, and the source is now APPROVED and active without blocks:
        if job.source_status_at_start == "MANUAL_REVIEW" and status in ALLOWED_CRAWL_STATUSES and source.is_active:
            return True, "Source was reviewed and approved by an Administrator. Manual retry permitted."
        return False, "Crawl blocked by verified policy. Automatic retry disabled."

    return True, "Source is approved and eligible for retry."


def review_source_permission(
    db: Session,
    source: DataSource,
    decision: str,
    *,
    actor_user_id: int | None = None,
    reviewer_name: str | None = None,
    notes: str | None = None,
    crawl_delay_seconds: float | None = None,
    domain_allowlist: list[str] | None = None,
) -> SourcePermission:
    """Explicit Admin / Super Admin policy review for a data source."""
    perm = source.permission
    if perm is None:
        perm = SourcePermission(
            source_id=source.id,
            domain_allowlist_json=[source.domain],
        )
        db.add(perm)
        db.flush()

    norm_decision = decision.strip().upper()
    decision_map = {
        "APPROVED_PUBLIC": "APPROVED_PUBLIC",
        "APPROVE_PUBLIC": "APPROVED_PUBLIC",
        "APPROVE": "APPROVED_PUBLIC",
        "APPROVED_WITH_RESTRICTIONS": "APPROVED_WITH_RESTRICTIONS",
        "APPROVE_RESTRICTIONS": "APPROVED_WITH_RESTRICTIONS",
        "REJECTED": "REJECTED",
        "REJECT": "REJECTED",
        "DISABLED": "DISABLED",
        "DISABLE": "DISABLED",
        "MANUAL_REVIEW": "MANUAL_REVIEW",
    }

    target_status = decision_map.get(norm_decision)
    if not target_status:
        raise ValueError(
            f"Invalid review decision: '{decision}'. Must be one of APPROVED_PUBLIC, APPROVED_WITH_RESTRICTIONS, REJECTED, DISABLED, MANUAL_REVIEW."
        )

    # Strictly prevent approving sources where robots.txt forbids or anti-bot / CAPTCHA is present
    if target_status in ALLOWED_CRAWL_STATUSES:
        if perm.robots_txt_status == "parsed" and not perm.robots_allowed:
            raise ValueError("Cannot approve source: robots.txt strictly disallows crawling on this domain.")
        if perm.has_captcha or perm.has_anti_bot:
            raise ValueError("Cannot approve source: CAPTCHA or anti-bot challenge is active on this domain.")

    before = {
        "source_status": source.status,
        "is_active": source.is_active,
        "permission_status": perm.permission_status,
        "notes": perm.notes,
    }

    perm.permission_status = target_status
    source.status = target_status
    source.is_active = target_status in ALLOWED_CRAWL_STATUSES

    if crawl_delay_seconds is not None:
        perm.crawl_delay_seconds = max(1.0, float(crawl_delay_seconds))
        perm.requests_per_minute = max(1, min(60, int(60.0 / perm.crawl_delay_seconds)))
        if source.crawler_config:
            source.crawler_config.request_delay_seconds = perm.crawl_delay_seconds

    if domain_allowlist is not None:
        perm.domain_allowlist_json = list(dict.fromkeys([source.domain, *domain_allowlist]))

    reviewer_label = reviewer_name or (f"User #{actor_user_id}" if actor_user_id else "Admin Reviewer")
    timestamp = datetime.now(timezone.utc)
    timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S UTC")
    new_note = f"[{reviewer_label} at {timestamp_str}] Decision: {target_status}. Notes: {notes or 'No notes provided.'}"
    if perm.notes:
        perm.notes = f"{new_note}\n---\n{perm.notes}"
    else:
        perm.notes = new_note

    perm.reviewed_by = reviewer_label
    perm.reviewed_at = timestamp
    perm.review_decision = target_status
    perm.evaluated_at = timestamp
    source.updated_at = timestamp

    # Record approval history, reviewer, timestamp, and policy decisions in database change history
    write_change_history(
        db,
        source_id=source.id,
        entity_table="data_sources",
        entity_id=str(source.id),
        change_type="ADMIN_POLICY_REVIEW",
        actor_user_id=actor_user_id,
        before=before,
        after={
            "source_status": source.status,
            "is_active": source.is_active,
            "permission_status": perm.permission_status,
            "decision": target_status,
            "reviewer": reviewer_label,
            "timestamp": timestamp_str,
        },
        reason=notes or f"Admin policy decision: {target_status}",
    )

    write_crawl_log(
        db,
        level="INFO",
        category="POLICY_REVIEW",
        source_id=source.id,
        message=f"Admin policy decision applied: {target_status} by {reviewer_label}. Notes: {notes or ''}".strip(),
        suggested_action=(
            "Source is approved and active for crawling."
            if source.is_active
            else "Source is disabled/rejected; automated crawling blocked."
        ),
        context={
            "decision": target_status,
            "reviewer_user_id": actor_user_id,
            "reviewer_name": reviewer_label,
            "evaluated_at": perm.evaluated_at.isoformat(),
        },
    )

    # Note: Do not rewrite historical crawl job records when an admin changes a source status.
    # Historical records must preserve their original execution status and start conditions.

    db.commit()
    db.refresh(perm)
    db.refresh(source)
    return perm

