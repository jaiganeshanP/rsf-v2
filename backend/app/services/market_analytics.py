from __future__ import annotations

import csv
import hashlib
import io
import re
from collections import Counter
from collections.abc import Callable
from datetime import date, timedelta
from typing import Any

from sqlalchemy import and_, distinct, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models import MarketJobPosting, MarketPostingSkill, MarketSource
from app.services.market_research import (
    extract_explicit_skills_for_posting,
    extract_skills_from_jd,
)
from app.services.validator import normalize_skill_name

_UNVERIFIED_SOURCE_TYPES = frozenset({"ai_predicted", "ai_inferred", "synthetic", "mock"})
_UNVERIFIED_POSTING_PREFIXES = ("JD2-", "SYNTH-")


def market_evidence_posting_filter():
    """Exclude demo and inferred postings when discovering available market evidence."""
    return and_(
        MarketJobPosting.source.has(
            func.lower(func.trim(MarketSource.source_type)).notin_(sorted(_UNVERIFIED_SOURCE_TYPES))
        ),
        *(func.upper(MarketJobPosting.external_posting_id).not_like(f"{prefix}%")
          for prefix in _UNVERIFIED_POSTING_PREFIXES),
    )



def _normalize_jd_text(jd_text: str | None) -> str:
    if not jd_text:
        return ""
    return re.sub(r"\s+", " ", jd_text.strip().lower())


def deduplicate_postings(postings: list[MarketJobPosting]) -> list[MarketJobPosting]:
    """Keep only verified, unique original job descriptions (remove duplicate postings)."""
    seen_hashes: set[str] = set()
    seen_jd_contents: set[tuple[str, str]] = set()
    unique: list[MarketJobPosting] = []

    for p in postings:
        src_type = (p.source.source_type if p.source else "").strip().lower()
        if src_type in _UNVERIFIED_SOURCE_TYPES or (p.external_posting_id or "").upper().startswith(_UNVERIFIED_POSTING_PREFIXES):
            # Demo rows are stored for demonstrations, never evidence of actual demand.
            continue

        d_hash = (p.dedup_hash or "").strip()
        if d_hash and d_hash in seen_hashes:
            continue

        jd_norm = _normalize_jd_text(p.jd_text)
        ext_id = (p.external_posting_id or "").strip()
        # Reposted or copied bodies are one evidence item, regardless of ID/source.
        if jd_norm:
            content_key = (p.canonical_role.strip().lower(), jd_norm)
            if content_key in seen_jd_contents:
                continue
            seen_jd_contents.add(content_key)

        if d_hash:
            seen_hashes.add(d_hash)
        unique.append(p)

    return unique


def _build_dedup_hash(
    source_name: str,
    external_posting_id: str,
    canonical_role: str,
    industry: str,
    geography: str,
    posted_date: date,
) -> str:
    raw = "|".join(
        [
            source_name.strip().lower(),
            external_posting_id.strip().lower(),
            canonical_role.strip().lower(),
            industry.strip().lower(),
            geography.strip().lower(),
            posted_date.isoformat(),
        ]
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def ingest_market_postings(
    db: Session,
    *,
    source_name: str,
    source_type: str,
    license_note: str | None,
    postings: list[dict[str, Any]],
    commit: bool = True,
    on_insert: Callable[[list[dict[str, Any]]], None] | None = None,
) -> dict[str, Any]:
    """Ingest and deduplicate real job-posting records with normalized skill mentions."""
    from sqlalchemy.dialects.postgresql import insert as pg_insert
    clean_src_name = source_name.strip()[:255]
    stmt = (
        pg_insert(MarketSource)
        .values(
            name=clean_src_name,
            source_type=source_type.strip(),
            license_note=license_note.strip() if license_note else None,
        )
        .on_conflict_do_update(
            index_elements=[MarketSource.name],
            set_={"name": clean_src_name},
        )
        .returning(MarketSource)
    )
    source = db.execute(stmt).scalar_one()

    inserted = 0
    deduplicated = 0
    seen_batch_hashes: set[tuple[str, str]] = set()

    # Pre-compute dedup hashes for the chunk to eliminate N queries
    prepared_items: list[dict[str, Any]] = []
    chunk_hashes: list[str] = []
    for item in postings:
        ext_id = str(item["external_posting_id"]).strip()[:255]
        canonical_role = str(item["canonical_role"]).strip()[:512]
        industry = str(item["industry"]).strip()[:512]
        geography = str(item.get("geography") or "Global").strip()[:1024]
        p_date = item["posted_date"]
        if isinstance(p_date, str):
            p_date = date.fromisoformat(p_date)
        d_hash = _build_dedup_hash(source.name, ext_id, canonical_role, industry, geography, p_date)
        chunk_hashes.append(d_hash)
        prepared_items.append({
            "raw": item,
            "ext_id": ext_id,
            "canonical_role": canonical_role,
            "industry": industry,
            "geography": geography,
            "posted_date": p_date,
            "dedup_hash": d_hash,
        })

    existing_db_hashes: set[str] = set()
    if chunk_hashes:
        existing_db_hashes = set(
            db.scalars(
                select(MarketJobPosting.dedup_hash).where(MarketJobPosting.dedup_hash.in_(chunk_hashes))
            ).all()
        )

    # Pre-fetch existing JD texts for chunk to eliminate N full-table text scans
    chunk_jd_texts = [
        (p["raw"].get("jd_text") or "").strip()
        for p in prepared_items
        if (p["raw"].get("jd_text") or "").strip() and not p["ext_id"].startswith("JD2-")
    ]
    existing_db_jds: set[tuple[str, str]] = set()
    if chunk_jd_texts:
        # Query in batches of 500 to stay well under query parameter limits
        for i in range(0, len(chunk_jd_texts), 500):
            sub_jds = chunk_jd_texts[i : i + 500]
            for r_role, r_jd in db.execute(
                select(func.lower(MarketJobPosting.canonical_role), MarketJobPosting.jd_text).where(
                    MarketJobPosting.jd_text.in_(sub_jds)
                )
            ).all():
                if r_jd:
                    existing_db_jds.add((r_role, r_jd))

    to_insert_postings: list[tuple[MarketJobPosting, list[str]]] = []
    accepted: list[dict[str, Any]] = []
    seen_chunk_hashes: set[str] = set()

    for prep in prepared_items:
        if prep["dedup_hash"] in existing_db_hashes or prep["dedup_hash"] in seen_chunk_hashes:
            deduplicated += 1
            continue
        seen_chunk_hashes.add(prep["dedup_hash"])

        item = prep["raw"]
        canonical_role = prep["canonical_role"]
        ext_id = prep["ext_id"]
        jd_text = (item.get("jd_text") or "").strip() or None
        jd_norm = _normalize_jd_text(jd_text)
        if jd_norm and not ext_id.startswith("JD2-"):
            content_key = (canonical_role.lower(), hashlib.md5(jd_norm.encode("utf-8")).hexdigest())
            if content_key in seen_batch_hashes:
                deduplicated += 1
                continue
            # Check if identical JD text exists in DB for this role (using chunk pre-fetch)
            if (canonical_role.lower(), jd_text) in existing_db_jds:
                deduplicated += 1
                continue
            seen_batch_hashes.add(content_key)
            if jd_text:
                existing_db_jds.add((canonical_role.lower(), jd_text))

        source_url = (item.get("source_url") or "").strip() or None
        posting = MarketJobPosting(
            source_id=source.id,
            external_posting_id=ext_id,
            dedup_hash=prep["dedup_hash"],
            canonical_role=canonical_role,
            domain=str(item["domain"]).strip() if item.get("domain") else None,
            industry=prep["industry"],
            geography=prep["geography"],
            posted_date=prep["posted_date"],
            raw_title=str(item.get("raw_title") or canonical_role).strip()[:1024],
            source_url=source_url,
            jd_text=jd_text,
        )
        db.add(posting)

        combined_skills = list(item.get("skills", []))
        if jd_text:
            combined_skills.extend(extract_skills_from_jd(jd_text, db=db))
        to_insert_postings.append((posting, combined_skills))
        if on_insert is not None:
            accepted.append(item)

    # Single flush to assign IDs for all postings in this chunk at once
    if to_insert_postings:
        db.flush()
        for posting, combined_skills in to_insert_postings:
            seen_skills: set[str] = set()
            for raw_skill in combined_skills:
                norm = normalize_skill_name(str(raw_skill))[:255]
                if not norm or norm.lower() in seen_skills:
                    continue
                seen_skills.add(norm.lower())
                db.add(
                    MarketPostingSkill(
                        posting_id=posting.id,
                        skill_name_normalized=norm,
                    )
                )
            inserted += 1

    if on_insert is not None and accepted:
        on_insert(accepted)
    if commit:db.commit()
    else:db.flush()
    return {
        "inserted_ids": [posting.id for posting,_ in to_insert_postings],
        "inserted": inserted,
        "deduplicated": deduplicated,
        "total_received": len(postings),
        "failed": 0,
        "errors": [],
    }


DEFAULT_TREND_CONFIG = {
    "weights": {
        "external_demand": 0.4,
        "expert_rating": 0.3,
        "internal_demand": 0.2,
        "automation_exposure": 0.1,
    },
    "emerging_at": 0.5,
    "growing_at": 0.25,
    "declining_at": -0.25,
    "freshness_months": 12,
}

M18_TO_FRAMEWORK = {
    "Emerging": "Emerging",
    "Growing": "Current",
    "Stable": "Current",
    "Declining": "Declining",
}


def calculate_trend_score(
    signals: list[dict],
    cfg: dict | None = None,
    roles_mapped: int = 1,
    today: date | None = None,
) -> dict:
    """Calculate skill trend score T = sum(w_i * s_i) matching spec Appendix C (Section 22.6)."""
    if cfg is None:
        cfg = DEFAULT_TREND_CONFIG
    if today is None:
        today = date.today()

    if not signals:
        return {
            "score": None,
            "trend": "No evidence",
            "confidence": "Low",
            "sources": 0,
            "stale": 0,
            "framework_trend": "Current",
        }

    from collections import defaultdict
    from datetime import datetime
    import calendar

    by_type = defaultdict(list)
    for s in signals:
        by_type[s.get("signal_type")].append(float(s.get("value", 0.0)))

    weights = cfg.get("weights", DEFAULT_TREND_CONFIG["weights"])
    wsum = 0.0
    total = 0.0

    for stype, vals in by_type.items():
        w = weights.get(stype, 0.0)
        if w > 0 and vals:
            wsum += w
            total += w * (sum(vals) / len(vals))

    score = round(total / wsum, 3) if wsum > 0 else 0.0

    emerging_at = cfg.get("emerging_at", 0.5)
    growing_at = cfg.get("growing_at", 0.25)
    declining_at = cfg.get("declining_at", -0.25)

    if score >= emerging_at and roles_mapped <= 2:
        trend = "Emerging"
    elif score >= growing_at:
        trend = "Growing"
    elif score <= declining_at:
        trend = "Declining"
    else:
        trend = "Stable"

    # Freshness cutoff (12 months)
    freshness_months = cfg.get("freshness_months", 12)
    cutoff = datetime(today.year, today.month, today.day).date()
    month = cutoff.month - freshness_months
    year = cutoff.year
    while month <= 0:
        month += 12
        year -= 1
    day = min(cutoff.day, calendar.monthrange(year, month)[1])
    cutoff_date = date(year, month, day)

    stale_count = 0
    fresh_source_ids = set()
    has_expert = False

    for s in signals:
        ed = s.get("evidence_date")
        if isinstance(ed, str):
            try:
                ed = datetime.fromisoformat(ed.replace("Z", "+00:00")).date()
            except Exception:
                ed = cutoff_date
        elif isinstance(ed, datetime):
            ed = ed.date()

        if ed and ed < cutoff_date:
            stale_count += 1
        else:
            if s.get("source_id"):
                fresh_source_ids.add(str(s["source_id"]))

        if s.get("source_type") == "Expert review" or s.get("signal_type") == "expert_rating":
            has_expert = True

    sources_count = len(fresh_source_ids)
    if sources_count >= 3 and has_expert:
        confidence = "High"
    elif sources_count >= 2:
        confidence = "Medium"
    else:
        confidence = "Low"

    if stale_count > 0 and confidence != "Low":
        confidence = "Medium" if confidence == "High" else "Low"

    framework_trend = M18_TO_FRAMEWORK.get(trend, "Current")

    return {
        "score": score,
        "trend": trend,
        "framework_trend": framework_trend,
        "confidence": confidence,
        "sources": sources_count,
        "stale": stale_count,
    }


def _classify_period_trend(
    prev_count: int,
    prev_total: int,
    curr_count: int,
    curr_total: int,
) -> str:
    """Classify period-over-period trend, accounting for sample size and statistical uncertainty.
    
    When sample sizes are small or heavily imbalanced, small percentage point shifts fall within
    the statistical margin of error. We require stronger evidence before asserting a confident
    Growing or Declining trend.
    """
    if prev_total <= 0 or curr_total <= 0:
        return "Insufficient data"

    prev_share = (prev_count / prev_total) * 100.0
    curr_share = (curr_count / curr_total) * 100.0
    delta = curr_share - prev_share

    imbalance_ratio = max(prev_total, curr_total) / max(1, min(prev_total, curr_total))
    if min(prev_total, curr_total) < 50 and imbalance_ratio > 10:
        # High uncertainty due to small baseline or severe period skew: require +/- 8.0 pp
        threshold = 8.0
    else:
        threshold = 3.0

    if prev_share < 5.0 and delta >= threshold:
        return "Emerging"
    if delta >= threshold:
        return "Growing"
    if delta <= -threshold:
        return "Declining"
    return "Stable"


def get_equivalent_industries(industry: str) -> list[str]:
    """Resolve equivalent industry taxonomy variants to ensure complete market evidence matching."""
    if not industry:
        return []
    norm = industry.strip().lower()
    if norm in (
        "information technology",
        "information technology services",
        "information technology & services",
        "it services",
        "it",
        "technology",
    ):
        return ["Information Technology", "Information Technology Services", "Information Technology & Services"]
    if norm in (
        "banking & financial services",
        "financial services",
        "banking",
        "banking, financial services & corporate",
    ):
        return ["Banking & Financial Services", "Financial Services", "Banking, Financial Services & Corporate"]
    if norm in (
        "healthcare & pharmaceuticals",
        "healthcare",
        "hospitality & healthcare",
        "healthcare & hospital systems",
    ):
        return ["Healthcare & Pharmaceuticals", "Healthcare", "Healthcare & Hospital Systems"]
    if norm in (
        "media & entertainment",
        "media, film & digital content",
        "media, entertainment & gaming",
        "media, entertainment & freelancing",
    ):
        return ["Media & Entertainment", "Media, Film & Digital Content", "Media, Entertainment & Gaming", "Media, Entertainment & Freelancing"]
    if norm in (
        "manufacturing & industrial",
        "industrial manufacturing",
        "automotive, aerospace & heavy manufacturing",
    ):
        return ["Manufacturing & Industrial", "Industrial Manufacturing", "Automotive, Aerospace & Heavy Manufacturing"]
    return [industry.strip()]


def get_canonical_role_synonyms(role_name: str) -> list[str]:
    """Retrieve canonical role title and validated synonyms for market query."""
    clean = role_name.strip().lower()
    synonym_map = {
        "ai engineer": [
            "ai engineer",
            "artificial intelligence engineer",
        ],
        "generative ai engineer": [
            "generative ai engineer",
            "genai engineer",
            "llm engineer",
        ],
        "genai engineer": [
            "genai engineer",
            "generative ai engineer",
            "llm engineer",
        ],
        "llm engineer": [
            "llm engineer",
            "generative ai engineer",
            "genai engineer",
        ],
        "machine learning engineer": [
            "machine learning engineer",
            "ml engineer",
            "mle",
            "ml developer",
        ],
        "software engineer": [
            "software engineer",
            "software developer",
            "software development engineer",
            "sde",
            "swe",
        ],
        "data engineer": [
            "data engineer",
            "big data engineer",
        ],
        "qa engineer": [
            "qa engineer",
            "qa automation engineer",
            "quality assurance engineer",
            "sdet",
        ],
        "devops engineer": [
            "devops engineer",
            "site reliability engineer",
            "sre",
        ],
        "cloud engineer": [
            "cloud engineer",
            "cloud infrastructure engineer",
            "cloud solutions architect",
        ],
        "cybersecurity engineer": [
            "cybersecurity engineer",
            "security engineer",
            "information security engineer",
        ],
        "windows administrator": [
            "windows administrator",
            "windows server administrator",
            "windows system administrator",
            "windows systems administrator",
            "windows administrator l2",
            "windows admin — systems administration",
        ],
        "linux administrator": [
            "linux administrator",
            "linux system administrator",
            "linux systems administrator",
            "linux systems administration",
            "linux admin — systems administration",
            "unix administrator",
            "unix systems administrator",
        ],
        "backend developer": [
            "backend developer",
            "backend engineer",
            "back-end developer",
            "back-end engineer",
            "back end developer",
            "back end engineer",
        ],
        "full stack developer": [
            "full stack developer",
            "full-stack developer",
            "full stack engineer",
            "full-stack engineer",
            "fullstack developer",
        ],
        "data analyst": [
            "data analyst",
            "business intelligence analyst",
            "bi analyst",
        ],
        "project manager": [
            "project manager",
            "it project manager",
            "technical project manager",
        ],
        "product manager": [
            "product manager",
            "technical product manager",
        ],
    }
    for canon, syns in synonym_map.items():
        if clean == canon or clean in syns:
            return syns
    return [role_name.strip()]


_OS_ADMIN_EXCLUDED_TITLE_RE = re.compile(
    r"(?:customer\s+windows|\bsensor\b|\bkernel\b|\bcuda\b|c\+\+|\bcno\s+developer\b|\btest\s+developer\b|mac,\s*linux,\s*or\s*windows|\bprogram\s+manager\b|\bsoftware\s+engineer\b|\bhardware\s+systems\b|\bsystems\s+design\b)",
    re.IGNORECASE,
)
_WINDOWS_ADMIN_TITLE_RE = re.compile(
    r"\bwindows\b.*(?:admin|server|systems?|infrastructure|endpoint|operations|beheerder|sme|sre|patch|automation|support|desktop|intune|aws)|\b(?:active\s+directory|directory\s+services|intune|sccm)\b",
    re.IGNORECASE,
)
_WINDOWS_ADMIN_JD_RE = re.compile(
    r"\b(?:windows|active\s+directory|group\s+policy|wsus|powershell|entra\s+id|azure\s+ad|sccm|intune)\b",
    re.IGNORECASE,
)
_LINUX_ADMIN_TITLE_RE = re.compile(
    r"\b(?:linux|unix|rhel|red\s*hat|ubuntu)\b.*(?:admin|system|sysadmin|infra|engineer|ops|operations|beheerder)",
    re.IGNORECASE,
)
_LINUX_ADMIN_JD_RE = re.compile(
    r"\b(?:linux|rhel|ubuntu|centos|ansible|systemd)\b",
    re.IGNORECASE,
)
_SYSADMIN_CANONICAL_ROLES: tuple[str, ...] = (
    "system administrator",
    "systems administrator",
    "sysadmin",
    "it administrator",
    "systems engineer",
    "senior systems engineer",
    "infrastructure engineer",
    "senior infrastructure engineer",
)


def _matches_specialized_admin_posting(posting: MarketJobPosting, clean_role: str) -> bool:
    """Filter candidate admin/systems postings strictly for Windows or Linux administration."""
    rt = posting.raw_title or ""
    cr = posting.canonical_role or ""
    jd = posting.jd_text or ""
    if _OS_ADMIN_EXCLUDED_TITLE_RE.search(rt):
        return False

    cr_low = cr.strip().lower()
    if clean_role == "windows administrator":
        if cr_low in get_canonical_role_synonyms("windows administrator"):
            return True
        if re.search(r"\blinux\b|\bunix\b", rt, re.I) and not re.search(r"\bwindows\b", rt, re.I):
            return False
        if _WINDOWS_ADMIN_TITLE_RE.search(rt) or _WINDOWS_ADMIN_TITLE_RE.search(cr):
            return True
        return cr_low in _SYSADMIN_CANONICAL_ROLES and bool(_WINDOWS_ADMIN_JD_RE.search(f"{rt} {jd}"))

    if clean_role == "linux administrator":
        if cr_low in get_canonical_role_synonyms("linux administrator"):
            return True
        if re.search(r"\bwindows\b", rt, re.I) and not re.search(r"\blinux\b|\bunix\b", rt, re.I):
            return False
        if _LINUX_ADMIN_TITLE_RE.search(rt) or _LINUX_ADMIN_TITLE_RE.search(cr):
            return True
        return cr_low in _SYSADMIN_CANONICAL_ROLES and bool(_LINUX_ADMIN_JD_RE.search(f"{rt} {jd}"))

    return True


def fetch_role_market_postings(
    db: Session,
    *,
    role_name: str,
    industry: str,
    geography: str,
    start_date: date,
    end_date: date,
    allow_industry_fallback: bool = True,
) -> list[MarketJobPosting]:
    """Fetch and deduplicate real, non-synthetic job postings matching a role and context."""
    clean_role = role_name.strip().lower()
    role_synonyms = [s.lower() for s in get_canonical_role_synonyms(role_name)]

    def _role_clause():
        base = func.lower(MarketJobPosting.canonical_role).in_(role_synonyms)
        if clean_role == "windows administrator":
            return or_(
                base,
                MarketJobPosting.raw_title.ilike("%windows%"),
                MarketJobPosting.canonical_role.ilike("%windows%"),
                MarketJobPosting.raw_title.ilike("%active directory%"),
                MarketJobPosting.raw_title.ilike("%directory services%"),
                MarketJobPosting.raw_title.ilike("%intune%"),
                MarketJobPosting.raw_title.ilike("%sccm%"),
                func.lower(MarketJobPosting.canonical_role).in_(_SYSADMIN_CANONICAL_ROLES),
            )
        if clean_role == "linux administrator":
            return or_(
                base,
                MarketJobPosting.raw_title.ilike("%linux%"),
                MarketJobPosting.canonical_role.ilike("%linux%"),
                MarketJobPosting.raw_title.ilike("%unix%"),
                func.lower(MarketJobPosting.canonical_role).in_(_SYSADMIN_CANONICAL_ROLES),
            )
        return base

    def _build_stmt(filter_industry: bool):
        stmt = (
            select(MarketJobPosting)
            .options(joinedload(MarketJobPosting.skills), joinedload(MarketJobPosting.source))
            .where(
                market_evidence_posting_filter(),
                _role_clause(),
                MarketJobPosting.posted_date >= start_date,
                MarketJobPosting.posted_date <= end_date,
            )
        )
        if filter_industry and industry and industry.lower() != "cross-industry":
            eq_industries = [i.lower() for i in get_equivalent_industries(industry)]
            stmt = stmt.where(func.lower(MarketJobPosting.industry).in_(eq_industries))
        if geography and geography.strip().lower() != "global":
            stmt = stmt.where(func.lower(MarketJobPosting.geography) == geography.strip().lower())
        return stmt

    raw_postings = db.execute(_build_stmt(filter_industry=True)).unique().scalars().all()
    if allow_industry_fallback and not raw_postings and industry and industry.lower() != "cross-industry":
        raw_postings = db.execute(_build_stmt(filter_industry=False)).unique().scalars().all()

    postings = deduplicate_postings(list(raw_postings))
    if clean_role in ("windows administrator", "linux administrator"):
        postings = [p for p in postings if _matches_specialized_admin_posting(p, clean_role)]
    return postings


def analyze_market_trends(
    db: Session,
    *,
    role_name: str,
    industry: str,
    geography: str,
    start_date: date,
    end_date: date,
    skill_names: list[str],
    min_sample_size: int,
    tech_stacks: list[str] | None = None,
    allow_industry_fallback: bool = True,
) -> dict[str, Any]:
    """Compute Trend Ratio and period-over-period Skill Trend from real market postings."""
    if isinstance(start_date, str):
        start_date = date.fromisoformat(start_date.strip())
    if isinstance(end_date, str):
        end_date = date.fromisoformat(end_date.strip())

    postings = fetch_role_market_postings(
        db,
        role_name=role_name,
        industry=industry,
        geography=geography,
        start_date=start_date,
        end_date=end_date,
        allow_industry_fallback=allow_industry_fallback,
    )
    total_unique = len(postings)
    sources = sorted({p.source.name for p in postings if p.source})

    # Apply the same provenance and content deduplication to the broad denominator.
    market_stmt = select(func.count(MarketJobPosting.id)).where(
        market_evidence_posting_filter(),
        MarketJobPosting.posted_date >= start_date,
        MarketJobPosting.posted_date <= end_date,
    )
    if geography and geography.strip().lower() != "global":
        market_stmt = market_stmt.where(func.lower(MarketJobPosting.geography) == geography.strip().lower())
    total_market_postings = db.scalar(market_stmt) or 0

    total_days = max(1, (end_date - start_date).days)
    midpoint = start_date + timedelta(days=total_days // 2)

    prev_postings = [p for p in postings if p.posted_date <= midpoint]
    curr_postings = [p for p in postings if p.posted_date > midpoint]
    prev_total = len(prev_postings)
    curr_total = len(curr_postings)

    # If calendar midpoint leaves one half below min_sample_size while observed postings
    # span multiple dates with >= 2 * min_sample_size total volume, split chronologically
    # near the observed median posting date so P1 vs P2 remains statistically valid.
    observed_split_used = False
    if (
        (prev_total < min_sample_size or curr_total < min_sample_size)
        and total_unique >= max(2, 2 * min_sample_size)
    ):
        chronological_dates = sorted(p.posted_date for p in postings)
        candidate_dates = sorted(set(chronological_dates))
        if len(candidate_dates) >= 2:
            target_idx = total_unique // 2
            best_split: date | None = None
            best_dist = total_unique + 1
            for cand_date in candidate_dates[:-1]:
                p1_cnt = sum(1 for dt in chronological_dates if dt <= cand_date)
                p2_cnt = total_unique - p1_cnt
                if p1_cnt >= min_sample_size and p2_cnt >= min_sample_size:
                    dist = abs(p1_cnt - target_idx)
                    if dist < best_dist:
                        best_dist = dist
                        best_split = cand_date
            if best_split is not None:
                midpoint = best_split
                prev_postings = [p for p in postings if p.posted_date <= midpoint]
                curr_postings = [p for p in postings if p.posted_date > midpoint]
                prev_total = len(prev_postings)
                curr_total = len(curr_postings)
                observed_split_used = True

    target_norm_keys = {normalize_skill_name(sname).lower() for sname in skill_names if sname}

    overall_mentions: Counter[str] = Counter()
    prev_mentions: Counter[str] = Counter()
    curr_mentions: Counter[str] = Counter()

    for p in postings:
        # Count each unique original JD at most once per explicitly mentioned skill (no AI inference)
        explicit_skills = extract_explicit_skills_for_posting(p, target_norm_keys=target_norm_keys)
        for key in explicit_skills:
            overall_mentions[key] += 1
            if p.posted_date <= midpoint:
                prev_mentions[key] += 1
            else:
                curr_mentions[key] += 1

    limitations: list[str] = []
    has_ratio_sample = total_unique >= min_sample_size and total_unique > 0
    has_period_sample = prev_total >= min_sample_size and curr_total >= min_sample_size

    if total_unique == 0:
        limitations.append(
            "No market job-posting dataset supplied for this role, industry, geography, and observation window."
        )
    elif not has_ratio_sample:
        limitations.append(
            f"Only {total_unique} unique posting(s) found; minimum sample size is {min_sample_size} before reporting Trend Ratio."
        )
    elif not has_period_sample:
        limitations.append(
            f"Comparable sub-periods have {prev_total} and {curr_total} postings (minimum {min_sample_size} per period required to classify period-over-period Skill Trend)."
        )
    elif observed_split_used:
        limitations.append(
            f"Observed postings are concentrated in recent months; period-over-period Skill Trend compares P1 (<= {midpoint.isoformat()}, n={prev_total}) vs P2 (> {midpoint.isoformat()}, n={curr_total})."
        )

    imbalance_ratio = max(prev_total, curr_total) / max(1, min(prev_total, curr_total))
    if has_period_sample and min(prev_total, curr_total) < 50 and imbalance_ratio > 10:
        limitations.append(
            f"Sub-period posting volume is skewed (P1: {prev_total}, P2: {curr_total}); conservative uncertainty thresholds applied."
        )

    sample_confidence = "High" if (total_unique >= 100 and not (min(prev_total, curr_total) < 50 and imbalance_ratio > 10)) else ("Medium" if total_unique >= min_sample_size else "Low")

    skill_metrics: dict[str, dict[str, Any]] = {}
    for sname in skill_names:
        key = normalize_skill_name(sname).lower()
        mentions = overall_mentions.get(key, 0)
        ratio = round((mentions / total_unique) * 100.0, 1) if has_ratio_sample else None
        if ratio is not None:
            ratio = max(0.0, min(100.0, ratio))

        if has_ratio_sample and has_period_sample:
            trend = _classify_period_trend(
                prev_mentions.get(key, 0),
                prev_total,
                curr_mentions.get(key, 0),
                curr_total,
            )
            p1_share = round((prev_mentions.get(key, 0) / prev_total) * 100.0, 1)
            p2_share = round((curr_mentions.get(key, 0) / curr_total) * 100.0, 1)
        else:
            trend = "Insufficient data"
            p1_share = None
            p2_share = None

        skill_metrics[key] = {
            "skill_trend": trend,
            "trend_ratio": ratio,
            "mentions": mentions,
            "period_one_share": p1_share,
            "period_two_share": p2_share,
        }

    return {
        "skill_metrics": skill_metrics,
        "evidence": {
            "unique_postings": total_unique,
            "total_market_postings": total_market_postings,
            "period_one_postings": prev_total,
            "period_two_postings": curr_total,
            "sample_confidence": sample_confidence,
            "sources": sources,
            "geography": geography,
            "role_filter": role_name,
            "industry_filter": industry,
            "tech_stacks": [s.strip() for s in (tech_stacks or []) if s and s.strip()],
            "observation_window": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
            },
            "calculation_method": (
                "Skill Trend (%) = (Number of unique original job descriptions for the selected role "
                "that explicitly mention the skill / Total number of unique original job descriptions "
                "collected for that role) × 100. Period-over-period change is the difference between "
                "P2 and P1 market frequencies in percentage points."
            ),
            "limitations": limitations,
        },
    }


_EXPERIENCE_RE = re.compile(
    r"\b(\d+\s*[-–+to]*\s*\d*\s*(?:years?|yrs?)\s*(?:of\s+)?experience|fresher|entry[\s-]*level|0\s*[-–]\s*1\s*(?:years?|yrs?))\b",
    re.IGNORECASE,
)


def _extract_experience_requirement(raw_exp: str | None, jd_text: str | None) -> str | None:
    if raw_exp and raw_exp.strip():
        return raw_exp.strip()
    if jd_text:
        m = _EXPERIENCE_RE.search(jd_text)
        if m:
            return m.group(1).strip()
    return None


def ingest_market_postings_csv(
    db: Session,
    *,
    source_name: str,
    source_type: str,
    license_note: str | None,
    csv_text: str,
) -> dict[str, Any]:
    """Parse CSV job postings (skills separated by ';' or '|'), validate columns/rows, and ingest deduplicated rows."""
    reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff")))
    if not reader.fieldnames:
        raise ValueError("CSV file has no header row.")

    normalized_headers = {h.strip().lower(): h for h in reader.fieldnames if h and h.strip()}
    has_role = any(k in normalized_headers for k in ("canonical_role", "role", "job_role"))
    has_industry = "industry" in normalized_headers
    has_id_or_jd = any(k in normalized_headers for k in ("external_posting_id", "jd_text"))
    missing_cols: list[str] = []
    if not has_role:
        missing_cols.append("canonical_role")
    if not has_industry:
        missing_cols.append("industry")
    if not has_id_or_jd:
        missing_cols.append("external_posting_id or jd_text")
    if missing_cols:
        raise ValueError(f"Missing required CSV column(s): {', '.join(missing_cols)}")

    postings: list[dict[str, Any]] = []
    errors: list[str] = []
    total_rows = 0
    failed = 0

    for row_idx, raw_row in enumerate(reader, start=2):
        total_rows += 1
        row = {
            (k.strip().lower() if k else ""): (v.strip() if isinstance(v, str) else "")
            for k, v in raw_row.items()
        }
        canonical_role = row.get("canonical_role") or row.get("role") or row.get("job_role") or ""
        industry = row.get("industry") or ""
        jd_text = row.get("jd_text") or ""
        ext_id = row.get("external_posting_id") or ""
        geography = row.get("geography") or "Global"
        posted_date = row.get("posted_date") or date.today().isoformat()

        if not canonical_role or not industry:
            failed += 1
            errors.append(f"Row {row_idx}: missing required canonical_role or industry.")
            continue

        if not ext_id:
            if not jd_text:
                failed += 1
                errors.append(f"Row {row_idx}: missing external_posting_id and jd_text.")
                continue
            digest = hashlib.sha1(f"{canonical_role}|{industry}|{posted_date}|{jd_text}".encode("utf-8")).hexdigest()[:12]
            ext_id = f"CSV-{digest}"

        try:
            date.fromisoformat(posted_date)
        except ValueError:
            failed += 1
            errors.append(f"Row {row_idx}: invalid posted_date '{posted_date}' (expected YYYY-MM-DD).")
            continue

        raw_skills = row.get("skills") or ""
        sep = ";" if ";" in raw_skills else ("|" if "|" in raw_skills else ",")
        skills = [s.strip() for s in raw_skills.split(sep) if s.strip()]
        exp_req = _extract_experience_requirement(
            row.get("experience_requirements") or row.get("experience"),
            jd_text or None,
        )

        postings.append(
            {
                "external_posting_id": ext_id,
                "canonical_role": canonical_role,
                "domain": row.get("domain") or None,
                "industry": industry,
                "geography": geography,
                "posted_date": posted_date,
                "raw_title": row.get("raw_title") or canonical_role,
                "source_url": row.get("source_url") or None,
                "jd_text": jd_text or None,
                "experience_requirements": exp_req,
                "skills": skills,
            }
        )

    if total_rows == 0:
        raise ValueError("No posting rows found in CSV.")
    if not postings:
        return {
            "inserted": 0,
            "deduplicated": 0,
            "total_received": total_rows,
            "failed": failed,
            "errors": errors[:25],
        }

    result = ingest_market_postings(
        db,
        source_name=source_name,
        source_type=source_type,
        license_note=license_note,
        postings=postings,
    )
    return {
        "inserted": result["inserted"],
        "deduplicated": result["deduplicated"],
        "total_received": total_rows,
        "failed": failed,
        "errors": errors[:25],
    }


def get_market_dataset_summary(db: Session, limit: int = 500) -> dict[str, Any]:
    source_rows = list(db.scalars(select(MarketSource).order_by(MarketSource.name)))
    valid_source_ids = [
        s.id
        for s in source_rows
        if (s.source_type or "").strip().lower() not in _UNVERIFIED_SOURCE_TYPES
    ]

    sources = [
        {
            "name": s.name,
            "source_type": s.source_type,
            "license_note": s.license_note,
        }
        for s in source_rows
    ]

    if not valid_source_ids:
        details = [
            {
                "id": s.id,
                "name": s.name,
                "source_type": s.source_type,
                "license_note": s.license_note,
                "posting_count": 0,
            }
            for s in source_rows
        ]
        return {
            "total_unique_postings": 0,
            "sources": sources,
            "source_details": details,
            "segments": [],
        }

    # Query counts per source
    source_counts_query = (
        select(MarketJobPosting.source_id, func.count(MarketJobPosting.id))
        .where(
            MarketJobPosting.source_id.in_(valid_source_ids),
            ~MarketJobPosting.external_posting_id.ilike("JD2-%"),
            ~MarketJobPosting.external_posting_id.ilike("SYNTH-%"),
        )
        .group_by(MarketJobPosting.source_id)
    )
    counts = dict(db.execute(source_counts_query).all())

    details = [
        {
            "id": s.id,
            "name": s.name,
            "source_type": s.source_type,
            "license_note": s.license_note,
            "posting_count": counts.get(s.id, 0),
        }
        for s in source_rows
    ]

    total_unique = sum(counts.values())

    segments_query = (
        select(
            MarketJobPosting.canonical_role,
            MarketJobPosting.industry,
            MarketJobPosting.geography,
            func.count(MarketJobPosting.id).label("cnt"),
            func.min(MarketJobPosting.posted_date).label("earliest"),
            func.max(MarketJobPosting.posted_date).label("latest"),
        )
        .where(
            MarketJobPosting.source_id.in_(valid_source_ids),
            ~MarketJobPosting.external_posting_id.ilike("JD2-%"),
            ~MarketJobPosting.external_posting_id.ilike("SYNTH-%"),
        )
        .group_by(
            MarketJobPosting.canonical_role,
            MarketJobPosting.industry,
            MarketJobPosting.geography,
        )
        .order_by(func.count(MarketJobPosting.id).desc())
    )
    if limit and limit > 0:
        segments_query = segments_query.limit(limit)

    segments_raw = db.execute(segments_query).all()
    segments = [
        {
            "canonical_role": r[0],
            "industry": r[1],
            "geography": r[2],
            "unique_postings": r[3],
            "earliest_date": r[4].isoformat() if r[4] else "",
            "latest_date": r[5].isoformat() if r[5] else "",
        }
        for r in segments_raw
    ]

    return {
        "total_unique_postings": total_unique,
        "sources": sources,
        "source_details": details,
        "segments": segments,
    }


def delete_market_source(db: Session, source_id: int) -> bool:
    """Delete an imported market dataset source and its associated postings/skills."""
    source = db.execute(select(MarketSource).where(MarketSource.id == source_id)).scalar_one_or_none()
    if source is None:
        return False

    posting_ids = (
        db.execute(select(MarketJobPosting.id).where(MarketJobPosting.source_id == source_id))
        .scalars()
        .all()
    )
    if posting_ids:
        db.query(MarketPostingSkill).filter(MarketPostingSkill.posting_id.in_(posting_ids)).delete(
            synchronize_session=False
        )
        db.query(MarketJobPosting).filter(MarketJobPosting.source_id == source_id).delete(
            synchronize_session=False
        )
    db.delete(source)
    db.commit()
    return True

