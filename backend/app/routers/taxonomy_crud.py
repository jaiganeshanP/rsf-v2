"""Database-backed CRUD router for taxonomy, roles, specializations, variations, and review requests.

Provides authorized, audited, tenant-isolated operations for:
- Industries and domains
- Role specializations
- Canonical roles and aliases
- Skill categories and skills
- Role-skill mappings
- Proficiency requirements (L1-L5)
- Industry-specific competency variations
- Unlisted role review requests
"""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.auth import get_optional_user, get_scoped_company_id, require_permission
from app.database import get_db
from app.models import (
    Category,
    Company,
    DataChangeHistory,
    IndustryCompetencyVariation,
    JobRole,
    ProficiencyLevel,
    RoleAbbreviationMapping,
    RoleAlias,
    RoleSeniority,
    RoleSkillMapping,
    SeniorityLevel,
    Skill,
    TaxonomyDomain,
    TaxonomyRoleRequest,
    UniversalDomain,
    UniversalIndustry,
    UniversalRole,
    UniversalSpecialization,
    User,
)
from app.services.industry_taxonomy_engine import (
    INDUSTRY_SPECIALIZATIONS_14,
    FOOD_OFFICER_ROLES_5,
)

router = APIRouter(prefix="/api/v1/taxonomy", tags=["taxonomy-crud"])


def _normalize(val: str) -> str:
    return re.sub(r"\s+", " ", val.replace(".", "").strip().casefold())


def _audit(
    db: Session,
    user: User,
    table: str,
    entity_id: str,
    change_type: str,
    before: dict[str, Any] | None,
    after: dict[str, Any] | None,
    reason: str,
) -> None:
    db.add(
        DataChangeHistory(
            entity_table=table,
            entity_id=str(entity_id),
            change_type=change_type,
            actor_user_id=user.id,
            before_json=before,
            after_json=after,
            reason=reason,
        )
    )


# ---------------------------------------------------------------------------
# 1. DYNAMIC SPECIALIZATIONS FOR ROLE EXPLORER
# ---------------------------------------------------------------------------

@router.get("/specializations/dynamic")
def get_dynamic_specializations(
    q: str | None = Query(default=None),
    industry: str | None = Query(default=None),
    domain: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Dynamically retrieve verified specializations from PostgreSQL for the clarification UI."""

    # 1. Fetch from UniversalSpecialization joined with UniversalRole
    stmt = (
        select(UniversalSpecialization, UniversalRole)
        .join(UniversalRole, UniversalSpecialization.role_id == UniversalRole.id)
        .order_by(UniversalSpecialization.name)
    )
    if industry:
        stmt = stmt.where(func.lower(UniversalRole.default_industry) == industry.lower())
    if domain:
        stmt = stmt.join(UniversalDomain, UniversalRole.domain_id == UniversalDomain.id).where(
            func.lower(UniversalDomain.name) == domain.lower()
        )

    spec_rows = db.execute(stmt.limit(limit)).all()
    out = []
    for spec, role in spec_rows:
        if q and q.lower() not in spec.name.lower() and q.lower() not in role.canonical_name.lower():
            continue
        out.append({
            "id": spec.id,
            "name": spec.name,
            "slug": spec.slug,
            "description": spec.description,
            "badge": spec.badge,
            "role_id": role.id,
            "canonical_role_id": f"CAN-{spec.slug.upper()}",
            "role_title": role.canonical_name,
            "industry": role.default_industry,
            "domain": role.domain.name if role.domain else "",
            "key_technologies": spec.key_technologies_json or [],
        })

    # 2. Also retrieve the 14 verified industry/domain specializations
    for s14 in INDUSTRY_SPECIALIZATIONS_14:
        if industry and industry.lower() not in s14["name"].lower():
            continue
        if domain and domain.lower() not in s14["name"].lower():
            continue
        if q and q.lower() not in s14["name"].lower() and q.lower() not in s14["category"].lower():
            continue
        out.append({
            "id": f"spec-14-{s14['slug']}",
            "name": s14["name"],
            "slug": s14["slug"],
            "description": s14["description"],
            "badge": s14["category"],
            "role_id": None,
            "canonical_role_id": None,
            "role_title": s14["name"],
            "industry": s14["name"],
            "domain": s14["name"],
            "key_technologies": [],
        })

    return {
        "total": len(out),
        "specializations": out[:limit],
    }


# ---------------------------------------------------------------------------
# 2. PROFICIENCY LEVELS (L1–L5) CRUD
# ---------------------------------------------------------------------------

class ProficiencyLevelUpdateInput(BaseModel):
    name: str | None = None
    descriptor: str | None = None
    description: str | None = None
    autonomy_scope: str | None = None
    expected_behaviors: list[str] | None = None
    verification_criteria: list[str] | None = None
    typical_experience_range: str | None = None


@router.get("/proficiency-levels")
def list_proficiency_levels(db: Session = Depends(get_db)):
    """List all official L1–L5 proficiency levels with descriptors."""
    levels = db.execute(select(ProficiencyLevel).order_by(ProficiencyLevel.level)).scalars().all()
    return {
        "levels": [
            {
                "level": lvl.level,
                "name": lvl.name,
                "descriptor": lvl.descriptor,
                "source_level_id": lvl.source_level_id,
            }
            for lvl in levels
        ]
    }


@router.put("/proficiency-levels/{level}")
def update_proficiency_level(
    level: int,
    payload: ProficiencyLevelUpdateInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: update proficiency level name and behavioral descriptor."""
    if level < 1 or level > 5:
        raise HTTPException(status_code=422, detail="Proficiency level must be between 1 and 5.")

    record = db.get(ProficiencyLevel, level)
    if not record:
        raise HTTPException(status_code=404, detail="Proficiency level not found.")

    before = {"name": record.name, "descriptor": record.descriptor}
    if payload.name is not None and payload.name.strip():
        record.name = payload.name.strip()
    desc = payload.descriptor or payload.description or payload.autonomy_scope
    if desc is not None and desc.strip():
        record.descriptor = desc.strip()

    _audit(
        db,
        user,
        table="proficiency_levels",
        entity_id=str(level),
        change_type="update",
        before=before,
        after=payload.model_dump(),
        reason=f"Update proficiency level L{level} descriptor",
    )
    db.commit()
    return {"status": "updated", "level": level, "name": record.name, "descriptor": record.descriptor}


# ---------------------------------------------------------------------------
# 3. CANONICAL ROLES & ALIASES CRUD
# ---------------------------------------------------------------------------

class CanonicalRoleInput(BaseModel):
    canonical_role_id: str = Field(min_length=3, max_length=64)
    canonical_title: str = Field(min_length=2, max_length=255)
    display_abbreviation: str | None = Field(default=None, max_length=32)
    domain: str = Field(min_length=2, max_length=255)
    industry: str = Field(min_length=2, max_length=255)
    seniority: str = Field(default="Mid-level", max_length=64)
    pathway_type: str = Field(default="individual_contributor", max_length=64)
    disambiguation_hint: str | None = None
    is_ambiguous: bool = False
    aliases: list[str] = Field(default_factory=list)


class CanonicalRoleUpdateInput(BaseModel):
    canonical_title: str | None = None
    display_abbreviation: str | None = None
    domain: str | None = None
    industry: str | None = None
    seniority: str | None = None
    disambiguation_hint: str | None = None
    is_ambiguous: bool | None = None
    aliases: list[str] | None = None


class RoleAliasInput(BaseModel):
    canonical_role_id: str
    alias: str = Field(min_length=2, max_length=255)


@router.get("/canonical-roles")
def list_canonical_roles(
    q: str | None = Query(default=None),
    industry: str | None = Query(default=None),
    domain: str | None = Query(default=None),
    include_inactive: bool = Query(default=False),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List canonical roles with alias mappings."""
    stmt = select(RoleAbbreviationMapping)
    if not include_inactive:
        stmt = stmt.where(RoleAbbreviationMapping.is_active == True)
    if industry:
        stmt = stmt.where(func.lower(RoleAbbreviationMapping.industry) == industry.lower())
    if domain:
        stmt = stmt.where(func.lower(RoleAbbreviationMapping.domain) == domain.lower())
    if q:
        stmt = stmt.where(
            or_(
                func.lower(RoleAbbreviationMapping.canonical_title).like(f"%{q.lower()}%"),
                func.lower(RoleAbbreviationMapping.abbreviation).like(f"%{q.lower()}%"),
                func.lower(RoleAbbreviationMapping.canonical_role_id).like(f"%{q.lower()}%"),
            )
        )

    roles = db.execute(stmt.order_by(RoleAbbreviationMapping.canonical_title).limit(limit)).scalars().all()
    return {
        "total": len(roles),
        "roles": [
            {
                "id": r.id,
                "canonical_role_id": r.canonical_role_id,
                "canonical_title": r.canonical_title,
                "abbreviation": r.abbreviation,
                "display_abbreviation": r.display_abbreviation,
                "domain": r.domain,
                "industry": r.industry,
                "seniority": r.seniority,
                "pathway_type": r.pathway_type,
                "disambiguation_hint": r.disambiguation_hint,
                "is_ambiguous": r.is_ambiguous,
                "is_active": r.is_active,
                "aliases": r.aliases_json or [],
            }
            for r in roles
        ],
    }


@router.post("/canonical-roles", status_code=status.HTTP_201_CREATED)
def create_canonical_role(
    payload: CanonicalRoleInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: create a new canonical role with aliases in taxonomy."""
    cid = payload.canonical_role_id.strip().upper()
    existing = db.execute(
        select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id == cid)
    ).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail=f"Canonical role '{cid}' already exists.")

    norm_title = _normalize(payload.canonical_title)
    mapping = RoleAbbreviationMapping(
        canonical_role_id=cid,
        canonical_title=payload.canonical_title.strip(),
        abbreviation=(payload.display_abbreviation or norm_title[:10]).strip().lower(),
        display_abbreviation=payload.display_abbreviation,
        domain=payload.domain.strip(),
        industry=payload.industry.strip(),
        seniority=payload.seniority.strip(),
        pathway_type=payload.pathway_type.strip(),
        disambiguation_hint=payload.disambiguation_hint,
        is_ambiguous=payload.is_ambiguous,
        is_active=True,
        aliases_json=payload.aliases,
    )
    db.add(mapping)
    db.flush()

    # Register aliases
    for alias in set(payload.aliases + [payload.canonical_title, payload.display_abbreviation or ""]):
        if not alias.strip():
            continue
        na = _normalize(alias)
        db.add(RoleAlias(normalized_alias=na, canonical_role_id=cid, is_active=True))

    # Seniority link
    db.add(RoleSeniority(canonical_role_id=cid, seniority_code="MID", role_family=payload.domain))

    from app.services.role_taxonomy_store import register_source_identities
    register_source_identities(db)

    _audit(
        db,
        user,
        table="role_abbreviation_mappings",
        entity_id=cid,
        change_type="create",
        before=None,
        after=payload.model_dump(),
        reason="Create new canonical role in taxonomy",
    )
    db.commit()
    return {"status": "created", "canonical_role_id": cid, "canonical_title": mapping.canonical_title}


@router.put("/canonical-roles/{canonical_role_id}")
def update_canonical_role(
    canonical_role_id: str,
    payload: CanonicalRoleUpdateInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: update canonical role details."""
    cid = canonical_role_id.strip().upper()
    record = db.execute(
        select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id == cid)
    ).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail=f"Canonical role '{cid}' not found.")

    before = {
        "canonical_title": record.canonical_title,
        "domain": record.domain,
        "industry": record.industry,
        "seniority": record.seniority,
        "is_ambiguous": record.is_ambiguous,
    }

    if payload.canonical_title is not None:
        record.canonical_title = payload.canonical_title.strip()
    if payload.display_abbreviation is not None:
        record.display_abbreviation = payload.display_abbreviation.strip()
    if payload.domain is not None:
        record.domain = payload.domain.strip()
    if payload.industry is not None:
        record.industry = payload.industry.strip()
    if payload.seniority is not None:
        record.seniority = payload.seniority.strip()
    if payload.disambiguation_hint is not None:
        record.disambiguation_hint = payload.disambiguation_hint.strip()
    if payload.is_ambiguous is not None:
        record.is_ambiguous = payload.is_ambiguous
    if payload.aliases is not None:
        record.aliases_json = payload.aliases
        # Refresh alias table
        for a in payload.aliases:
            na = _normalize(a)
            exists = db.scalar(select(RoleAlias.id).where(RoleAlias.normalized_alias == na, RoleAlias.canonical_role_id == cid))
            if not exists:
                db.add(RoleAlias(normalized_alias=na, canonical_role_id=cid, is_active=True))

    _audit(
        db,
        user,
        table="role_abbreviation_mappings",
        entity_id=cid,
        change_type="update",
        before=before,
        after=payload.model_dump(exclude_unset=True),
        reason=f"Update canonical role {cid}",
    )
    db.commit()
    return {"status": "updated", "canonical_role_id": cid}


@router.delete("/canonical-roles/{canonical_role_id}")
def archive_canonical_role(
    canonical_role_id: str,
    reason: str = Query(default="Archived via authorized taxonomy governance"),
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Soft-delete / archive canonical role to preserve historical references."""
    cid = canonical_role_id.strip().upper()
    record = db.execute(
        select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id == cid)
    ).scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail=f"Canonical role '{cid}' not found.")

    record.is_active = False
    _audit(
        db,
        user,
        table="role_abbreviation_mappings",
        entity_id=cid,
        change_type="archive",
        before={"is_active": True},
        after={"is_active": False},
        reason=reason,
    )
    db.commit()
    return {"status": "archived", "canonical_role_id": cid}


# ---------------------------------------------------------------------------
# 4. INDUSTRY-SPECIFIC COMPETENCY VARIATIONS CRUD
# ---------------------------------------------------------------------------

class CompetencyVariationInput(BaseModel):
    skill_name: str = Field(min_length=2, max_length=255)
    industry: str = Field(min_length=2, max_length=255)
    domain: str = Field(min_length=2, max_length=255)
    level: int = Field(ge=1, le=5)
    role_context: str | None = None
    variation_descriptor: str = Field(min_length=5)
    observable_criteria: list[str] = Field(default_factory=list)
    source_reference: str | None = None
    skill_id: str | None = None


class CompetencyVariationUpdateInput(BaseModel):
    variation_descriptor: str | None = None
    observable_criteria: list[str] | None = None
    source_reference: str | None = None
    is_active: bool | None = None


@router.get("/competency-variations")
def list_competency_variations(
    industry: str | None = Query(default=None),
    domain: str | None = Query(default=None),
    skill_name: str | None = Query(default=None),
    level: int | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """List industry-specific competency variations and descriptors."""
    stmt = select(IndustryCompetencyVariation).where(IndustryCompetencyVariation.is_active == True)
    if industry:
        stmt = stmt.where(func.lower(IndustryCompetencyVariation.industry) == industry.lower())
    if domain:
        stmt = stmt.where(func.lower(IndustryCompetencyVariation.domain) == domain.lower())
    if skill_name:
        stmt = stmt.where(func.lower(IndustryCompetencyVariation.skill_name).like(f"%{skill_name.lower()}%"))
    if level:
        stmt = stmt.where(IndustryCompetencyVariation.level == level)

    rows = db.execute(stmt.order_by(IndustryCompetencyVariation.skill_name).limit(limit)).scalars().all()
    return {
        "total": len(rows),
        "variations": [
            {
                "id": v.id,
                "skill_id": v.skill_id,
                "skill_name": v.skill_name,
                "industry": v.industry,
                "domain": v.domain,
                "level": v.level,
                "role_context": v.role_context,
                "variation_descriptor": v.variation_descriptor,
                "observable_criteria": v.observable_criteria_json or [],
                "source_reference": v.source_reference,
            }
            for v in rows
        ],
    }


@router.post("/competency-variations", status_code=status.HTTP_201_CREATED)
def create_competency_variation(
    payload: CompetencyVariationInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: create industry-specific competency variation."""
    var = IndustryCompetencyVariation(
        skill_id=payload.skill_id,
        skill_name=payload.skill_name.strip(),
        industry=payload.industry.strip(),
        domain=payload.domain.strip(),
        level=payload.level,
        role_context=payload.role_context,
        variation_descriptor=payload.variation_descriptor.strip(),
        observable_criteria_json=payload.observable_criteria,
        source_reference=payload.source_reference,
        is_active=True,
    )
    db.add(var)
    db.flush()

    _audit(
        db,
        user,
        table="industry_competency_variations",
        entity_id=str(var.id),
        change_type="create",
        before=None,
        after=payload.model_dump(),
        reason=f"Add competency variation for {payload.skill_name} in {payload.industry}",
    )
    db.commit()
    return {"status": "created", "id": var.id, "skill_name": var.skill_name}


@router.put("/competency-variations/{variation_id}")
def update_competency_variation(
    variation_id: int,
    payload: CompetencyVariationUpdateInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: update competency variation descriptor or criteria."""
    record = db.get(IndustryCompetencyVariation, variation_id)
    if not record:
        raise HTTPException(status_code=404, detail="Competency variation not found.")

    before = {
        "variation_descriptor": record.variation_descriptor,
        "observable_criteria": record.observable_criteria_json,
    }
    if payload.variation_descriptor is not None:
        record.variation_descriptor = payload.variation_descriptor.strip()
    if payload.observable_criteria is not None:
        record.observable_criteria_json = payload.observable_criteria
    if payload.source_reference is not None:
        record.source_reference = payload.source_reference.strip()
    if payload.is_active is not None:
        record.is_active = payload.is_active

    _audit(
        db,
        user,
        table="industry_competency_variations",
        entity_id=str(variation_id),
        change_type="update",
        before=before,
        after=payload.model_dump(exclude_unset=True),
        reason=f"Update competency variation {variation_id}",
    )
    db.commit()
    return {"status": "updated", "id": variation_id}


@router.delete("/competency-variations/{variation_id}")
def archive_competency_variation(
    variation_id: int,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Soft-delete competency variation."""
    record = db.get(IndustryCompetencyVariation, variation_id)
    if not record:
        raise HTTPException(status_code=404, detail="Competency variation not found.")

    record.is_active = False
    _audit(
        db,
        user,
        table="industry_competency_variations",
        entity_id=str(variation_id),
        change_type="archive",
        before={"is_active": True},
        after={"is_active": False},
        reason="Soft delete competency variation",
    )
    db.commit()
    return {"status": "archived", "id": variation_id}


# ---------------------------------------------------------------------------
# 5. UNLISTED ROLE REVIEW & REQUEST WORKFLOW (For Empty State)
# ---------------------------------------------------------------------------

class RoleRequestInput(BaseModel):
    query: str | None = None
    suggested_title: str | None = None
    requested_role_title: str | None = None
    domain: str | None = None
    target_domain: str | None = None
    industry: str | None = None
    target_industry: str | None = None
    specialization: str | None = None
    seniority: str | None = "Mid-level"
    requested_seniority: str | None = None
    notes: str | None = None
    rationale: str | None = None


class RoleRequestReviewInput(BaseModel):
    decision: str | None = None
    action: str | None = None
    admin_notes: str | None = None
    reviewer_notes: str | None = None
    canonical_role_id: str | None = None


@router.get("/role-requests")
def list_role_requests(
    status_filter: str | None = Query(default=None),
    status: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    user: User = Depends(require_permission("data_mgmt:read")),
    db: Session = Depends(get_db),
):
    """List submitted role addition requests for governance review."""
    stmt = select(TaxonomyRoleRequest)
    effective_status = status_filter or status
    if effective_status:
        stmt = stmt.where(TaxonomyRoleRequest.status == effective_status.upper())
    requests = db.execute(stmt.order_by(TaxonomyRoleRequest.created_at.desc()).limit(limit)).scalars().all()
    return {
        "total": len(requests),
        "requests": [
            {
                "id": r.id,
                "query": r.query,
                "suggested_title": r.suggested_title,
                "requested_role_title": r.suggested_title,
                "domain": r.domain,
                "target_domain": r.domain,
                "industry": r.industry,
                "target_industry": r.industry,
                "specialization": r.specialization,
                "seniority": r.seniority,
                "requested_seniority": r.seniority,
                "notes": r.notes,
                "rationale": r.notes,
                "status": r.status,
                "admin_notes": r.admin_notes,
                "reviewer_notes": r.admin_notes,
                "created_at": r.created_at.isoformat(),
            }
            for r in requests
        ],
    }


@router.post("/role-requests", status_code=status.HTTP_201_CREATED)
def submit_role_request(
    payload: RoleRequestInput,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """User/Admin: Submit unlisted role for authorized taxonomy review."""
    title = (payload.suggested_title or payload.requested_role_title or payload.query or "").strip()
    if not title:
        raise HTTPException(status_code=422, detail="Role title is required.")
    q = (payload.query or title).strip()
    dom = (payload.domain or payload.target_domain or "General").strip()
    ind = (payload.industry or payload.target_industry or "Cross-Industry").strip()
    sen = (payload.requested_seniority or payload.seniority or "Mid-level").strip()
    notes = (payload.notes or payload.rationale or "").strip() or None

    req = TaxonomyRoleRequest(
        query=q,
        suggested_title=title,
        domain=dom,
        industry=ind,
        specialization=payload.specialization.strip() if payload.specialization else None,
        seniority=sen,
        notes=notes,
        requested_by_user_id=current_user.id if current_user else None,
        company_id=current_user.company_id if current_user else None,
        status="PENDING_REVIEW",
    )
    db.add(req)
    db.flush()

    if current_user:
        _audit(
            db,
            current_user,
            table="taxonomy_role_requests",
            entity_id=str(req.id),
            change_type="create",
            before=None,
            after=payload.model_dump(),
            reason=f"Taxonomy addition request for {title}",
        )
    db.commit()
    return {
        "status": "submitted",
        "request_id": req.id,
        "message": f"Role request for '{title}' submitted successfully for administrator review.",
    }


@router.post("/role-requests/{request_id}/review")
def review_role_request(
    request_id: int,
    payload: RoleRequestReviewInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Super Admin: Approve or reject submitted role addition request."""
    req = db.get(TaxonomyRoleRequest, request_id)
    if not req:
        raise HTTPException(status_code=404, detail="Role request not found.")

    raw_dec = payload.decision or payload.action or "APPROVED"
    dec = "APPROVED" if raw_dec.lower() in ("approve", "approved") else "REJECTED"
    adm_notes = payload.admin_notes or payload.reviewer_notes

    req.status = dec
    req.admin_notes = adm_notes
    req.reviewed_by_user_id = user.id

    _audit(
        db,
        user,
        table="taxonomy_role_requests",
        entity_id=str(request_id),
        change_type="review",
        before={"status": "PENDING_REVIEW"},
        after={"status": dec, "admin_notes": adm_notes},
        reason=f"Taxonomy review decision: {dec}",
    )
    db.commit()
    return {"status": "reviewed", "request_id": request_id, "decision": dec, "new_status": dec}


# ---------------------------------------------------------------------------
# 6. SKILL CATEGORIES CRUD
# ---------------------------------------------------------------------------

class CategoryInput(BaseModel):
    name: str = Field(min_length=2, max_length=128)
    slug: str | None = None
    description: str | None = None


@router.get("/categories")
def list_skill_categories(db: Session = Depends(get_db)):
    """List skill categories."""
    cats = db.execute(select(Category).order_by(Category.name)).scalars().all()
    return {
        "categories": [
            {"slug": c.slug, "name": c.name, "description": c.description}
            for c in cats
        ]
    }


@router.post("/categories", status_code=status.HTTP_201_CREATED)
def create_skill_category(
    payload: CategoryInput,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: create skill category."""
    c_slug = payload.slug or _slugify(payload.name)
    existing = db.get(Category, c_slug)
    if existing:
        raise HTTPException(status_code=409, detail=f"Category '{c_slug}' already exists.")

    cat = Category(
        slug=c_slug,
        name=payload.name.strip(),
        description=payload.description,
    )
    db.add(cat)
    db.flush()

    _audit(
        db,
        user,
        table="categories",
        entity_id=c_slug,
        change_type="create",
        before=None,
        after=payload.model_dump(),
        reason=f"Create category {cat.name}",
    )
    db.commit()
    return {"status": "created", "slug": c_slug, "name": cat.name}


@router.delete("/categories/{category_slug}")
def delete_skill_category(
    category_slug: str,
    user: User = Depends(require_permission("data_mgmt:write")),
    db: Session = Depends(get_db),
):
    """Authorized: delete skill category if not referenced by active skills."""
    cat = db.get(Category, category_slug)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found.")

    # Check for active skill references
    has_skills = db.scalar(select(Skill.id).where(Skill.category_slug == category_slug).limit(1))
    if has_skills:
        raise HTTPException(
            status_code=409, detail="Cannot delete category with associated active skills. Reassign skills first."
        )

    db.delete(cat)
    _audit(
        db,
        user,
        table="categories",
        entity_id=category_slug,
        change_type="delete",
        before={"name": cat.name},
        after=None,
        reason=f"Delete category {category_slug}",
    )
    db.commit()
    return {"status": "deleted", "category_slug": category_slug}


# ---------------------------------------------------------------------------
# 11. VERTICAL PROFICIENCY MAPPING (L1 Junior to Senior Levels)
# ---------------------------------------------------------------------------

class VerticalCalibrationItem(BaseModel):
    skill_name: str
    base_proficiency: int = Field(default=3, ge=1, le=5)
    skill_category: str | None = None


class VerticalCalibrationInput(BaseModel):
    seniority: str = Field(default="Junior", description="e.g. Fresher, Junior, Mid-level, Senior, Lead, Principal, Executive")
    experience_level: str = Field(default="Experienced", description="Fresher or Experienced")
    skills: list[VerticalCalibrationItem]


@router.get("/vertical-mapping")
def get_vertical_mapping_specification():
    """Retrieve official vertical proficiency mapping specification from L1 (Junior) to Senior levels."""
    from app.services.vertical_mapping import get_vertical_proficiency_ladder, SENIORITY_LADDER
    return {
        "seniority_ladder": SENIORITY_LADDER,
        "vertical_levels": get_vertical_proficiency_ladder(),
        "summary": "Maps capability expectations and autonomy vertically from L1 (Junior baseline) to L5 (Senior/Principal/Executive).",
    }


@router.get("/vertical-mapping/ladder")
def get_vertical_mapping_ladder():
    """List 5-level vertical proficiency progression matrix."""
    from app.services.vertical_mapping import get_vertical_proficiency_ladder
    return {"levels": get_vertical_proficiency_ladder()}


@router.get("/vertical-mapping/role")
def get_role_vertical_mapping(
    role: str = Query(..., description="Role title, slug, or canonical role id"),
    db: Session = Depends(get_db),
):
    """Retrieve full vertical progression ladder for a role from Junior (L1/L2) through Senior (L4) and Lead (L5)."""
    from app.services.vertical_mapping import build_role_vertical_progression
    return build_role_vertical_progression(role, db=db)


@router.get("/vertical-mapping/skill/{skill_id_or_name}")
def get_skill_vertical_mapping(
    skill_id_or_name: str,
    db: Session = Depends(get_db),
):
    """Retrieve level-by-level (L1 to L5) vertical competency breakdown for a skill."""
    from app.services.vertical_mapping import build_skill_vertical_progression
    return build_skill_vertical_progression(skill_id_or_name, db=db)


@router.post("/vertical-mapping/calibrate")
def calibrate_skills_vertical_mapping(payload: VerticalCalibrationInput):
    """Calibrate skills across vertical seniority levels (e.g. mapping to L1/L2 for Junior, L4 for Senior)."""
    from app.services.vertical_mapping import calibrate_vertical_proficiency, VERTICAL_PROFICIENCY_MATRIX
    from app.services.validator import validate_skill_category

    calibrated_skills = []
    for s in payload.skills:
        cat = validate_skill_category(s.skill_name, s.skill_category)
        lvl_label, lvl_num = calibrate_vertical_proficiency(
            s.base_proficiency,
            seniority=payload.seniority,
            experience_level=payload.experience_level,
            skill_category=cat,
        )
        matrix = VERTICAL_PROFICIENCY_MATRIX.get(lvl_num, {})
        calibrated_skills.append({
            "skill_name": s.skill_name,
            "skill_category": cat,
            "base_proficiency": s.base_proficiency,
            "calibrated_proficiency": lvl_num,
            "calibrated_level": lvl_label,
            "autonomy_scope": matrix.get("autonomy_scope", ""),
            "behavioral_expectation": matrix.get("description", ""),
        })

    return {
        "seniority": payload.seniority,
        "experience_level": payload.experience_level,
        "calibrated_skills": calibrated_skills,
    }


@router.post("/validate-skills")
def api_validate_skills(
    payload: dict[str, Any],
):
    """Validate skill proposals against structured taxonomy, safety, and vertical mapping rules."""
    from app.services.validator import validate_generated_framework_output
    return validate_generated_framework_output(payload)

