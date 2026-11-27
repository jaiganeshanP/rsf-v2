"""Universal Career Intelligence, Skill Taxonomy & Progression Router."""

from __future__ import annotations

from typing import Any
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import select, func, or_, and_
from sqlalchemy.orm import Session

from app.database import get_db
import uuid
from app.models import (
    UniversalIndustry,
    UniversalDomain,
    UniversalRole,
    UniversalSpecialization,
    UniversalSkill,
    UniversalCareerLevel,
    UniversalLearningStage,
    OccupationalSector,
    OccupationalIndustry,
    BusinessFunction,
    OccupationFamily,
    CanonicalOccupation,
    OccupationIndustryCrosswalk,
    UniversalTitlePattern,
    ContextualAbbreviationMatrix,
    UniversalProgressionPath,
    TaxonomyReviewQueue,
    DataChangeHistory,
    User,
)
from app.auth import get_optional_user, require_permission
from app.services.universal_title_disentangler import disentangle_job_title
from app.services.universal_occupation_seeder import seed_universal_occupations
from app.services.universal_career_engine import (
    ensure_universal_career_engine_seeded,
    universal_search_roles,
    universal_resolve_role,
    get_role_career_progression,
    get_role_learning_roadmap,
    calculate_universal_skill_gap,
    export_universal_taxonomy_csv,
    preview_universal_taxonomy_import,
    commit_universal_taxonomy_import,
)

router = APIRouter(prefix="/universal", tags=["universal-career"])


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
# Request & Response Schemas
# ---------------------------------------------------------------------------

class CreateIndustryRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    description: str | None = None
    icon: str | None = "briefcase"


class UpdateIndustryRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    icon: str | None = None


class CreateDomainRequest(BaseModel):
    industry_id: int
    name: str = Field(..., min_length=2, max_length=255)
    category: str | None = None
    description: str | None = None


class UpdateDomainRequest(BaseModel):
    name: str | None = None
    category: str | None = None
    description: str | None = None


class CreateRoleRequest(BaseModel):
    domain_id: int
    canonical_name: str = Field(..., min_length=2, max_length=255)
    role_family: str = Field(..., min_length=2, max_length=128)
    default_industry: str = Field(..., min_length=2, max_length=255)
    description: str | None = None
    pathway_type: str = "individual_contributor"
    aliases: list[str] = Field(default_factory=list)
    key_tools: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    typical_experience_min: float = 0.0
    typical_experience_max: float = 10.0


class UpdateRoleRequest(BaseModel):
    canonical_name: str | None = None
    role_family: str | None = None
    default_industry: str | None = None
    description: str | None = None
    pathway_type: str | None = None
    aliases: list[str] | None = None
    key_tools: list[str] | None = None
    responsibilities: list[str] | None = None


class CreateSpecializationRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    badge: str | None = None
    key_technologies: list[str] = Field(default_factory=list)


class UpdateSpecializationRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    badge: str | None = None
    key_technologies: list[str] | None = None


class UserSkillInput(BaseModel):
    name: str
    proficiency_level: int = 3


class SkillGapAnalysisRequest(BaseModel):
    target_role_slug: str
    specialization_slug: str | None = None
    current_level: str = "Fresher / Entry Level"
    target_level: str = "Mid-Level"
    user_skills: list[UserSkillInput] = Field(default_factory=list)
    resume_text: str | None = None


class ImportPreviewRequest(BaseModel):
    csv_text: str


class ImportCommitRequest(BaseModel):
    rows: list[dict[str, Any]]


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.get("/industries")
def list_universal_industries(db: Session = Depends(get_db)):
    """List all 20 universal industry families with domain and role counts."""
    ensure_universal_career_engine_seeded(db)
    industries = db.execute(select(UniversalIndustry).order_by(UniversalIndustry.name)).scalars().all()
    out = []
    for ind in industries:
        dom_count = db.scalar(select(func.count(UniversalDomain.id)).where(UniversalDomain.industry_id == ind.id)) or 0
        out.append({
            "id": ind.id,
            "name": ind.name,
            "slug": ind.slug,
            "description": ind.description,
            "icon": ind.icon,
            "is_custom": ind.is_custom,
            "domains_count": dom_count,
        })
    return {"total_industries": len(out), "industries": out}


@router.post("/industries", status_code=status.HTTP_201_CREATED)
def create_universal_industry(
    payload: CreateIndustryRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Dynamically add a new industry without code changes."""
    ensure_universal_career_engine_seeded(db)
    slug = payload.name.lower().strip().replace(" ", "-")
    existing = db.execute(select(UniversalIndustry).where(UniversalIndustry.slug == slug)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail=f"Industry with slug '{slug}' already exists.")

    ind = UniversalIndustry(
        name=payload.name.strip(),
        slug=slug,
        description=payload.description,
        icon=payload.icon,
        is_custom=True,
    )
    db.add(ind)
    db.flush()
    _audit(
        db,
        current_user,
        table="universal_industries",
        entity_id=str(ind.id),
        change_type="create",
        before=None,
        after=payload.model_dump(),
        reason=f"Create industry {ind.name}",
    )
    db.commit()
    db.refresh(ind)
    return {"status": "created", "industry": {"id": ind.id, "name": ind.name, "slug": ind.slug}}


@router.put("/industries/{industry_slug}")
def update_universal_industry(
    industry_slug: str,
    payload: UpdateIndustryRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Update an existing industry."""
    ensure_universal_career_engine_seeded(db)
    ind = db.execute(select(UniversalIndustry).where(UniversalIndustry.slug == industry_slug)).scalar_one_or_none()
    if not ind:
        raise HTTPException(status_code=404, detail=f"Industry '{industry_slug}' not found.")

    before = {"name": ind.name, "description": ind.description, "icon": ind.icon}
    if payload.name is not None and payload.name.strip():
        ind.name = payload.name.strip()
    if payload.description is not None:
        ind.description = payload.description
    if payload.icon is not None:
        ind.icon = payload.icon

    _audit(
        db,
        current_user,
        table="universal_industries",
        entity_id=str(ind.id),
        change_type="update",
        before=before,
        after=payload.model_dump(exclude_unset=True),
        reason=f"Update industry {industry_slug}",
    )
    db.commit()
    db.refresh(ind)
    return {"status": "updated", "industry": {"id": ind.id, "name": ind.name, "slug": ind.slug, "description": ind.description, "icon": ind.icon}}


@router.delete("/industries/{industry_slug}")
def delete_universal_industry(
    industry_slug: str,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Delete an industry if it has no associated domains/roles."""
    ensure_universal_career_engine_seeded(db)
    ind = db.execute(select(UniversalIndustry).where(UniversalIndustry.slug == industry_slug)).scalar_one_or_none()
    if not ind:
        raise HTTPException(status_code=404, detail=f"Industry '{industry_slug}' not found.")

    domain_count = db.scalar(select(func.count(UniversalDomain.id)).where(UniversalDomain.industry_id == ind.id)) or 0
    if domain_count > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot delete industry '{ind.name}' because it contains {domain_count} domain(s). Remove or reassign them first.",
        )

    before = {"name": ind.name, "slug": ind.slug}
    db.delete(ind)
    _audit(
        db,
        current_user,
        table="universal_industries",
        entity_id=str(ind.id),
        change_type="delete",
        before=before,
        after=None,
        reason=f"Delete industry {industry_slug}",
    )
    db.commit()
    return {"status": "deleted", "industry_slug": industry_slug}


@router.get("/industries/{industry_slug}/domains")
def list_industry_domains(industry_slug: str, db: Session = Depends(get_db)):
    """List all domains under an industry family."""
    ensure_universal_career_engine_seeded(db)
    ind = db.execute(select(UniversalIndustry).where(UniversalIndustry.slug == industry_slug)).scalar_one_or_none()
    if not ind:
        raise HTTPException(status_code=404, detail=f"Industry '{industry_slug}' not found.")

    domains = db.execute(select(UniversalDomain).where(UniversalDomain.industry_id == ind.id).order_by(UniversalDomain.name)).scalars().all()
    out = []
    for d in domains:
        role_count = db.scalar(select(func.count(UniversalRole.id)).where(UniversalRole.domain_id == d.id)) or 0
        out.append({
            "id": d.id,
            "name": d.name,
            "slug": d.slug,
            "category": d.category,
            "description": d.description,
            "roles_count": role_count,
        })
    return {"industry": ind.name, "total_domains": len(out), "domains": out}


@router.post("/domains", status_code=status.HTTP_201_CREATED)
def create_universal_domain(
    payload: CreateDomainRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Dynamically add a new domain under an industry."""
    ensure_universal_career_engine_seeded(db)
    ind = db.execute(select(UniversalIndustry).where(UniversalIndustry.id == payload.industry_id)).scalar_one_or_none()
    if not ind:
        raise HTTPException(status_code=404, detail="Parent industry not found.")

    slug = payload.name.lower().strip().replace(" ", "-")
    dom = UniversalDomain(
        industry_id=ind.id,
        name=payload.name.strip(),
        slug=slug,
        category=payload.category,
        description=payload.description,
        is_custom=True,
    )
    db.add(dom)
    db.flush()
    _audit(
        db,
        current_user,
        table="universal_domains",
        entity_id=str(dom.id),
        change_type="create",
        before=None,
        after=payload.model_dump(),
        reason=f"Create domain {dom.name}",
    )
    db.commit()
    db.refresh(dom)
    return {"status": "created", "domain": {"id": dom.id, "name": dom.name, "slug": dom.slug}}


@router.put("/domains/{domain_id}")
def update_universal_domain(
    domain_id: int,
    payload: UpdateDomainRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Update an existing domain."""
    ensure_universal_career_engine_seeded(db)
    dom = db.get(UniversalDomain, domain_id)
    if not dom:
        raise HTTPException(status_code=404, detail=f"Domain id {domain_id} not found.")

    before = {"name": dom.name, "category": dom.category, "description": dom.description}
    if payload.name is not None and payload.name.strip():
        dom.name = payload.name.strip()
    if payload.category is not None:
        dom.category = payload.category
    if payload.description is not None:
        dom.description = payload.description

    _audit(
        db,
        current_user,
        table="universal_domains",
        entity_id=str(dom.id),
        change_type="update",
        before=before,
        after=payload.model_dump(exclude_unset=True),
        reason=f"Update domain {domain_id}",
    )
    db.commit()
    db.refresh(dom)
    return {"status": "updated", "domain": {"id": dom.id, "name": dom.name, "slug": dom.slug, "category": dom.category, "description": dom.description}}


@router.delete("/domains/{domain_id}")
def delete_universal_domain(
    domain_id: int,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Delete a domain if it has no associated roles."""
    ensure_universal_career_engine_seeded(db)
    dom = db.get(UniversalDomain, domain_id)
    if not dom:
        raise HTTPException(status_code=404, detail=f"Domain id {domain_id} not found.")

    role_count = db.scalar(select(func.count(UniversalRole.id)).where(UniversalRole.domain_id == dom.id)) or 0
    if role_count > 0:
        raise HTTPException(
            status_code=409,
            detail=f"Cannot delete domain '{dom.name}' because it contains {role_count} role(s). Remove or reassign them first.",
        )

    before = {"name": dom.name, "slug": dom.slug}
    db.delete(dom)
    _audit(
        db,
        current_user,
        table="universal_domains",
        entity_id=str(dom.id),
        change_type="delete",
        before=before,
        after=None,
        reason=f"Delete domain {domain_id}",
    )
    db.commit()
    return {"status": "deleted", "domain_id": domain_id}


@router.get("/roles/search")
def search_universal_roles(
    q: str | None = Query(default=None, description="Search term, abbreviation, tool, skill, or industry"),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Universal multi-modal search supporting titles, abbreviations, tools, skills, and industries."""
    results = universal_search_roles(db, query=q or "", limit=limit)
    return {"query": q, "total_results": len(results), "roles": results}


@router.get("/roles")
def list_universal_roles(
    industry: str | None = Query(default=None),
    domain: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List universal roles with optional industry/domain filters."""
    ensure_universal_career_engine_seeded(db)
    stmt = select(UniversalRole)
    if industry:
        stmt = stmt.where(func.lower(UniversalRole.default_industry) == industry.lower())
    if domain:
        stmt = stmt.join(UniversalDomain).where(func.lower(UniversalDomain.name) == domain.lower())

    roles = db.execute(stmt.order_by(UniversalRole.canonical_name).limit(limit)).scalars().all()
    from app.services.universal_career_engine import _format_role_summary
    return {"total": len(roles), "roles": [_format_role_summary(r) for r in roles]}


@router.post("/roles", status_code=status.HTTP_201_CREATED)
def create_universal_role(
    payload: CreateRoleRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin: Dynamically add a new canonical role."""
    ensure_universal_career_engine_seeded(db)
    dom = db.execute(select(UniversalDomain).where(UniversalDomain.id == payload.domain_id)).scalar_one_or_none()
    if not dom:
        raise HTTPException(status_code=404, detail="Parent domain not found.")

    slug = payload.canonical_name.lower().strip().replace(" ", "-")
    role = UniversalRole(
        domain_id=dom.id,
        canonical_name=payload.canonical_name.strip(),
        slug=slug,
        role_family=payload.role_family.strip(),
        default_industry=payload.default_industry.strip(),
        description=payload.description,
        pathway_type=payload.pathway_type,
        aliases_json=payload.aliases,
        key_tools_json=payload.key_tools,
        responsibilities_json=payload.responsibilities,
        typical_experience_min=payload.typical_experience_min,
        typical_experience_max=payload.typical_experience_max,
        is_custom=True,
    )
    db.add(role)
    db.commit()
    db.refresh(role)
    from app.services.universal_career_engine import _format_role_summary
    return {"status": "created", "role": _format_role_summary(role)}


@router.get("/roles/{role_slug}")
def get_universal_role_overview(role_slug: str, db: Session = Depends(get_db)):
    """Retrieve full role overview, specializations, career levels, and core metrics."""
    ensure_universal_career_engine_seeded(db)
    role = db.execute(select(UniversalRole).where(UniversalRole.slug == role_slug)).scalar_one_or_none()
    if not role:
        role = db.execute(select(UniversalRole).where(func.lower(UniversalRole.canonical_name) == role_slug.lower())).scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail=f"Role '{role_slug}' not found.")

    specs = db.execute(select(UniversalSpecialization).where(UniversalSpecialization.role_id == role.id)).scalars().all()
    levels = db.execute(select(UniversalCareerLevel).where(UniversalCareerLevel.role_id == role.id).order_by(UniversalCareerLevel.level_number)).scalars().all()
    skills_count = db.scalar(select(func.count(UniversalSkill.id)).where(UniversalSkill.role_id == role.id)) or 0

    return {
        "id": role.id,
        "canonical_name": role.canonical_name,
        "slug": role.slug,
        "role_family": role.role_family,
        "industry": role.default_industry,
        "domain": role.domain.name if role.domain else "",
        "description": role.description,
        "pathway_type": role.pathway_type,
        "aliases": role.aliases_json or [],
        "key_tools": role.key_tools_json or [],
        "responsibilities": role.responsibilities_json or [],
        "typical_experience_range": f"{role.typical_experience_min or 0:.0f} – {role.typical_experience_max or 10:.0f} Years",
        "specializations": [
            {
                "id": s.id,
                "name": s.name,
                "slug": s.slug,
                "description": s.description,
                "badge": s.badge,
                "key_technologies": s.key_technologies_json or [],
            }
            for s in specs
        ],
        "career_levels": [
            {
                "level_number": lvl.level_number,
                "level_name": lvl.level_name,
                "title": lvl.title,
                "years_range": lvl.typical_years_range,
            }
            for lvl in levels
        ],
        "total_skills_count": skills_count,
    }


@router.get("/roles/{role_slug}/specializations")
def get_role_specializations(role_slug: str, db: Session = Depends(get_db)):
    """Retrieve specializations for a universal role."""
    overview = get_universal_role_overview(role_slug, db)
    return {"role_name": overview["canonical_name"], "specializations": overview["specializations"]}


@router.get("/roles/{role_slug}/skills")
def get_role_skill_inventory(
    role_slug: str,
    category: str | None = Query(default=None),
    is_mandatory: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Retrieve verified skill inventory across the 11 universal categories."""
    ensure_universal_career_engine_seeded(db)
    role = db.execute(select(UniversalRole).where(UniversalRole.slug == role_slug)).scalar_one_or_none()
    if not role:
        role = db.execute(select(UniversalRole).where(func.lower(UniversalRole.canonical_name) == role_slug.lower())).scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=404, detail=f"Role '{role_slug}' not found.")

    stmt = select(UniversalSkill).where(UniversalSkill.role_id == role.id)
    if category:
        stmt = stmt.where(func.lower(UniversalSkill.skill_category) == category.lower())
    if is_mandatory:
        stmt = stmt.where(func.lower(UniversalSkill.is_mandatory) == is_mandatory.lower())

    skills = db.execute(stmt.order_by(UniversalSkill.canonical_name)).scalars().all()
    out = []
    for s in skills:
        out.append({
            "skill_uid": s.skill_uid,
            "canonical_name": s.canonical_name,
            "aliases": s.aliases_json or [],
            "definition": s.definition,
            "industry": s.industry,
            "domain": s.domain,
            "category": s.skill_category,
            "is_mandatory": s.is_mandatory,
            "proficiency_level": s.proficiency_level,
            "proficiency_description": s.proficiency_description,
            "prerequisites": s.prerequisites_json or [],
            "related_skills": s.related_skills_json or [],
            "practical_task": s.practical_task,
            "assessment_method": s.assessment_method,
            "project_or_work_evidence": s.project_or_work_evidence,
            "source_reference": s.source_reference,
        })
    return {"role_name": role.canonical_name, "total_skills": len(out), "skills": out}


@router.get("/roles/{role_slug}/progression")
def get_role_progression(role_slug: str, db: Session = Depends(get_db)):
    """Retrieve full dynamic career progression ladder with profession-specific expectations."""
    try:
        return get_role_career_progression(db, role_slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/roles/{role_slug}/learning-roadmap")
def get_role_roadmap(
    role_slug: str,
    specialization_slug: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Retrieve profession-adapted learning roadmap with practical assignments, assessments, and criteria."""
    try:
        return get_role_learning_roadmap(db, role_slug, specialization_slug=specialization_slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/gap-analysis")
def perform_skill_gap_analysis(
    payload: SkillGapAnalysisRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Perform transparent, evidence-grounded skill gap analysis against target role requirements."""
    try:
        user_skills_raw = [{"name": s.name, "proficiency_level": s.proficiency_level} for s in payload.user_skills]
        return calculate_universal_skill_gap(
            db,
            target_role_slug=payload.target_role_slug,
            specialization_slug=payload.specialization_slug,
            current_level=payload.current_level,
            target_level=payload.target_level,
            user_skills=user_skills_raw,
            resume_text=payload.resume_text,
            user_id=current_user.id if current_user else None,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/export")
def export_universal_taxonomy(
    format: str = Query(default="csv", pattern="^(csv|json)$"),
    db: Session = Depends(get_db),
):
    """Export complete universal taxonomy as CSV or JSON."""
    if format == "csv":
        csv_text = export_universal_taxonomy_csv(db)
        return Response(content=csv_text, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=universal_taxonomy.csv"})
    from app.services.universal_career_engine import UNIVERSAL_ROLE_CATALOG, UNIVERSAL_INDUSTRY_FAMILIES
    return {"industries": UNIVERSAL_INDUSTRY_FAMILIES, "roles": UNIVERSAL_ROLE_CATALOG}


@router.post("/import/preview")
def preview_universal_import(
    payload: ImportPreviewRequest,
    current_user: User = Depends(require_permission("collection:write")),
):
    """Preview Excel/CSV universal taxonomy import with smart column detection & inference."""
    try:
        return preview_universal_taxonomy_import(payload.csv_text)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {exc}") from exc


@router.post("/import/commit")
def commit_universal_import(
    payload: ImportCommitRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Commit verified import rows into universal taxonomy tables."""
    try:
        return commit_universal_taxonomy_import(db, payload.rows)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to commit import: {exc}") from exc


# ---------------------------------------------------------------------------
# Universal Title Recognition, 7-Tier Taxonomy & Review Queue Endpoints
# ---------------------------------------------------------------------------

class DisentangleTitleRequest(BaseModel):
    raw_title: str = Field(..., min_length=1, max_length=512)
    context_industry: str | None = None
    context_department: str | None = None


class TaxonomyReviewSubmitRequest(BaseModel):
    submitted_title: str = Field(..., min_length=1, max_length=512)
    tenant_id: str | None = None
    context: dict[str, Any] | None = None


class TaxonomyReviewActionRequest(BaseModel):
    action: str = Field(..., pattern="^(approve|reject|map)$")
    canonical_occupation_id: str | None = None
    notes: str | None = None


@router.post("/title/disentangle")
def api_disentangle_job_title(
    payload: DisentangleTitleRequest,
    db: Session = Depends(get_db),
):
    """Disentangle a raw title into separate classification dimensions:
    designation, seniority, grade, canonical occupation, and management level."""
    result = disentangle_job_title(
        payload.raw_title,
        context_industry=payload.context_industry,
        context_department=payload.context_department,
        db=db,
    )
    return result.to_dict()


@router.get("/sectors")
def list_universal_sectors(db: Session = Depends(get_db)):
    """List all 15 universal occupational sectors and nested industries with ESCO / NAICS codes."""
    seed_universal_occupations(db)
    sectors = db.execute(select(OccupationalSector).order_by(OccupationalSector.name)).scalars().all()
    out = []
    for sec in sectors:
        ind_list = []
        for ind in sec.industries:
            ind_list.append({
                "id": ind.id,
                "code": ind.code,
                "name": ind.name,
                "esco_sector_code": ind.esco_sector_code,
                "naics_code": ind.naics_code,
                "description": ind.description,
            })
        out.append({
            "id": sec.id,
            "code": sec.code,
            "name": sec.name,
            "description": sec.description,
            "industries_count": len(ind_list),
            "industries": ind_list,
        })
    return {"total_sectors": len(out), "sectors": out}


@router.get("/occupations")
def list_universal_occupations(
    sector_code: str | None = Query(default=None),
    industry_code: str | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List canonical occupations crosswalked with universal industries, ESCO URIs, and O*NET SOC codes."""
    seed_universal_occupations(db)
    stmt = select(CanonicalOccupation)
    if q and q.strip():
        term = f"%{q.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(CanonicalOccupation.standard_title).like(term),
                func.lower(CanonicalOccupation.display_title).like(term),
                func.lower(CanonicalOccupation.id).like(term),
            )
        )
    if industry_code:
        stmt = stmt.join(OccupationIndustryCrosswalk).join(OccupationalIndustry).where(
            OccupationalIndustry.code == industry_code
        )
    elif sector_code:
        stmt = stmt.join(OccupationIndustryCrosswalk).join(OccupationalIndustry).join(OccupationalSector).where(
            OccupationalSector.code == sector_code
        )

    occupations = db.execute(stmt.order_by(CanonicalOccupation.standard_title).limit(limit)).scalars().all()
    out = []
    for occ in occupations:
        crosswalks = db.execute(
            select(OccupationIndustryCrosswalk, OccupationalIndustry)
            .join(OccupationalIndustry, OccupationalIndustry.id == OccupationIndustryCrosswalk.industry_id)
            .where(OccupationIndustryCrosswalk.occupation_id == occ.id)
        ).all()
        industries_data = [
            {
                "industry_id": ind.id,
                "industry_code": ind.code,
                "industry_name": ind.name,
                "is_primary": cw.is_primary,
                "notes": cw.industry_specific_notes,
            }
            for cw, ind in crosswalks
        ]
        out.append({
            "id": occ.id,
            "standard_title": occ.standard_title,
            "display_title": occ.display_title,
            "description": occ.description,
            "onet_soc_code": occ.onet_soc_code,
            "esco_uri": occ.esco_uri,
            "is_management": occ.is_management,
            "management_level": occ.management_level,
            "typical_experience_years": {
                "min": occ.typical_min_experience_years,
                "max": occ.typical_max_experience_years,
            },
            "family_id": occ.family_id,
            "family_name": occ.family.name if occ.family else None,
            "industries": industries_data,
        })
    return {"total": len(out), "occupations": out}


@router.get("/progression/{occupation_id}")
def get_universal_progression(
    occupation_id: str,
    db: Session = Depends(get_db),
):
    """Retrieve multi-directional career pathways (vertical promotions, lateral transfers, specialist tracks)
    and critical bridging competencies for a canonical occupation."""
    seed_universal_occupations(db)
    occ = db.get(CanonicalOccupation, occupation_id)
    if not occ:
        raise HTTPException(status_code=404, detail=f"Canonical occupation '{occupation_id}' not found.")

    forward_paths = db.execute(
        select(UniversalProgressionPath, CanonicalOccupation)
        .join(CanonicalOccupation, CanonicalOccupation.id == UniversalProgressionPath.target_occupation_id)
        .where(UniversalProgressionPath.source_occupation_id == occupation_id)
    ).all()

    incoming_paths = db.execute(
        select(UniversalProgressionPath, CanonicalOccupation)
        .join(CanonicalOccupation, CanonicalOccupation.id == UniversalProgressionPath.source_occupation_id)
        .where(UniversalProgressionPath.target_occupation_id == occupation_id)
    ).all()

    def _fmt_path(path: UniversalProgressionPath, target_occ: CanonicalOccupation, direction: str):
        return {
            "pathway_id": path.id,
            "direction": direction,
            "target_occupation_id": target_occ.id,
            "target_title": target_occ.display_title,
            "pathway_category": path.pathway_category,
            "typical_years_to_transition": float(path.typical_years_to_transition) if path.typical_years_to_transition else None,
            "critical_bridging_competencies": path.critical_bridging_competencies,
        }

    return {
        "occupation_id": occ.id,
        "standard_title": occ.standard_title,
        "display_title": occ.display_title,
        "career_pathways": {
            "advancement_and_lateral_options": [_fmt_path(p, t, "forward") for p, t in forward_paths],
            "feeder_roles": [_fmt_path(p, t, "feeder") for p, t in incoming_paths],
        },
    }


@router.post("/review-queue", status_code=status.HTTP_201_CREATED)
def submit_to_taxonomy_review_queue(
    payload: TaxonomyReviewSubmitRequest,
    current_user: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    """Submit an unlisted, ambiguous, or low-confidence job title into the HR Admin review queue."""
    parsed = disentangle_job_title(payload.submitted_title, db=db)
    queue_id = f"REV-{uuid.uuid4().hex[:12].upper()}"

    item = TaxonomyReviewQueue(
        id=queue_id,
        tenant_id=payload.tenant_id or (current_user.company_id if current_user else None),
        submitted_title=payload.submitted_title.strip(),
        submitted_context_json=payload.context or {},
        inferred_occupation_id=parsed.canonical_occupation_id,
        inferred_seniority=parsed.seniority,
        confidence_score=parsed.confidence_score,
        status="Pending Review",
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return {
        "status": "submitted",
        "queue_id": item.id,
        "inferred_occupation_id": item.inferred_occupation_id,
        "inferred_seniority": item.inferred_seniority,
        "confidence_score": item.confidence_score,
    }


@router.get("/review-queue")
def list_taxonomy_review_queue(
    status_filter: str | None = Query(default=None, regex="^(Pending Review|Approved|Rejected)$"),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(require_permission("collection:read")),
    db: Session = Depends(get_db),
):
    """List pending and audited taxonomy review requests for HR & Super Admins."""
    stmt = select(TaxonomyReviewQueue)
    if status_filter:
        stmt = stmt.where(TaxonomyReviewQueue.status == status_filter)
    if current_user.role not in ("super_admin", "platform_admin") and current_user.company_id:
        stmt = stmt.where(
            or_(
                TaxonomyReviewQueue.tenant_id == current_user.company_id,
                TaxonomyReviewQueue.tenant_id.is_(None),
            )
        )
    items = db.execute(stmt.order_by(TaxonomyReviewQueue.created_at.desc()).limit(limit)).scalars().all()
    out = []
    for it in items:
        out.append({
            "id": it.id,
            "tenant_id": it.tenant_id,
            "submitted_title": it.submitted_title,
            "submitted_context": it.submitted_context_json,
            "inferred_occupation_id": it.inferred_occupation_id,
            "inferred_seniority": it.inferred_seniority,
            "confidence_score": it.confidence_score,
            "status": it.status,
            "reviewed_by_user_id": it.reviewed_by_user_id,
            "review_notes": it.review_notes,
            "created_at": it.created_at.isoformat() if it.created_at else None,
            "updated_at": it.updated_at.isoformat() if it.updated_at else None,
        })
    return {"total": len(out), "items": out}


@router.put("/review-queue/{queue_id}")
def action_taxonomy_review_queue(
    queue_id: str,
    payload: TaxonomyReviewActionRequest,
    current_user: User = Depends(require_permission("collection:write")),
    db: Session = Depends(get_db),
):
    """Admin action on a taxonomy review item: approve, map to canonical, or reject."""
    item = db.get(TaxonomyReviewQueue, queue_id)
    if not item:
        raise HTTPException(status_code=404, detail=f"Review queue item '{queue_id}' not found.")

    if payload.action == "approve":
        item.status = "Approved"
    elif payload.action == "reject":
        item.status = "Rejected"
    elif payload.action == "map":
        if not payload.canonical_occupation_id:
            raise HTTPException(status_code=400, detail="canonical_occupation_id is required when mapping.")
        occ = db.get(CanonicalOccupation, payload.canonical_occupation_id)
        if not occ:
            raise HTTPException(status_code=400, detail=f"Canonical occupation '{payload.canonical_occupation_id}' does not exist.")
        item.inferred_occupation_id = occ.id
        item.status = "Approved"

    item.reviewed_by_user_id = current_user.id
    item.review_notes = payload.notes
    db.commit()
    db.refresh(item)
    return {"status": "success", "queue_item": {"id": item.id, "status": item.status, "inferred_occupation_id": item.inferred_occupation_id}}

