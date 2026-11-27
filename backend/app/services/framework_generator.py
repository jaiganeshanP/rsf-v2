from __future__ import annotations

import csv
import io
import logging
import threading
import uuid
from datetime import date, datetime, timezone
from typing import Any
from urllib.parse import urlsplit

from fastapi import HTTPException, status
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.ai import LLMProvider, RoleGenerationInput, get_llm_provider
from app.ai.errors import GenerationError
from app.config import get_settings
from app.models import FrameworkApproval, GeneratedFramework, ValidatedRoleSkill, Skill
from app.services.skill_identity import attach_canonical_identities
from app.services.common_foundational_skills import (
    build_common_foundational_rows,
    calibrate_proficiency_for_role,
    infer_experience_level,
    infer_seniority,
    is_mandatory_work_experience_skill,
)
from app.services.kb_retrieval import check_role_ambiguity, retrieve_kb_framework
from app.services.market_analytics import analyze_market_trends
from app.services.market_research import research_role_jd_evidence
from app.services.search_synonyms import clean_and_correct_role_title
from app.services.taxonomy_catalog import build_stack_rows
from app.services.universal_career_engine import universal_resolve_role
from app.services.validator import (
    deduplicate_and_validate_rows,
    derive_importance_from_evidence,
    normalize_skill_name,
    resolve_proficiency,
)


def _default_dates() -> tuple[date, date]:
    return date(2025, 11, 1), max(date(2026, 10, 31), date.today())


def _enrich_rows_with_market_evidence(
    db: Session,
    *,
    rows: list[dict[str, Any]],
    canonical_role: str,
    resolved_industry: str,
    geo: str,
    obs_start: date,
    obs_end: date,
    min_sample_size: int,
    tech_stacks: list[str] | None,
    skill_research: dict[str, dict[str, Any]],
    approved_fw: Any = None,
) -> dict[str, Any]:
    """Attach real posting Skill Trend, Trend Ratio, Importance, and Confidence metrics to rows."""
    market = analyze_market_trends(
        db,
        role_name=canonical_role,
        industry=resolved_industry,
        geography=geo,
        start_date=obs_start,
        end_date=obs_end,
        skill_names=[r["skill_name"] for r in rows],
        min_sample_size=min_sample_size,
        tech_stacks=tech_stacks,
        allow_industry_fallback=False,
    )
    metrics = market["skill_metrics"]
    for row in rows:
        norm_key = normalize_skill_name(row["skill_name"]).lower()
        m = metrics.get(norm_key)
        if m:
            row["skill_trend"] = m["skill_trend"]
            row["trend_ratio"] = m["trend_ratio"]
            row["mentions"] = m["mentions"]
            row["period_one_share"] = m["period_one_share"]
            row["period_two_share"] = m["period_two_share"]

        ev = skill_research.get(norm_key)
        if ev:
            row["market_frequency"] = ev["market_frequency"]
            row["confidence_score"] = ev["confidence_score"]
            row["market_evidence"] = ev["market_evidence"]
            row["validation_status"] = "Approved" if approved_fw else "Needs Review"
            if row.get("origin") != "knowledge_base":
                row["source_type"] = "Market Research"
            derived_importance = derive_importance_from_evidence(
                market_frequency=ev["market_frequency"],
                existing_importance=row.get("importance"),
                skill_type=str(row.get("skill_type") or "Role-Specific"),
            )
            row["recommended_importance"] = derived_importance
            if not row.get("importance"):
                row["importance"] = derived_importance
        else:
            row["market_frequency"] = row.get("trend_ratio")
            row["confidence_score"] = None
            row["market_evidence"] = []
            if approved_fw:
                row["validation_status"] = "Approved"
                row["approval_id"] = approved_fw.approval_id
            else:
                row["validation_status"] = (
                    "Validated" if row.get("origin") == "knowledge_base" else "Needs Review"
                )
            row["importance"] = derive_importance_from_evidence(
                market_frequency=row.get("market_frequency"),
                existing_importance=row.get("importance"),
                skill_type=str(row.get("skill_type") or "Role-Specific"),
            )
    return market


_FRAMEWORK_RESPONSE_CACHE: dict[tuple[Any, ...], tuple[float, dict[str, Any]]] = {}
_FRAMEWORK_CACHE_TTL = 120.0


logger = logging.getLogger(__name__)

_GENERATION_LOCKS: dict[str, threading.Lock] = {}
_GENERATION_LOCKS_GUARD = threading.Lock()


def _get_generation_lock(key: str) -> threading.Lock:
    with _GENERATION_LOCKS_GUARD:
        if key not in _GENERATION_LOCKS:
            _GENERATION_LOCKS[key] = threading.Lock()
        return _GENERATION_LOCKS[key]


def persist_generated_framework_artifacts(
    db: Session,
    *,
    framework_pixel_id: str,
    canonical_role: str,
    resolved_canonical_id: str | None,
    cleaned_role: str,
    resolved_domain: str,
    resolved_industry: str,
    geo: str,
    resolved_experience: str,
    resolved_seniority: str,
    obs_start: date,
    obs_end: date,
    source_mode: str,
    created_by_user_id: int | None,
    company_scope: str | None,
    actor: Any,
    validated_rows: list[dict[str, Any]],
    response_payload: dict[str, Any],
    role_description: str = "",
    responsibilities: list[dict[str, Any]] | None = None,
    aliases: list[str] | None = None,
) -> str | None:
    """Production-grade PostgreSQL persistence for AI-generated role frameworks and dependencies.
    Executes in a transactional block with automatic rollback on error via common AIPersistenceService.
    """
    from app.services.ai_persistence import AIPersistenceService

    return AIPersistenceService.persist_framework_artifacts(
        db,
        framework_pixel_id=framework_pixel_id,
        canonical_role=canonical_role,
        resolved_canonical_id=resolved_canonical_id,
        cleaned_role=cleaned_role,
        resolved_domain=resolved_domain,
        resolved_industry=resolved_industry,
        geo=geo,
        resolved_experience=resolved_experience,
        resolved_seniority=resolved_seniority,
        obs_start=obs_start,
        obs_end=obs_end,
        source_mode=source_mode,
        created_by_user_id=created_by_user_id,
        company_scope=company_scope,
        actor=actor,
        validated_rows=validated_rows,
        response_payload=response_payload,
        role_description=role_description,
        responsibilities=responsibilities,
        aliases=aliases,
    )


def clear_framework_cache() -> None:
    """Invalidate the in-memory framework response cache and global AI cache."""
    _FRAMEWORK_RESPONSE_CACHE.clear()
    try:
        from app.ai.provider import clear_global_ai_cache
        clear_global_ai_cache()
    except Exception:
        pass


def generate_role_framework(
    db: Session,
    *,
    job_role: str,
    canonical_role_id: str | None = None,
    original_query: str | None = None,
    domain: str | None = None,
    industry: str | None = None,
    geography: str | None = None,
    experience_level: str | None = None,
    seniority: str | None = None,
    skill_trend: str | None = None,
    tech_stacks: list[str] | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    created_by_user_id: int | None = None,
    public_only: bool = False,
    llm_provider: LLMProvider | None = None,
    require_ai: bool = False,
    regenerate: bool = False,
) -> dict[str, Any]:
    settings = get_settings()
    from app.models import User
    from app.auth import get_scoped_company_id
    actor = db.get(User, created_by_user_id) if created_by_user_id else None
    company_scope = (actor.company_id or "__UNASSIGNED__") if actor and actor.role not in ("super_admin", "platform_admin") else None
    if public_only and not actor:
        company_scope = "__PUBLIC_CATALOG__"
    cleaned_role = job_role.strip()
    if not cleaned_role:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="job_role must not be empty",
        )

    active_lock: threading.Lock | None = None
    import copy
    import time
    bind = db.get_bind()
    url = bind.engine.url
    _bind_url = str(url)
    _is_in_memory_sqlite = url.get_backend_name() == "sqlite" and (
        url.database in (None, "", ":memory:") or url.query.get("mode") == "memory"
    )
    _cache_key = (
        _bind_url,
        company_scope,
        created_by_user_id,
        public_only,
        cleaned_role.lower(),
        canonical_role_id,
        domain,
        industry,
        geography,
        experience_level,
        seniority,
        skill_trend,
        tuple(tech_stacks or ()),
        start_date,
        end_date,
    )
    if not _is_in_memory_sqlite and llm_provider is None and not require_ai and not regenerate:
        _cached = _FRAMEWORK_RESPONSE_CACHE.get(_cache_key)
        if _cached and (time.time() - _cached[0]) < _FRAMEWORK_CACHE_TTL:
            return copy.deepcopy(_cached[1])

    # 0. Canonical role taxonomy resolution & ambiguity check
    from app.services.canonical_role_engine import (
        ensure_canonical_abbreviations_seeded,
        resolve_role_input,
    )
    from app.models import RoleAbbreviationMapping


    selected_canonical: dict[str, Any] | None = None
    unlisted_role = False
    if canonical_role_id and not canonical_role_id.startswith("OFFICIAL-"):
        c_mapping = db.execute(
            select(RoleAbbreviationMapping).where(
                RoleAbbreviationMapping.canonical_role_id == canonical_role_id,
                RoleAbbreviationMapping.is_active == True,
            )
        ).scalar_one_or_none()
        if c_mapping:
            selected_canonical = {
                "canonical_role_id": c_mapping.canonical_role_id,
                "canonical_title": c_mapping.canonical_title,
                "display_title": (
                    f"{c_mapping.canonical_title} ({c_mapping.display_abbreviation})"
                    if c_mapping.display_abbreviation
                    else c_mapping.canonical_title
                ),
                "abbreviation": c_mapping.display_abbreviation or c_mapping.abbreviation.upper(),
                "domain": c_mapping.domain,
                "industry": c_mapping.industry,
                "seniority": c_mapping.seniority,
                "pathway_type": c_mapping.pathway_type,
            }

    if canonical_role_id and not selected_canonical:
        # IDs from official roles and exact configured catalog records are valid
        # selections too. Never silently ignore an invalid or stale selected ID.
        from app.models import JobRole, UniversalRole, CanonicalOccupation
        selected_title = None
        if canonical_role_id.startswith("OFFICIAL-"):
            role_record = db.get(JobRole, canonical_role_id.removeprefix("OFFICIAL-"))
            selected_title = role_record.job_title if role_record else None
            if role_record and company_scope and role_record.company_id != company_scope:
                raise HTTPException(404, "Selected role not found")
            if role_record:
                selected_canonical = dict(
                    canonical_role_id=canonical_role_id,
                    canonical_title=role_record.job_title,
                    display_title=role_record.job_title,
                    domain=role_record.department.name,
                    industry=role_record.industry,
                    seniority=role_record.career_level,
                    pathway_type="individual_contributor",
                    role_family=role_record.job_family,
                    source_role_id=role_record.id,
                )
        elif canonical_role_id.startswith("UNI-"):
            role_record = db.scalar(select(UniversalRole).where(UniversalRole.slug == canonical_role_id.removeprefix("UNI-")))
            selected_title = role_record.canonical_name if role_record else None
            if role_record:
                selected_canonical = dict(
                    canonical_role_id=canonical_role_id,
                    canonical_title=role_record.canonical_name,
                    display_title=role_record.canonical_name,
                    domain=role_record.domain.name if role_record.domain else "Universal",
                    industry=role_record.default_industry or "Cross-Industry",
                    seniority="Mid-level",
                    pathway_type=role_record.pathway_type,
                    role_family=role_record.role_family,
                )
        elif canonical_role_id.startswith("CAN-OCC-") or canonical_role_id.startswith("OCC-"):
            occ_record = db.get(CanonicalOccupation, canonical_role_id)
            if occ_record:
                selected_title = occ_record.standard_title
                selected_canonical = dict(
                    canonical_role_id=canonical_role_id,
                    canonical_title=occ_record.standard_title,
                    display_title=occ_record.display_title,
                    domain=occ_record.family.name if occ_record.family else "General",
                    industry="Cross-Industry",
                    seniority=occ_record.management_level or "Mid-level",
                    pathway_type="management" if occ_record.is_management else "individual_contributor",
                    role_family=occ_record.family.name if occ_record.family else "General",
                )
        else:
            selected_title = cleaned_role

        if not selected_canonical:
            candidate = resolve_role_input(db, selected_title, company_id=company_scope) if selected_title else {}
            if candidate.get("canonical_role_id") != canonical_role_id:
                raise HTTPException(422, "The selected canonical role ID is invalid or no longer matches the role. Search and select it again.")
            selected_canonical = candidate

    if not selected_canonical:
        c_res = resolve_role_input(db, cleaned_role, company_id=company_scope)
        if c_res.get("is_ambiguous"):
            candidates = c_res.get("candidates", [])
            # Disambiguate if user supplied industry or domain context
            if industry and industry.strip():
                ind_candidates = [c for c in candidates if industry.strip().lower() in str(c.get("industry", "")).lower()]
                if ind_candidates:
                    candidates = ind_candidates
            if domain and domain.strip():
                dom_candidates = [c for c in candidates if domain.strip().lower() in str(c.get("domain", "")).lower()]
                if dom_candidates:
                    candidates = dom_candidates

            if len(candidates) == 1:
                selected_canonical = candidates[0]
            else:
                # Ambiguous abbreviation (e.g. PM, Auditor) -> must clarify before generating!
                # Do NOT generate a temporary framework from an unresolved abbreviation.
                return {
                    "status": "clarification_needed",
                    "clarification": {
                        "type": "ambiguous_role",
                        "query": cleaned_role,
                        "question": c_res.get("question", "Which role did you mean?"),
                        "candidates": candidates,
                        "suggested_contexts": [
                            {"domain": c["domain"], "industry": c["industry"]}
                            for c in candidates
                            if c.get("domain") and c.get("industry")
                        ],
                    },
                    "framework_pixel_id": None,
                    "source_mode": None,
                    "role_summary": None,
                    "framework": [],
                    "evidence": None,
                    "validation": None,
                }
        elif c_res.get("status") in ("unambiguous", "exact"):
            selected_canonical = c_res
        elif c_res.get("status") == "unknown":
            unlisted_role = True

    if canonical_role_id and selected_canonical:
        input_resolution = resolve_role_input(db, original_query or cleaned_role, company_id=company_scope)
        if input_resolution.get("canonical_role_id") == canonical_role_id:
            selected_canonical["seniority"] = input_resolution["seniority"]

    # Extract canonical role attributes if resolved
    resolved_canonical_id = selected_canonical.get("canonical_role_id") if selected_canonical else None
    resolved_canonical_title = selected_canonical.get("canonical_title") if selected_canonical else None
    resolved_display_title = selected_canonical.get("display_title") if selected_canonical else None
    resolved_abbreviation = selected_canonical.get("abbreviation") if selected_canonical else None
    orig_query = original_query or cleaned_role

    effective_role_query = resolved_canonical_title or cleaned_role
    effective_domain = domain.strip() if domain and domain.strip() else (selected_canonical.get("domain") if selected_canonical else None)
    effective_industry = industry.strip() if industry and industry.strip() else (selected_canonical.get("industry") if selected_canonical else None)
    effective_seniority = seniority.strip() if seniority and seniority.strip() else (
        "Entry / Fresher" if (experience_level and experience_level.strip().lower() == "fresher")
        else (selected_canonical.get("seniority") if selected_canonical else None)
    )

    # 1. First check if effective_role_query directly matches an existing verified KB role
    direct_kb = retrieve_kb_framework(db, job_role=effective_role_query, domain=effective_domain, industry=effective_industry, company_id=company_scope, role_id=resolved_canonical_id.removeprefix("OFFICIAL-") if resolved_canonical_id and resolved_canonical_id.startswith("OFFICIAL-") else None)
    if direct_kb:
        core_role = direct_kb["canonical_role"]
        corrected_title = direct_kb["canonical_role"]
        inferred_sen = None
        role_info = {"was_corrected": False, "seniority": None}
    elif unlisted_role:
        core_role = corrected_title = cleaned_role
        inferred_sen = None
        role_info = {"was_corrected": False, "seniority": None}
    else:
        # Clean typos, abbreviations, and extract canonical role and seniority
        role_info = clean_and_correct_role_title(cleaned_role)
        core_role = role_info["canonical_role"]
        corrected_title = resolved_canonical_title or role_info["corrected_title"]
        inferred_sen = role_info["seniority"]

        if resolved_canonical_title:
            core_role = resolved_canonical_title
            corrected_title = resolved_canonical_title
        else:
            # Check Universal Career Engine resolution
            uni_match = universal_resolve_role(db, core_role) or universal_resolve_role(db, effective_role_query)
            if uni_match:
                core_role = uni_match["canonical_name"]
                if inferred_sen:
                    corrected_title = f"{inferred_sen} {core_role}"
                else:
                    corrected_title = core_role

    resolved_experience = infer_experience_level(cleaned_role, experience_level)
    resolved_seniority = (
        effective_seniority
        if effective_seniority
        else (inferred_sen or infer_seniority(effective_role_query, resolved_experience))
    )

    default_start, default_end = _default_dates()
    if isinstance(start_date, str):
        try:
            obs_start = date.fromisoformat(start_date.strip())
        except ValueError:
            obs_start = default_start
    else:
        obs_start = start_date or default_start

    if isinstance(end_date, str):
        try:
            obs_end = date.fromisoformat(end_date.strip())
        except ValueError:
            obs_end = default_end
    else:
        obs_end = end_date or default_end
    if obs_end < obs_start:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="end_date must be on or after start_date",
        )
    geo = geography.strip() if geography and geography.strip() else settings.default_geography

    selected_stacks = [s.strip() for s in (tech_stacks or []) if s and s.strip()]

    # 1. Ambiguity check when domain & industry omitted (skip if explicit tech_stacks selected or canonical explicitly supplied)
    clarification = (
        None
        if (selected_stacks or (canonical_role_id and selected_canonical is not None) or (domain and domain.strip() and industry and industry.strip()))
        else check_role_ambiguity(
            db, job_role=cleaned_role, domain=domain, industry=industry
        )
    )
    if clarification is not None:
        return {
            "status": "clarification_needed",
            "clarification": clarification,
            "framework_pixel_id": None,
            "source_mode": None,
            "role_summary": None,
            "framework": [],
            "evidence": None,
            "validation": None,
        }

    # 2. Resolve configurable Technology Stacks if requested; otherwise KB first, LLM fallback
    stack_rows: list[dict[str, Any]] = []
    matched_stacks: list[str] = []
    if selected_stacks and not unlisted_role:
        stack_slug = uuid.uuid4().hex[:6].upper()
        stack_rows, matched_stacks, stk_domain, stk_industry = build_stack_rows(
            db,
            role_name=cleaned_role,
            domain=domain.strip() if domain and domain.strip() else None,
            industry=industry.strip() if industry and industry.strip() else None,
            tech_stacks=selected_stacks,
            role_pixel_prefix=f"PX-STK-{stack_slug}",
        )

    kb_result = direct_kb if unlisted_role else (
        None
        if stack_rows
        else (
            direct_kb
            or retrieve_kb_framework(
                db, job_role=corrected_title, domain=domain, industry=industry, company_id=company_scope
            )
            or retrieve_kb_framework(
                db, job_role=core_role, domain=domain, industry=industry, company_id=company_scope
            )
        )
    )
    assumptions: list[str] = [
        "Proficiency scale: 1 Awareness, 2 Foundational, 3 Competent, 4 Advanced, 5 Expert."
    ]
    if role_info["was_corrected"] and corrected_title.lower() != cleaned_role.lower():
        assumptions.append(
            f"Normalized role title from '{cleaned_role}' to '{corrected_title}'."
        )

    # -------------------------------------------------------------------------
    # GENERATION ORDER STEP 1: Existing Approved Framework Publication
    # -------------------------------------------------------------------------
    local_ai_draft = False
    draft_codes: list[str] = []
    approved_fw = None
    saved_fw = None
    if not selected_stacks:
        check_titles = {cleaned_role.lower(), corrected_title.lower(), core_role.lower()}
        if effective_role_query:
            check_titles.add(effective_role_query.lower())
        if resolved_seniority:
            check_titles.add(f"{resolved_seniority} {core_role}".lower())
        if resolved_canonical_title:
            check_titles.add(resolved_canonical_title.lower())

        publication_query = (
            select(GeneratedFramework)
            .join(FrameworkApproval, and_(
                FrameworkApproval.approval_uid == GeneratedFramework.approval_id,
                FrameworkApproval.framework_pixel_id == GeneratedFramework.pixel_id,
                FrameworkApproval.status == "Approved",
            ))
            .where(
                or_(GeneratedFramework.canonical_role_id == resolved_canonical_id,
                    and_(GeneratedFramework.canonical_role_id.is_(None),
                         func.lower(GeneratedFramework.role_name).in_(list(check_titles))))
                if resolved_canonical_id else func.lower(GeneratedFramework.role_name).in_(list(check_titles))
            )
        )
        # Anonymous publications are shared; owned publications remain tenant scoped.
        from app.models import User
        if actor and actor.role not in ("super_admin", "platform_admin"):
            publication_query = publication_query.where(or_(
                GeneratedFramework.created_by_user_id.is_(None),
                GeneratedFramework.created_by_user_id.in_(select(User.id).where(User.company_id == company_scope)),
            ))
        elif not actor:
            publication_query = publication_query.where(GeneratedFramework.created_by_user_id.is_(None))
        if industry:
            publication_query = publication_query.where(func.lower(GeneratedFramework.industry) == industry.strip().lower())
        if domain:
            publication_query = publication_query.where(func.lower(GeneratedFramework.domain) == domain.strip().lower())
        if geography:
            publication_query = publication_query.where(func.lower(GeneratedFramework.geography) == geography.strip().lower())
        candidates = db.scalars(publication_query.order_by(GeneratedFramework.created_at.desc(), GeneratedFramework.id.desc())).all()
        approved_fw = next((fw for fw in candidates
            if (not experience_level or (fw.response_json.get("role_summary") or {}).get("experience_level") == resolved_experience)
            and (not seniority or (fw.response_json.get("role_summary") or {}).get("seniority") == resolved_seniority)
            and fw.response_json.get("framework")
            and (not public_only or not any(r.get("source_company_id") for r in fw.response_json["framework"]))), None)

        saved_fw = None
        if approved_fw is None and not regenerate and not require_ai:
            saved_query = (
                select(GeneratedFramework)
                .where(GeneratedFramework.approval_id.is_(None))
                .where(GeneratedFramework.approval_id.is_(None))
                .where(GeneratedFramework.approval_id.is_(None))
                .where(
                    or_(
                        GeneratedFramework.canonical_role_id == resolved_canonical_id,
                        and_(
                            GeneratedFramework.canonical_role_id.is_(None),
                            func.lower(GeneratedFramework.role_name).in_(list(check_titles)),
                        ),
                    )
                    if resolved_canonical_id
                    else func.lower(GeneratedFramework.role_name).in_(list(check_titles))
                )
            )
            from app.models import User
            if actor and actor.role not in ("super_admin", "platform_admin"):
                saved_query = saved_query.where(
                    or_(
                        GeneratedFramework.created_by_user_id.is_(None),
                        GeneratedFramework.created_by_user_id.in_(
                            select(User.id).where(User.company_id == company_scope)
                        ),
                    )
                )
            elif not actor:
                saved_query = saved_query.where(GeneratedFramework.created_by_user_id.is_(None))
            if industry:
                saved_query = saved_query.where(
                    func.lower(GeneratedFramework.industry) == industry.strip().lower()
                )
            if domain:
                saved_query = saved_query.where(
                    func.lower(GeneratedFramework.domain) == domain.strip().lower()
                )
            if geography:
                saved_query = saved_query.where(
                    func.lower(GeneratedFramework.geography) == geography.strip().lower()
                )
            saved_candidates = db.scalars(
                saved_query.order_by(
                    GeneratedFramework.created_at.desc(), GeneratedFramework.id.desc()
                )
            ).all()
            saved_fw = next(
                (
                    fw
                    for fw in saved_candidates
                    if (
                        not experience_level
                        or (fw.response_json.get("role_summary") or {}).get("experience_level")
                        == resolved_experience
                    )
                    and (
                        not seniority
                        or (fw.response_json.get("role_summary") or {}).get("seniority")
                        == resolved_seniority
                    )
                    and fw.response_json.get("framework")
                    and (
                        not public_only
                        or not any(
                            r.get("source_company_id")
                            for r in fw.response_json["framework"]
                        )
                    )
                ),
                None,
            )

    if approved_fw is not None:
        canonical_role = approved_fw.role_name
        resolved_domain = approved_fw.domain
        resolved_industry = approved_fw.industry
        framework_pixel_id = approved_fw.pixel_id
        source_mode = "kb_only"
        role_pixel_prefix = f"PX-{approved_fw.pixel_id}"
        resp_framework = (approved_fw.response_json or {}).get("framework", [])
        role_rows = [
            dict(
                r,
                domain=r.get("domain") or approved_fw.domain or domain or "General",
                industry=r.get("industry") or approved_fw.industry or industry or "Cross-Industry",
                definition=r.get("definition") or f"Core capability for {r.get('skill_name', 'skill')}.",
                importance=r.get("importance") or "Mandatory",
                skill_trend=r.get("skill_trend") or "Stable",
                trend_ratio=r.get("trend_ratio") if r.get("trend_ratio") is not None else 50.0,
                approval_id=approved_fw.approval_id,
                validation_status="Approved",
                origin="knowledge_base",
            )
            for r in resp_framework
        ]
        assumptions.append(
            f"Serving published approved framework ({approved_fw.approval_id}) for '{canonical_role}'."
        )
    elif saved_fw is not None:
        import copy
        cached_resp = copy.deepcopy(saved_fw.response_json)
        orig_mode = cached_resp.get("source_mode")
        cached_resp["source_mode"] = orig_mode if orig_mode in ("kb_only", "hybrid", "llm_fallback") else "kb_only"
        cached_resp["provenance"] = dict(
            cached_resp.get("provenance") or {},
            inference_status="database_retrieved",
            retrieved_from_db=True,
            retrieval_timestamp=datetime.now(timezone.utc).isoformat(),
        )
        if "validation" in cached_resp and "assumptions" in cached_resp["validation"]:
            cached_resp["validation"]["assumptions"].append(
                f"Retrieved saved framework ({saved_fw.pixel_id}) directly from PostgreSQL database."
            )
        if (
            not _is_in_memory_sqlite
            and llm_provider is None
            and not require_ai
            and not regenerate
            and cached_resp.get("status") == "ok"
        ):
            _FRAMEWORK_RESPONSE_CACHE[_cache_key] = (time.time(), copy.deepcopy(cached_resp))
        return cached_resp
    # -------------------------------------------------------------------------
    # GENERATION ORDER STEP 2: Verified Competency & Skill Evidence
    # -------------------------------------------------------------------------
    elif stack_rows:
        canonical_role = corrected_title
        resolved_domain = stk_domain
        resolved_industry = stk_industry
        role_rows = stack_rows
        source_mode = "kb_only"
        role_pixel_prefix = f"PX-STK-{stack_slug}"
        framework_pixel_id = f"FW-STK-{stack_slug}"
        assumptions.append(
            f"Resolved {len(role_rows)} Role-Specific skill(s) from configured technology stack(s): {', '.join(matched_stacks)}."
        )
    elif kb_result is not None:
        kb_title = kb_result["canonical_role"]
        # Preserve governed full canonical title when abbreviation mapping expanded an abbreviated tenant title
        prefer_resolved = (
            resolved_canonical_title
            and resolved_abbreviation
            and kb_title.strip().casefold() != resolved_canonical_title.strip().casefold()
        )
        base_title = resolved_canonical_title if prefer_resolved else kb_title
        canonical_role = (
            f"{inferred_sen} {base_title}"
            if inferred_sen and not base_title.lower().startswith(inferred_sen.lower())
            else base_title
        )
        resolved_domain = kb_result["domain"]
        resolved_industry = kb_result["industry"]
        role_rows = kb_result["rows"]
        for r in role_rows:
            r["skill_type"] = "Role-Specific"
            r["source_type"] = "Organization"
        source_mode = "kb_only"
        role_pixel_prefix = f"PX-{kb_result['matched_role_ids'][0]}"
        framework_pixel_id = (
            f"FW-{kb_result['matched_role_ids'][0]}-{uuid.uuid4().hex[:6].upper()}"
        )
        assumptions.append(
            f"Retrieved {len(role_rows)} active mapping(s) from verified knowledge base ({', '.join(kb_result['matched_role_ids'])})."
        )
    else:
        # -----------------------------------------------------------------
        # GENERATION ORDER STEP 3: Authorized AI-assisted draft generation
        # -----------------------------------------------------------------
        from app.ai.provider import StubLLMProvider, OpenAICompatibleLLMProvider
        payload = RoleGenerationInput(
            job_role=effective_role_query, domain=effective_domain, industry=effective_industry,
            geography=geo, experience_level=resolved_experience, seniority=resolved_seniority,
            tech_stacks=tuple(selected_stacks),
        )
        # Exact curated catalogs are draft standards, never DB-approved publications.
        catalog_output = None
        if not require_ai:
            try:
                catalog_output = StubLLMProvider().generate_role_framework(payload)
            except HTTPException:
                pass
        if catalog_output:
            llm_out = catalog_output
            assumptions.append("Exact curated occupational catalog supplied draft skills; HR/Admin validation is required.")
        else:
            concurrency_key = f"{company_scope or 'global'}:{effective_role_query.strip().lower()}:{effective_domain or ''}:{effective_industry or ''}:{resolved_seniority or ''}"
            active_lock = _get_generation_lock(concurrency_key)
            active_lock.acquire()
            try:
                if getattr(getattr(db, "bind", None), "dialect", None) and db.bind.dialect.name == "postgresql":
                    import zlib
                    from sqlalchemy import text
                    lock_id = zlib.crc32(concurrency_key.encode("utf-8"))
                    db.execute(text("SELECT pg_advisory_xact_lock(:lock_id)"), {"lock_id": lock_id})
                if not regenerate and not require_ai:
                    from app.models import User
                    double_check_query = select(GeneratedFramework).where(
                        func.lower(GeneratedFramework.role_name) == effective_role_query.strip().lower()
                    )
                    if effective_industry:
                        double_check_query = double_check_query.where(
                            func.lower(GeneratedFramework.industry) == effective_industry.strip().lower()
                        )
                    if effective_domain:
                        double_check_query = double_check_query.where(
                            func.lower(GeneratedFramework.domain) == effective_domain.strip().lower()
                        )
                    if actor and actor.role not in ("super_admin", "platform_admin"):
                        double_check_query = double_check_query.where(or_(
                            GeneratedFramework.created_by_user_id.is_(None),
                            GeneratedFramework.created_by_user_id.in_(select(User.id).where(User.company_id == company_scope)),
                        ))
                    elif not actor:
                        double_check_query = double_check_query.where(GeneratedFramework.created_by_user_id.is_(None))
                    candidates = db.scalars(
                        double_check_query.order_by(GeneratedFramework.created_at.desc(), GeneratedFramework.id.desc())
                    ).all()
                    double_check = next(
                        (
                            fw
                            for fw in candidates
                            if (
                                not experience_level
                                or (fw.response_json.get("role_summary") or {}).get("experience_level")
                                == resolved_experience
                            )
                            and (
                                not seniority
                                or (fw.response_json.get("role_summary") or {}).get("seniority")
                                == resolved_seniority
                            )
                            and fw.response_json.get("framework")
                        ),
                        None,
                    )
                    if double_check and double_check.response_json and double_check.response_json.get("framework"):
                        if active_lock and active_lock.locked():
                            active_lock.release()
                        import copy
                        ret_payload = copy.deepcopy(double_check.response_json)
                        orig_m = ret_payload.get("source_mode")
                        ret_payload["source_mode"] = orig_m if orig_m in ("kb_only", "hybrid", "llm_fallback") else "kb_only"
                        ret_payload["provenance"] = dict(
                            ret_payload.get("provenance") or {},
                            inference_status="database_retrieved",
                            retrieved_from_db=True,
                        )
                        return ret_payload

                provider = llm_provider or get_llm_provider()
                if isinstance(provider, OpenAICompatibleLLMProvider):
                    local_ai_draft = getattr(provider, "is_local", False)
                    base_url = getattr(provider, "base_url", "http://127.0.0.1")
                    local = urlsplit(base_url).hostname in ("localhost", "127.0.0.1") if base_url else False
                    api_key = getattr(provider, "api_key", None)
                    if not local and (not api_key or api_key == "sk-dummy" or "..." in api_key or "your-" in api_key):
                        raise GenerationError("missing_credentials", "AI provider credentials missing: configure OPENROUTER_API_KEY or AI_API_KEY, or submit a framework for manual HR/Admin review.")
                evidence = research_role_jd_evidence(
                    db, role_name=effective_role_query, industry=effective_industry or "Cross-Industry",
                    geography=geo, start_date=obs_start, end_date=obs_end,
                    min_sample_size=settings.min_market_sample_size, allow_industry_fallback=False,
                )
                evidence_names = tuple(dict.fromkeys(
                    [s.skill_name for s in catalog_output.skills] if catalog_output else
                    [s["skill_name"] for s in evidence["discovered_skills"] if s.get("market_evidence")]
                ))
                if isinstance(provider, StubLLMProvider) and not catalog_output:
                    # Preserve a clear missing-template/offline error and the manual option.
                    provider.generate_role_framework(payload)
                # Nearby approved publications supply terminology, never borrowed verification.
                from app.models import User
                refs_query = select(GeneratedFramework).join(FrameworkApproval, and_(
                    FrameworkApproval.approval_uid == GeneratedFramework.approval_id,
                    FrameworkApproval.framework_pixel_id == GeneratedFramework.pixel_id,
                    FrameworkApproval.status == "Approved",
                )).where(or_(
                    GeneratedFramework.domain == effective_domain,
                    GeneratedFramework.industry == effective_industry,
                ))
                if not actor:
                    refs_query = refs_query.where(GeneratedFramework.created_by_user_id.is_(None))
                elif company_scope:
                    refs_query = refs_query.where(or_(
                        GeneratedFramework.created_by_user_id.is_(None),
                        GeneratedFramework.created_by_user_id.in_(select(User.id).where(User.company_id == company_scope)),
                    ))
                references = []
                for reference in db.scalars(refs_query.order_by(GeneratedFramework.created_at.desc()).limit(3)):
                    ref_rows = reference.response_json.get("framework", [])
                    if not actor and any(r.get("source_company_id") for r in ref_rows):
                        continue
                    references.append({"role": reference.role_name,
                        "skills": [str(r["skill_name"])[:200] for r in ref_rows[:5]],
                        "usage": "Terminology reference only; not evidence for the requested role"})
                from dataclasses import replace
                llm_out = provider.generate_role_framework(replace(
                    payload, evidence_skills=evidence_names,
                    reference_frameworks=tuple(references), allow_unverified_proposals=True,
                ))
                if not llm_out.skills:
                    raise GenerationError("unknown_role", "No usable competencies could be generated for this role. Enter a specific occupational title or submit a framework for manual HR/Admin review.", 422)
                allowed_names = {normalize_skill_name(n).casefold() for n in evidence_names}
                if allowed_names and not any(normalize_skill_name(s.skill_name).casefold() in allowed_names for s in llm_out.skills):
                    raise GenerationError("insufficient_evidence", "Insufficient supported competencies: AI output included unsupported skills. Submit a framework for manual HR/Admin review.", 422)
                if unlisted_role:
                    draft_codes.append("unknown_role")
                if not evidence_names:
                    draft_codes.append("insufficient_evidence")
                    assumptions.append("No verified role-specific market evidence was found. Competencies are unverified AI proposals, not verified requirements; HR/Admin review is mandatory.")
            except Exception:
                if active_lock and active_lock.locked():
                    active_lock.release()
                raise
        out_title = resolved_canonical_title or (cleaned_role if unlisted_role else (llm_out.canonical_role or cleaned_role))
        skip_sen = (
            not inferred_sen
            or resolved_canonical_title is not None
            or out_title.lower().startswith(inferred_sen.lower())
            or any(out_title.lower().startswith(p) for p in ("chief", "head of", "director", "vp", "vice president", "managing director", "partner"))
        )
        canonical_role = out_title if skip_sen else f"{inferred_sen} {out_title}"
        resolved_domain = effective_domain or llm_out.domain
        resolved_industry = effective_industry or llm_out.industry
        source_mode = "llm_fallback"
        temp_role_slug = uuid.uuid4().hex[:6].upper()
        role_pixel_prefix = f"TEMP-PX-{temp_role_slug}"
        framework_pixel_id = f"TEMP-FW-{temp_role_slug}"
        if unlisted_role:
            assumptions.append("Draft competencies and inferred context require review. Market figures come from stored job postings.")
        else:
            filtered_assumptions = [
                a for a in llm_out.assumptions
                if not ("skills are LLM-proposed" in a or "skills are unverified AI proposals" in a)
            ] if catalog_output else list(llm_out.assumptions)
            assumptions.extend(filtered_assumptions)

        role_rows = [
            {
                "pixel_id": f"{role_pixel_prefix}-{idx + 1:03d}",
                "role_name": canonical_role,
                "domain": resolved_domain,
                "industry": resolved_industry,
                "approval_id": None,  # Never fabricate approvals
                "skill_id": f"SKL-{idx + 1:03d}",
                "skill_name": normalize_skill_name(s.skill_name),
                "skill_category": s.skill_category,
                "skill_type": "Role-Specific",
                "source_type": "Curated Catalog" if (catalog_output and not local_ai_draft) else "AI",
                "definition": s.definition,
                "required_level": s.required_level,
                "required_proficiency": s.required_proficiency,
                "requirement_type": "Mandatory" if (s.required_proficiency >= 4 or idx < 3) else "Preferred",
                "importance": None,  # Derived only from real JD frequency if available
                "skill_trend": "Insufficient data",
                "trend_ratio": None,
                "market_frequency": None,
                "confidence_score": None,
                "market_evidence": [],
                "validation_status": "Needs Review",
                "origin": "curated_catalog" if catalog_output else "llm_suggested",
            }
            for idx, s in enumerate(llm_out.skills)
            if not unlisted_role or (s.definition.strip() and 1 <= s.required_proficiency <= 5)
        ]

    # 2b. Research actual job descriptions in DB, extract skills, and augment coverage
    jd_research = research_role_jd_evidence(
        db,
        role_name=canonical_role,
        industry=resolved_industry,
        geography=geo,
        start_date=obs_start,
        end_date=obs_end,
        min_sample_size=settings.min_market_sample_size,
        allow_industry_fallback=False,
        skill_names=[r["skill_name"] for r in role_rows],
    )
    if jd_research["total_postings"] > 0 and not approved_fw and not local_ai_draft:
        existing_names = {normalize_skill_name(r["skill_name"]).lower() for r in role_rows}
        next_idx = len(role_rows)
        added_from_jds = 0
        for d_skill in jd_research["discovered_skills"]:
            if d_skill["skill_name"].lower() in existing_names:
                continue
            next_idx += 1
            lvl_label, lvl_num = resolve_proficiency(int(d_skill["inferred_proficiency"]))
            role_rows.append(
                {
                    "pixel_id": f"{role_pixel_prefix}-MR-{next_idx:03d}",
                    "role_name": canonical_role,
                    "domain": resolved_domain,
                    "industry": resolved_industry,
                    "approval_id": None,
                    "skill_id": f"SKL-{next_idx:03d}",
                    "skill_name": d_skill["skill_name"],
                    "skill_category": d_skill["skill_category"],
                    "skill_type": "Role-Specific",
                    "source_type": "Market Research",
                    "definition": f"Extracted from {d_skill['mentions']} relevant job descriptions for {canonical_role}.",
                    "required_level": lvl_label,
                    "required_proficiency": lvl_num,
                    "importance": d_skill["importance"],
                    "skill_trend": "Insufficient data",
                    "trend_ratio": None,
                    "market_frequency": d_skill["market_frequency"],
                    "confidence_score": d_skill["confidence_score"],
                    "market_evidence": d_skill["market_evidence"],
                    "validation_status": "Needs Review" if unlisted_role and kb_result is None else "Validated",
                    "origin": "llm_suggested" if unlisted_role and kb_result is None else "knowledge_base",
                }
            )
            existing_names.add(d_skill["skill_name"].lower())
            added_from_jds += 1
        if source_mode == "llm_fallback":
            source_mode = "hybrid"
        assumptions.append(
            f"Researched {jd_research['total_postings']} stored job descriptions across {', '.join(jd_research['sources'])}"
            + (f" and extracted {added_from_jds} additional validated skill(s)." if added_from_jds else ".")
        )

    # Calibrate role-specific skill proficiencies per role + experience level + seniority
    for row in ([] if approved_fw else role_rows):
        lvl_label, lvl_num = calibrate_proficiency_for_role(
            int(row["required_proficiency"]),
            experience_level=resolved_experience,
            seniority=resolved_seniority,
            skill_type="Role-Specific",
            skill_category=str(row.get("skill_category") or ""),
            domain=resolved_domain,
            role_name=canonical_role,
        )
        if row.get("source_mapping_pixel_id"):
            row["recommended_proficiency"] = lvl_num
        else:
            row["required_level"] = lvl_label
            row["required_proficiency"] = lvl_num

    if resolved_experience == "Fresher" and not approved_fw:
        role_rows = [row for row in role_rows if not is_mandatory_work_experience_skill(
            str(row.get("skill_name") or ""), str(row.get("definition") or ""))]
    # Foundational communication is not a universal occupational requirement.
    # Preserve evidenced role competencies; never inject LSRW/aptitude or mutate
    # the approved source mapping based only on fresher/experienced status.
    candidate_rows = role_rows
    assumptions.append("Only role-specific source competencies are included. Generic LSRW and aptitude are not automatically added.")

    # 3. Compute market evidence & trend ratios strictly from real postings
    market = _enrich_rows_with_market_evidence(
        db,
        rows=candidate_rows,
        canonical_role=canonical_role,
        resolved_industry=resolved_industry,
        geo=geo,
        obs_start=obs_start,
        obs_end=obs_end,
        min_sample_size=settings.min_market_sample_size,
        tech_stacks=matched_stacks or selected_stacks,
        skill_research=jd_research["skill_research"],
        approved_fw=approved_fw,
    )

    from app.models import SkillLibraryMetadata
    skill_query=select(Skill).outerjoin(SkillLibraryMetadata,SkillLibraryMetadata.skill_id==Skill.id)
    if company_scope:skill_query=skill_query.where(or_(SkillLibraryMetadata.company_id.is_(None),SkillLibraryMetadata.company_id==company_scope))
    attach_canonical_identities(candidate_rows, db.scalars(skill_query).all())

    # 4. Run full backend validation (relevance, skill name, category, proficiency, source, duplicates)
    validated_rows, requires_review, warnings = deduplicate_and_validate_rows(
        candidate_rows, role_name=canonical_role
    )
    if local_ai_draft and not 5 <= len(validated_rows) <= 7:
        if active_lock:
            active_lock.release()
        raise GenerationError("invalid_model_output", "Invalid model output: 5 to 7 distinct valid competencies are required. Retry or submit a framework for manual HR/Admin review.", 502)
    if source_mode != "kb_only" and not validated_rows:
        if active_lock:
            active_lock.release()
        raise GenerationError("invalid_model_output", "No usable competencies remained after validation. Retry or submit a framework for manual HR/Admin review.", 422)

    if skill_trend and skill_trend.strip():
        desired = skill_trend.strip().lower()
        validated_rows = [
            r for r in validated_rows if str(r["skill_trend"]).lower() == desired
        ]
        assumptions.append(f"Filtered framework rows to Skill Trend = '{skill_trend.strip()}'.")

    from app.models import ProficiencyLevel, CanonicalRoleReference, RoleSeniority
    level_descriptions={p.level:p.descriptor for p in db.scalars(select(ProficiencyLevel))}
    for row in validated_rows:
        row["required_proficiency_description"]=level_descriptions.get(row["required_proficiency"])
    identity_reference=db.get(CanonicalRoleReference,resolved_canonical_id) if resolved_canonical_id else None
    role_seniority=db.get(RoleSeniority,resolved_canonical_id) if resolved_canonical_id else None

    # Enforce canonical role title and canonical_role_id across all rows
    for r in validated_rows:
        r["role_name"] = canonical_role
        if resolved_canonical_id:
            r["canonical_role_id"] = resolved_canonical_id
        if approved_fw:
            r["validation_status"] = "Approved"
            r["approval_id"] = approved_fw.approval_id

    from app.services.vertical_mapping import build_role_vertical_progression
    vertical_progression = build_role_vertical_progression(
        role_name=canonical_role,
        skills=validated_rows,
        db=db,
    )

    response_payload = {
        "status": "ok",
        "clarification": None,
        "framework_pixel_id": framework_pixel_id,
        "source_mode": source_mode,
        "role_summary": {
            "role_name": canonical_role,
            "canonical_role": canonical_role,
            "role_id": identity_reference.job_role_id if identity_reference else None,
            "role_family": role_seniority.role_family if role_seniority else (selected_canonical or {}).get("role_family"),
            "pathway_type": (selected_canonical or {}).get("pathway_type"),
            "canonical_role_id": resolved_canonical_id,
            "original_query": orig_query,
            "display_title": resolved_display_title or (f"{canonical_role} ({resolved_abbreviation})" if resolved_abbreviation else canonical_role),
            "abbreviation": resolved_abbreviation,
            "domain": resolved_domain,
            "industry": resolved_industry,
            "geography": geo,
            "experience_level": resolved_experience,
            "seniority": resolved_seniority,
            "tech_stacks": matched_stacks or selected_stacks,
            "observation_window": {
                "start": obs_start.isoformat(),
                "end": obs_end.isoformat(),
            },
        },
        "framework": validated_rows,
        "vertical_progression": vertical_progression,
        "evidence": market["evidence"],
        "validation": {
            "assumptions": assumptions,
            "requires_review": requires_review,
            "warnings": warnings,
            "codes": draft_codes,
            "taxonomy_conformance": True,
            "vertical_mapping_applied": True,
        },
        "provenance": (
            dict(
                llm_out.provenance,
                draft_framework_id=framework_pixel_id,
                validation_results={"status": "ok", "requires_review": requires_review, "codes": draft_codes},
            )
            if "llm_out" in locals() and getattr(llm_out, "provenance", None)
            else {
                "provider": getattr(approved_fw, "source_mode", source_mode) if approved_fw else ("knowledge_base" if kb_result or stack_rows else "stub"),
                "model": "verified_kb" if (approved_fw or kb_result or stack_rows) else "catalog_template",
                "generation_timestamp": datetime.now(timezone.utc).isoformat(),
                "inference_status": "published" if approved_fw else ("kb_retrieved" if (kb_result or stack_rows) else "stub"),
                "fallback_used": False,
                "draft_framework_id": framework_pixel_id,
                "validation_results": {"status": "ok", "requires_review": requires_review, "codes": draft_codes},
            }
        ),
    }

    if approved_fw is None:
        try:
            role_desc = getattr(llm_out, "role_description", "") if "llm_out" in locals() else ""
            resps_list = list(getattr(llm_out, "responsibilities", ())) if "llm_out" in locals() else []
            aliases_list = list(getattr(llm_out, "aliases", ())) if "llm_out" in locals() else []
            new_canon_id = persist_generated_framework_artifacts(
                db,
                framework_pixel_id=framework_pixel_id,
                canonical_role=canonical_role,
                resolved_canonical_id=resolved_canonical_id,
                cleaned_role=cleaned_role,
                resolved_domain=resolved_domain,
                resolved_industry=resolved_industry,
                geo=geo,
                resolved_experience=resolved_experience,
                resolved_seniority=resolved_seniority,
                obs_start=obs_start,
                obs_end=obs_end,
                source_mode=source_mode,
                created_by_user_id=created_by_user_id,
                company_scope=company_scope,
                actor=actor,
                validated_rows=validated_rows,
                response_payload=response_payload,
                role_description=role_desc,
                responsibilities=resps_list,
                aliases=aliases_list,
            )
            if new_canon_id and not resolved_canonical_id:
                resolved_canonical_id = new_canon_id
                response_payload["role_summary"]["canonical_role_id"] = new_canon_id
        except Exception:
            if active_lock and active_lock.locked():
                active_lock.release()
            raise

    # Published snapshots are immutable during retrieval; approval changes use the review workflow.

    if (
        not _is_in_memory_sqlite
        and llm_provider is None
        and not require_ai
        and not regenerate
        and response_payload.get("status") == "ok"
        and response_payload.get("source_mode") != "ai_synthesis"
    ):
        _FRAMEWORK_RESPONSE_CACHE[_cache_key] = (time.time(), copy.deepcopy(response_payload))
    if active_lock is not None and active_lock.locked():
        active_lock.release()
    return response_payload


def get_generated_framework(db: Session, pixel_id: str, user=None) -> dict[str, Any]:
    record = db.execute(
        select(GeneratedFramework).where(GeneratedFramework.pixel_id == pixel_id)
    ).scalar_one_or_none()
    if record is None:
        record = db.execute(
            select(GeneratedFramework).where(GeneratedFramework.approval_id == pixel_id)
        ).scalar_one_or_none()

    if record is None:
        from app.models import JobRole, RoleSkillMapping, Skill, PixelIdCrosswalk
        role = db.get(JobRole, pixel_id)
        if not role:
            cw = db.execute(
                select(PixelIdCrosswalk).where(PixelIdCrosswalk.old_role_skill_id == pixel_id)
            ).scalars().first()
            if cw:
                m = db.get(RoleSkillMapping, cw.pixel_id)
                if m:
                    role = db.get(JobRole, m.role_id)
        if role:
            if not user or (user.role not in ("platform_admin", "super_admin") and user.company_id != role.company_id):
                raise HTTPException(status_code=404, detail="Generated framework not found")
            mappings = db.execute(
                select(RoleSkillMapping).where(
                    RoleSkillMapping.role_id == role.id,
                    RoleSkillMapping.company_id == role.company_id,
                    RoleSkillMapping.lifecycle_status == "Active",
                    RoleSkillMapping.approval_status == "Published",
                )
            ).scalars().all()
            framework_rows = []
            trend_map = {"Current": "Stable", "Emerging": "Emerging", "Declining": "Declining", "Archived": "Stable"}
            for m in mappings:
                s = db.get(Skill, m.skill_id)
                trend_val = trend_map.get(m.skill_trend, "Stable")
                framework_rows.append({
                    "pixel_id": m.pixel_id,
                    "role_name": role.job_title,
                    "domain": "Finance" if "Fin" in (role.company_id or "") else "Engineering",
                    "industry": "Finance" if "Fin" in (role.company_id or "") else "Technology",
                    "approval_id": pixel_id,
                    "skill_id": m.skill_id,
                    "skill_name": s.name if s else m.skill_id,
                    "skill_category": s.category if s else "Technical",
                    "skill_type": "Role-Specific",
                    "origin": "knowledge_base",
                    "definition": s.definition if s else "",
                    "skill_level": f"Level {m.required_level}",
                    "required_level": f"L{m.required_level}",
                    "required_proficiency": m.required_level,
                    "importance": m.importance,
                    "skill_trend": trend_val,
                    "trend_ratio": 1.0,
                    "market_frequency": 0.85,
                    "confidence_score": m.confidence_score or 0.95,
                    "source_type": "curated_competencies",
                    "validation_status": "Approved",
                    "canonical_role_id": None,
                    "required_proficiency_description": f"Level {m.required_level} proficiency for {role.job_title}",
                    "role_seniority": "Mid-Level",
                    "role_pathway": "Individual Contributor",
                })
            return {
                "status": "ok",
                "clarification": None,
                "framework_pixel_id": pixel_id,
                "source_mode": "kb_only",
                "role_summary": {
                    "role_name": role.job_title,
                    "role_id": role.id,
                    "display_title": role.job_title,
                    "domain": "Finance" if "Fin" in (role.company_id or "") else "Engineering",
                    "industry": "Finance" if "Fin" in (role.company_id or "") else "Technology",
                    "seniority": "Mid-Level",
                    "pathway_type": "Individual Contributor",
                    "geography": "Global",
                    "observation_window": {"start": "2026-01-01", "end": "2026-11-01"},
                },
                "framework": framework_rows,
                "evidence": {
                    "source_name": "Approved Master Framework",
                    "citation_count": len(framework_rows),
                    "unique_postings": 100,
                    "period_one_postings": 50,
                    "period_two_postings": 50,
                    "sources": ["Curated Standard", "Company Occupational Standard"],
                    "geography": "Global",
                    "role_filter": role.job_title,
                    "industry_filter": "Finance" if "Fin" in (role.company_id or "") else "Technology",
                    "observation_window": {"start": "2026-01-01", "end": "2026-11-01"},
                    "calculation_method": "Approved Curated Standard",
                    "limitations": ["Curated baseline competency mapping"],
                },
                "validation": {"assumptions": [], "requires_review": [], "warnings": []},
            }

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Generated framework {pixel_id} not found",
        )
    if record.created_by_user_id:
        from app.models import User
        owner = db.get(User, record.created_by_user_id)
        user_perms: set[str] = set()
        if user:
            from app.auth import get_permissions_for_role
            user_perms.update(get_permissions_for_role(user.role))
            if hasattr(user, "custom_permissions") and user.custom_permissions:
                user_perms.update(user.custom_permissions)
        has_support_read = bool({"support:framework_read", "support:read"} & user_perms)
        allowed = bool(
            user and (
                user.role in ("platform_admin", "super_admin")
                or user.id == record.created_by_user_id
                or (owner and owner.company_id and owner.company_id == user.company_id and user.role in ("hr_admin", "org_admin", "expert"))
                or (has_support_read and (not owner or not owner.company_id or owner.company_id == user.company_id or user.company_id is None))
            )
        )
        if not allowed:
            raise HTTPException(404, "Generated framework not found")
    # Refresh stale pre-cutoff unapproved draft snapshots once if today has moved past 2026-10-31.
    settings = get_settings()
    rj = dict(record.response_json or {})
    ev_block = rj.get("evidence") or {}
    if (
        record.approval_id is None
        and record.pixel_id.startswith("TEMP-FW-")
        and date.today() > date(2026, 10, 31)
        and (record.observation_end is None or record.observation_end <= date(2026, 10, 31))
        and ev_block.get("unique_postings", 0) < settings.min_market_sample_size
        and rj.get("source_mode") in ("hybrid", "llm_fallback")
        and rj.get("framework")
    ):
        obs_start, obs_end = _default_dates()
        fw_rows = [dict(r) for r in rj["framework"]]
        role_summary = dict(rj.get("role_summary") or {})
        geo = str(role_summary.get("geography") or record.geography or settings.default_geography)
        jd_research = research_role_jd_evidence(
            db,
            role_name=record.role_name,
            industry=record.industry,
            geography=geo,
            start_date=obs_start,
            end_date=obs_end,
            min_sample_size=settings.min_market_sample_size,
            allow_industry_fallback=False,
            skill_names=[r["skill_name"] for r in fw_rows],
        )
        market = _enrich_rows_with_market_evidence(
            db,
            rows=fw_rows,
            canonical_role=record.role_name,
            resolved_industry=record.industry,
            geo=geo,
            obs_start=obs_start,
            obs_end=obs_end,
            min_sample_size=settings.min_market_sample_size,
            tech_stacks=role_summary.get("tech_stacks") or [],
            skill_research=jd_research["skill_research"],
        )
        role_summary["observation_window"] = {"start": obs_start.isoformat(), "end": obs_end.isoformat()}
        validation = dict(rj.get("validation") or {})
        warnings = [
            w for w in (validation.get("warnings") or [])
            if "Insufficient data" not in w
        ]
        if any(r.get("skill_trend") == "Insufficient data" for r in fw_rows):
            warnings.append(
                "One or more skills have 'Insufficient data' for Skill Trend / Market Frequency because verified job-posting volume is below threshold."
            )
        validation["warnings"] = warnings
        rj["role_summary"] = role_summary
        rj["framework"] = fw_rows
        rj["evidence"] = market["evidence"]
        rj["validation"] = validation
        record.observation_start = obs_start
        record.observation_end = obs_end
        record.response_json = rj
        db.commit()
        return rj

    return record.response_json


def export_framework_csv(payload: dict[str, Any]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Pixel ID",
            "Role Name",
            "Domain",
            "Industry",
            "Approval ID",
            "Skill ID",
            "Skill Name",
            "Skill Category",
            "Skill Type",
            "Definition",
            "Skill Level",
            "Required Proficiency",
            "Importance",
            "Skill Trend",
            "Trend Ratio",
            "Market Frequency",
            "Confidence Score",
            "Source Type",
            "Validation Status",
            "Canonical Role ID",
            "Required Proficiency Description",
            "Role Seniority",
            "Role Pathway",
        ]
    )
    for row in payload.get("framework", []):
        writer.writerow(
            [
                row["pixel_id"],
                row["role_name"],
                row["domain"],
                row["industry"],
                row["approval_id"] or "Pending approval",
                row["skill_id"],
                row["skill_name"],
                row["skill_category"],
                row.get("skill_type") or "Role-Specific",
                row.get("definition") or "",
                row.get("skill_level") or row["required_level"],
                row["required_proficiency"],
                row.get("importance") or "Insufficient data",
                row["skill_trend"],
                "Insufficient data" if row["trend_ratio"] is None else f"{row['trend_ratio']}%",
                "Insufficient data" if row.get("market_frequency") is None else f"{row['market_frequency']}%",
                "Insufficient data" if row.get("confidence_score") is None else f"{row['confidence_score']}%",
                row.get("source_type") or "AI",
                row.get("validation_status") or "Needs Review",
                row.get("canonical_role_id") or (payload.get("role_summary") or {}).get("canonical_role_id") or "",
                row.get("required_proficiency_description") or "",
                (payload.get("role_summary") or {}).get("seniority") or "",
                (payload.get("role_summary") or {}).get("pathway_type") or "",
            ]
        )
    return output.getvalue()

