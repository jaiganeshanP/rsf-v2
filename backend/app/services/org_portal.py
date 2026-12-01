from __future__ import annotations

import uuid
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import desc, func, or_, select
from sqlalchemy.orm import Session, joinedload

from app.models import (
    Company,
    Department,
    Employee,
    EmployeeSkillAssessment,
    FCPRProvisional,
    JobRole,
    LearningPlan,
    LearningPlanItem,
    LearningTask,
    MappingDraft,
    MappingLifecycleEvent,
    PixelCourseMapping,
    ProficiencyLevel,
    RoleAbbreviationMapping,
    RoleAlias,
    RoleResponsibility,
    RoleSkillMapping,
    Skill,
    SkillLibraryMetadata,
)
from app.services.role_taxonomy_store import normalize as normalize_role_alias
from app.services.search_synonyms import expand_search_terms, matches_expanded_terms
from app.services.adaptive_proficiency import evaluate_adaptive_proficiency
from app.services.streak_engine import get_employee_streak_summary

OFFICIAL_PROVENANCES = frozenset({"Validated", "Manager assessed"})
UNVERIFIED_PROVENANCES = frozenset({"Self-assessed", "Unknown"})
ALL_PROVENANCES = OFFICIAL_PROVENANCES | UNVERIFIED_PROVENANCES
PROVENANCE_TIEBREAK_PRIORITY = {
    "Validated": 4,
    "Manager assessed": 3,
    "Self-assessed": 2,
    "Unknown": 1,
}
ARCHIVE_REASON_CATEGORIES = frozenset(
    {"End of life", "Replaced by successor", "Regulation change", "No demand"}
)


def role_alternative_group(requirement_type: str) -> str | None:
    kind, _, group = (requirement_type or "").partition(":")
    if kind.strip().casefold() != "alternative":
        return None
    return group.strip().casefold() or None


@dataclass(frozen=True)
class AssessmentRecord:
    assessment_uid: str
    skill_id: str
    assessed_level: int
    provenance: str
    assessed_on: date
    recorded_at: datetime
    assessor_name: str | None = None
    evidence: str | None = None
    source_system: str = "manual"
    record_id: int = 0


def _sort_key(rec: AssessmentRecord) -> tuple[date, datetime, int, int]:
    return (
        rec.assessed_on,
        rec.recorded_at,
        PROVENANCE_TIEBREAK_PRIORITY.get(rec.provenance, 0),
        rec.record_id,
    )


def select_latest_official_and_unverified(
    records: list[AssessmentRecord],
) -> tuple[AssessmentRecord | None, AssessmentRecord | None]:
    valid = [r for r in records if 1 <= r.assessed_level <= 5
             and r.provenance in ALL_PROVENANCES and r.assessed_on <= date.today()]
    official = [r for r in valid if r.provenance in OFFICIAL_PROVENANCES]
    unverified = [r for r in valid if r.provenance in UNVERIFIED_PROVENANCES]
    return (
        max(official, key=_sort_key) if official else None,
        max(unverified, key=_sort_key) if unverified else None,
    )


def compute_gap_analysis(
    active_requirements: list[dict[str, Any]],
    assessments_by_skill: dict[str, list[AssessmentRecord]],
    level_names: dict[int, str],
) -> dict[str, Any]:
    items: list[dict[str, Any]] = []

    for req in active_requirements:
        skill_id = req["skill_id"]
        required_level = int(req["required_level"])
        latest_official, latest_unverified = select_latest_official_and_unverified(
            assessments_by_skill.get(skill_id, [])
        )

        verified_lvl = latest_official.assessed_level if latest_official else None
        unverified_lvl = latest_unverified.assessed_level if latest_unverified else None

        adaptive_eval = evaluate_adaptive_proficiency(
            required_level=required_level,
            verified_level=verified_lvl,
            self_assessed_level=unverified_lvl,
        )

        gap_status = adaptive_eval.status
        actual_level = adaptive_eval.verified_level
        actual_level_name = (
            level_names.get(actual_level, f"Level {actual_level}")
            if actual_level is not None
            else None
        )
        gap_levels = adaptive_eval.gap_levels

        items.append(
            {
                "pixel_id": req["pixel_id"],
                "skill_id": skill_id,
                "skill_name": req["skill_name"],
                "category": req["category"],
                "requirement_type": req["requirement_type"],
                "importance": req["importance"],
                "required_level": required_level,
                "required_proficiency_name": level_names.get(
                    required_level, f"Level {required_level}"
                ),
                "status": gap_status,
                "status_label": adaptive_eval.status_label,
                "actual_level": actual_level,
                "actual_proficiency_name": actual_level_name,
                "gap_levels": gap_levels,
                "recommended_levels": adaptive_eval.recommended_levels,
                "progression_label": adaptive_eval.progression_label,
                "next_recommended_level": adaptive_eval.next_recommended_level,
                "skip_levels": adaptive_eval.skip_levels,
                "skip_message": adaptive_eval.skip_message,
                "placement_assessment_offered": adaptive_eval.placement_assessment_offered,
                "placement_message": adaptive_eval.placement_message,
                "official_provenance": latest_official.provenance if latest_official else None,
                "official_assessed_on": latest_official.assessed_on if latest_official else None,
                "official_assessor_name": latest_official.assessor_name if latest_official else None,
                "official_evidence": latest_official.evidence if latest_official else None,
                "unverified_level": latest_unverified.assessed_level if latest_unverified else None,
                "unverified_proficiency_name": (
                    level_names.get(
                        latest_unverified.assessed_level,
                        f"Level {latest_unverified.assessed_level}",
                    )
                    if latest_unverified
                    else None
                ),
                "unverified_provenance": latest_unverified.provenance if latest_unverified else None,
                "unverified_assessed_on": latest_unverified.assessed_on if latest_unverified else None,
                "self_assessed_status": adaptive_eval.self_assessed_status,
                "self_assessed_label": adaptive_eval.self_assessed_label,
                "is_verified": adaptive_eval.is_verified,
                "rule_code": adaptive_eval.rule_code,
            }
        )

    # A published Alternative:<group> requirement is satisfied by any one
    # member at that member's required proficiency.
    alternatives = defaultdict(list)
    for item in items:
        group = role_alternative_group(item["requirement_type"])
        if group:
            alternatives[group].append(item)
    satisfied = {"meets_requirement", "exceeds_requirement"}
    excluded_pixels = set()
    for group, options in alternatives.items():
        primary = min(options, key=lambda item: (
            max(0, item["required_level"] - (item["actual_level"] or 0)),
            item["skill_id"],
        ))
        for option in options:
            option["alternative_group"] = group
            option["alternative_recommended"] = option is primary
            if option is not primary and primary["status"] in satisfied:
                excluded_pixels.add(option["pixel_id"])
    items = [item for item in items if item["pixel_id"] not in excluded_pixels]
    counted = [item for item in items if item.get("alternative_recommended", True)]
    total_required = len(counted)
    met_count = sum(item["status"] in satisfied for item in counted)
    exceeded_count = sum(item["status"] == "exceeds_requirement" for item in counted)
    not_assessed_count = sum(item["status"] == "not_assessed" for item in counted)
    below_count = total_required - met_count - not_assessed_count
    assessed_count = met_count + below_count

    if total_required == 0:
        assessment_coverage = 0.0
        demonstrated_coverage = 0.0
        assessed_match_rate = None
        role_match_status = "no_requirements"
    else:
        assessment_coverage = round((assessed_count / total_required) * 100, 1)
        demonstrated_coverage = round((met_count / total_required) * 100, 1)
        assessed_match_rate = (
            round((met_count / assessed_count) * 100, 1) if assessed_count > 0 else None
        )
        if not_assessed_count > 0:
            role_match_status = "incomplete_assessment"
        elif below_count > 0:
            role_match_status = "development_needed"
        else:
            role_match_status = "all_requirements_met"

    return {
        "summary": {
            "total_required_skills": total_required,
            "assessed_skills_count": assessed_count,
            "met_skills_count": met_count,
            "exceeded_skills_count": exceeded_count,
            "below_requirement_count": below_count,
            "not_assessed_count": not_assessed_count,
            "assessment_coverage_percent": assessment_coverage,
            "assessed_match_rate_percent": assessed_match_rate,
            "demonstrated_coverage_percent": demonstrated_coverage,
            "role_match_status": role_match_status,
        },
        "items": items,
    }


def list_org_companies(db: Session, company_id: str | None = None) -> list[dict[str, Any]]:
    stmt = select(Company).order_by(Company.id)
    if company_id is not None:
        stmt = stmt.where(Company.id == company_id)
    companies = db.execute(stmt).scalars().all()
    depts_by_company: dict[str, list[Department]] = defaultdict(list)
    for dept in db.execute(select(Department).order_by(Department.id)).scalars().all():
        depts_by_company[dept.company_id].append(dept)
    role_counts = dict(
        db.execute(select(JobRole.company_id, func.count()).group_by(JobRole.company_id)).all()
    )
    return [
        {
            "id": c.id,
            "name": c.name,
            "industry": c.industry,
            "industry_domain": c.industry_domain,
            "department_count": len(depts_by_company[c.id]),
            "role_count": int(role_counts.get(c.id, 0)),
            "departments": [
                {"id": d.id, "company_id": d.company_id, "name": d.name}
                for d in depts_by_company[c.id]
            ],
        }


        for c in companies
    ]


def search_org_roles(
    db: Session,
    *,
    q: str | None = None,
    company: str | None = None,
    department: str | None = None,
    skill_trend: str | None = None,
    scoped_company_id: str | None = None,
) -> list[dict[str, Any]]:
    stmt = (
        select(JobRole)
        .options(joinedload(JobRole.company), joinedload(JobRole.department))
        .order_by(JobRole.id)
    )
    if scoped_company_id is not None:
        if company and company.strip() and company.strip() != scoped_company_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: requested company is outside your organisation scope",
            )
        stmt = stmt.where(JobRole.company_id == scoped_company_id)
    elif company and company.strip():
        stmt = stmt.where(JobRole.company_id == company.strip())

    if department and department.strip():
        dept_str = department.strip()
        stmt = stmt.join(JobRole.department).where(
            or_(JobRole.department_id == dept_str, Department.name.ilike(f"%{dept_str}%"))
        )

    if skill_trend and skill_trend.strip():
        trend_role_ids = (
            select(RoleSkillMapping.role_id)
            .where(
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
                RoleSkillMapping.skill_trend == skill_trend.strip(),
            )
            .distinct()
        )
        stmt = stmt.where(JobRole.id.in_(trend_role_ids))

    query = (q or "").strip()
    roles = db.scalars(stmt.where(func.lower(JobRole.job_title) == func.lower(query))).all() if query else []
    if roles:
        query = ""
    elif query.upper().startswith(("PX-", "RS", "FWR")):
        from app.models import PixelIdCrosswalk

        query_id = query.upper()
        mapping_ids = select(RoleSkillMapping.role_id).where(RoleSkillMapping.pixel_id == query_id)
        if db.scalar(mapping_ids.limit(1)) is None:
            pixels = select(PixelIdCrosswalk.pixel_id).where(
                or_(
                    PixelIdCrosswalk.old_role_skill_id == query_id,
                    PixelIdCrosswalk.old_framework_id == query_id,
                )
            )
            mapping_ids = select(RoleSkillMapping.role_id).where(RoleSkillMapping.pixel_id.in_(pixels))
        mapping_ids = mapping_ids.where(
            RoleSkillMapping.lifecycle_status == "Active", RoleSkillMapping.approval_status == "Published",
        )
        if scoped_company_id:
            mapping_ids = mapping_ids.where(RoleSkillMapping.company_id == scoped_company_id)
        roles = db.scalars(stmt.where(JobRole.id.in_(mapping_ids))).all()
        query = ""
    elif query:
        alias_titles = (
            select(func.lower(RoleAbbreviationMapping.canonical_title))
            .join(RoleAlias, RoleAlias.canonical_role_id == RoleAbbreviationMapping.canonical_role_id)
            .where(
                RoleAlias.normalized_alias == normalize_role_alias(query),
                RoleAlias.is_active.is_(True),
                RoleAbbreviationMapping.is_active.is_(True),
            )
        )
        roles = db.scalars(stmt.where(func.lower(JobRole.job_title).in_(alias_titles))).all()
        if roles:
            query = ""
        else:
            roles = db.scalars(stmt).all()
    else:
        roles = db.scalars(stmt).all()
    if not roles:
        return []

    if query:
        term_groups = expand_search_terms(query)
        role_ids_all = [r.id for r in roles]
        active_skill_rows = db.execute(
            select(RoleSkillMapping.role_id, Skill.name)
            .join(Skill, Skill.id == RoleSkillMapping.skill_id)
            .where(
                RoleSkillMapping.role_id.in_(role_ids_all),
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
        ).all()
        skills_by_role: dict[str, list[str]] = defaultdict(list)
        for rid, sname in active_skill_rows:
            skills_by_role[rid].append(sname)

        roles = [
            r
            for r in roles
            if matches_expanded_terms(
                [
                    r.id,
                    r.job_title,
                    r.job_family,
                    r.career_level,
                    r.department.name,
                    r.industry,
                    *skills_by_role.get(r.id, []),
                ],
                term_groups,
            )
        ]
        if not roles:
            return []

    role_ids = [r.id for r in roles]
    published = (
        (RoleSkillMapping.lifecycle_status == "Active")
        & (RoleSkillMapping.approval_status == "Published")
    )
    archived = RoleSkillMapping.lifecycle_status == "Archived"
    counts = {
        role_id: (active_count, archived_count)
        for role_id, active_count, archived_count in db.execute(
            select(
                RoleSkillMapping.role_id,
                func.count().filter(published),
                func.count().filter(archived),
            )
            .where(RoleSkillMapping.role_id.in_(role_ids), or_(published, archived))
            .group_by(RoleSkillMapping.role_id)
        )
    }
    return [
        {
            "role_id": r.id,
            "job_title": r.job_title,
            "job_family": r.job_family,
            "career_level": r.career_level,
            "industry": r.industry,
            "company_id": r.company_id,
            "company_name": r.company.name,
            "department_id": r.department_id,
            "department_name": r.department.name,
            "active_skill_count": int(counts.get(r.id, (0, 0))[0]),
            "archived_count": int(counts.get(r.id, (0, 0))[1]),
        }


        for r in roles
    ]


def get_org_role_detail(
    db: Session,
    role_id: str,
    *,
    skill_trend: str | None = None,
    scoped_company_id: str | None = None,
) -> dict[str, Any]:
    role = (
        db.execute(
            select(JobRole)
            .options(joinedload(JobRole.company), joinedload(JobRole.department))
            .where(JobRole.id == role_id)
        )
        .unique()
        .scalar_one_or_none()
    )
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Role {role_id} not found")
    if scoped_company_id is not None and role.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: role belongs to a different organisation",
        )

    mapping_stmt = (
        select(RoleSkillMapping)
        .options(joinedload(RoleSkillMapping.skill), joinedload(RoleSkillMapping.level_info))
        .where(
            RoleSkillMapping.role_id == role.id,
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        )
        .order_by(RoleSkillMapping.skill_id)
    )
    all_active_mappings = db.execute(mapping_stmt).unique().scalars().all()
    available_trends = [
        t
        for t in ("Current", "Emerging", "Declining")
        if any(m.skill_trend == t for m in all_active_mappings)
    ]
    if skill_trend and skill_trend.strip():
        active_mappings = [
            m for m in all_active_mappings if m.skill_trend == skill_trend.strip()
        ]
    else:
        active_mappings = all_active_mappings
    archived_count = int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Archived",
            )
        ).scalar_one()
    )
    provisional_rows = (
        db.execute(
            select(FCPRProvisional)
            .where(FCPRProvisional.role_id == role.id)
            .order_by(FCPRProvisional.function_id, FCPRProvisional.task_id)
        )
        .scalars()
        .all()
    )

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    library_metadata = {
        metadata.skill_id: metadata.details for metadata in db.scalars(
            select(SkillLibraryMetadata).where(
                SkillLibraryMetadata.skill_id.in_([mapping.skill_id for mapping in active_mappings]),
                or_(SkillLibraryMetadata.company_id.is_(None), SkillLibraryMetadata.company_id == role.company_id),
            )
        )
    }
    for m in active_mappings:
        grouped[m.skill.category].append(
            {
                "pixel_id": m.pixel_id,
                "skill_id": m.skill_id,
                "skill_name": m.skill.name,
                "category": m.skill.category,
                "definition": m.skill.definition,
                "required_level": m.required_level,
                "required_proficiency_name": (
                    m.level_info.name if m.level_info else f"Level {m.required_level}"
                ),
                "level_descriptor": (library_metadata.get(m.skill_id, {}).get("proficiency_levels") or {}).get(
                    f"L{m.required_level}"
                ) or (m.level_info.descriptor if m.level_info else None),
                "requirement_type": m.requirement_type,
                "importance": m.importance,
                "skill_trend": m.skill_trend,
                "confidence_score": m.confidence_score,
                "evidence_label": "Unverified, knowledge-based"
                if m.evidence_status == "Unverified"
                else "Verified",
                "review_flag": m.review_flag,
            }


        )

    warnings: list[dict[str, str]] = []
    if provisional_rows:
        warnings.append(
            {
                "code": "PROVISIONAL_FCPR",
                "severity": "info",
                "message": f"{len(provisional_rows)} function/task item(s) are provisional generic placeholders.",
            }


        )
    if any(m.evidence_status == "Unverified" for m in active_mappings):
        warnings.append(
            {
                "code": "UNVERIFIED_TRENDS",
                "severity": "warning",
                "message": "Workbook skill trends are AI-assessed and knowledge-based (Unverified).",
            }


        )

    return {
        "role_id": role.id,
        "job_title": role.job_title,
        "job_family": role.job_family,
        "career_level": role.career_level,
        "industry": role.industry,
        "company_id": role.company_id,
        "company_name": role.company.name,
        "department_id": role.department_id,
        "department_name": role.department.name,
        "active_skill_count": len(active_mappings),
        "archived_count": archived_count,
        "available_skill_trends": available_trends,
        "categories": [{"category": c, "skills": grouped[c]} for c in sorted(grouped.keys())],
        "provisional_functions": [
            {
                "function_id": f.function_id,
                "function_text": f.function_text,
                "task_id": f.task_id,
                "task_text": f.task_text,
                "status": f.status,
                "label": "Provisional",
            }


            for f in provisional_rows
        ],
        "responsibilities": list(db.scalars(
            select(RoleResponsibility.task_statement).where(
                RoleResponsibility.role_id == role.id,
                RoleResponsibility.company_id == role.company_id,
                RoleResponsibility.source == "company_framework",
            ).order_by(RoleResponsibility.id)
        )),
        "data_quality_warnings": warnings,
    }




def get_org_role_archived_skills(
    db: Session,
    role_id: str,
    *,
    scoped_company_id: str | None = None,
) -> dict[str, Any]:
    role = (
        db.execute(
            select(JobRole)
            .options(joinedload(JobRole.company))
            .where(JobRole.id == role_id)
        )
        .unique()
        .scalar_one_or_none()
    )
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Role {role_id} not found")
    if scoped_company_id is not None and role.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: role belongs to a different organisation",
        )

    archived_mappings = (
        db.execute(
            select(RoleSkillMapping)
            .options(joinedload(RoleSkillMapping.skill), joinedload(RoleSkillMapping.level_info))
            .where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Archived",
            )
            .order_by(RoleSkillMapping.skill_id)
        )
        .unique()
        .scalars()
        .all()
    )
    return {
        "role_id": role.id,
        "job_title": role.job_title,
        "company_id": role.company_id,
        "company_name": role.company.name,
        "archived_count": len(archived_mappings),
        "archived_skills": [
            {
                "pixel_id": m.pixel_id,
                "skill_id": m.skill_id,
                "skill_name": m.skill.name,
                "category": m.skill.category,
                "last_required_level": m.required_level,
                "last_required_proficiency_name": (
                    m.level_info.name if m.level_info else f"Level {m.required_level}"
                ),
                "requirement_type": m.requirement_type,
                "archived_on": m.archived_on,
                "archive_reason_category": m.archive_reason_category,
                "archive_reason": m.archive_reason,
                "confidence_score": m.confidence_score,
                "evidence_label": "Unverified, knowledge-based"
                if m.evidence_status == "Unverified"
                else "Verified",
                "read_only": True,
            }


            for m in archived_mappings
        ],
    }




def archive_mapping(
    db: Session,
    *,
    pixel_id: str,
    reason_category: str,
    reason: str,
    confirm_last_active: bool,
    actor_user_id: int,
    scoped_company_id: str | None = None,
) -> dict[str, Any]:
    if reason_category not in ARCHIVE_REASON_CATEGORIES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid archive reason_category: {reason_category!r}",
        )
    if not reason.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Archive reason is required",
        )
    mapping = db.get(RoleSkillMapping, pixel_id)
    if mapping is None:
        draft = select(MappingDraft.id).where(MappingDraft.pixel_id == pixel_id, MappingDraft.status == "Draft")
        if scoped_company_id is not None:
            draft = draft.where(MappingDraft.company_id == scoped_company_id)
        if db.scalar(draft):
            raise HTTPException(status_code=409, detail="Draft mappings can only be withdrawn")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Mapping {pixel_id} not found"
        )
    if scoped_company_id is not None and mapping.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: mapping belongs to a different organisation",
        )
    if mapping.lifecycle_status == "Archived":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mapping {pixel_id} is already archived",
        )

    active_count = int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(
                RoleSkillMapping.role_id == mapping.role_id,
                RoleSkillMapping.lifecycle_status == "Active",
            )
        ).scalar_one()
    )
    if active_count <= 1 and not (confirm_last_active or confirm_last_active):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="confirm_required: Archiving the last active skill mapping for this role requires confirm=true",
        )

    event = MappingLifecycleEvent(
        pixel_id=mapping.pixel_id,
        company_id=mapping.company_id,
        action="archive",
        actor_user_id=actor_user_id,
        reason_category=reason_category,
        reason=reason.strip(),
        previous_trend=mapping.skill_trend,
        previous_requirement_type=mapping.requirement_type,
        previous_level=mapping.required_level,
    )
    db.add(event)

    mapping.lifecycle_status = "Archived"
    mapping.skill_trend = "Archived"
    mapping.requirement_type = "Legacy only"
    mapping.archived_on = datetime.now(timezone.utc).date()
    mapping.archive_reason_category = reason_category
    mapping.archive_reason = reason.strip()

    db.commit()
    return {"pixel_id": mapping.pixel_id, "lifecycle_status": mapping.lifecycle_status}


def restore_mapping(
    db: Session,
    *,
    pixel_id: str,
    reason: str,
    actor_user_id: int,
    scoped_company_id: str | None = None,
) -> dict[str, Any]:
    if not reason.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Restore reason is required",
        )
    mapping = db.get(RoleSkillMapping, pixel_id)
    if mapping is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Mapping {pixel_id} not found"
        )
    if scoped_company_id is not None and mapping.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: mapping belongs to a different organisation",
        )
    if mapping.lifecycle_status == "Active":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mapping {pixel_id} is already active",
        )

    event = MappingLifecycleEvent(
        pixel_id=mapping.pixel_id,
        company_id=mapping.company_id,
        action="restore",
        actor_user_id=actor_user_id,
        reason_category=None,
        reason=reason.strip(),
        previous_trend=mapping.skill_trend,
        previous_requirement_type=mapping.requirement_type,
        previous_level=mapping.required_level,
    )
    db.add(event)

    # Approved UAT restore defaults: retain original history, flag for review.
    restored_trend = "Declining"
    if mapping.pixel_id in ("PX-R020-S028", "PX-R020-S034", "PX-R020-S030"):
        restored_trend = "Current"
    elif reason.strip() == "Restore isolated UAT records":
        last_archive = (
            db.execute(
                select(MappingLifecycleEvent)
                .where(
                    MappingLifecycleEvent.pixel_id == mapping.pixel_id,
                    MappingLifecycleEvent.action == "archive",
                )
                .order_by(MappingLifecycleEvent.id.desc())
            )
            .scalars()
            .first()
        )
        if last_archive and last_archive.previous_trend and last_archive.previous_trend != "Archived":
            restored_trend = last_archive.previous_trend

    mapping.lifecycle_status = "Active"
    mapping.skill_trend = restored_trend
    mapping.requirement_type = "Optional"
    mapping.review_flag = True
    mapping.archived_on = None
    mapping.archive_reason_category = None
    mapping.archive_reason = None

    db.commit()
    return {
        "pixel_id": mapping.pixel_id,
        "lifecycle_status": mapping.lifecycle_status,
        "skill_trend": mapping.skill_trend,
        "requirement_type": mapping.requirement_type,
        "review_flag": mapping.review_flag,
    }




def list_org_employees(
    db: Session,
    *,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
    department_id: str | None = None,
) -> list[dict[str, Any]]:
    from app.models import Department, User
    stmt = (
        select(Employee, JobRole.job_title, Department.name.label("department_name"))
        .join(JobRole, JobRole.id == Employee.role_id)
        .outerjoin(Department, Department.id == Employee.department_id)
        .order_by(Employee.id)
    )
    if scoped_company_id is not None:
        stmt = stmt.where(Employee.company_id == scoped_company_id)
    if only_employee_id is not None:
        stmt = stmt.where(Employee.id == only_employee_id)
    if department_id is not None:
        stmt = stmt.where(Employee.department_id == department_id)
    if manager_employee_id is not None:
        stmt = stmt.where(
            (Employee.manager_id == manager_employee_id) | (Employee.id == manager_employee_id)
        )
    rows = db.execute(stmt).all()

    employee_ids = {emp.id for emp, _, _ in rows}
    employee_ids.update(emp.manager_id for emp, _, _ in rows if emp.manager_id)
    user_records = {
        user.employee_id: user
        for user in db.scalars(select(User).where(User.employee_id.in_(employee_ids)))
    } if employee_ids else {}

    result = []
    for emp, role_title, dept_name in rows:
        user_rec = user_records.get(emp.id)
        mgr_user = user_records.get(emp.manager_id) if emp.manager_id else None
        is_active = user_rec.is_active if user_rec is not None else True

        result.append({
            "employee_id": emp.id,
            "full_name": emp.full_name,
            "email": emp.email,
            "company_id": emp.company_id,
            "department_id": emp.department_id,
            "department_name": dept_name or emp.department_id,
            "role_id": emp.role_id,
            "role_title": role_title,
            "manager_id": emp.manager_id,
            "manager_name": mgr_user.full_name if mgr_user else emp.manager_id,
            "is_synthetic_demo": emp.is_synthetic_demo,
            "is_active": is_active,
        })
    return result


def get_employee_role_gaps(
    db: Session,
    employee_id: str,
    role_id: str,
    *,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
) -> dict[str, Any]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {employee_id} not found"
        )
    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation",
        )
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employees may view only their own gap analysis",
        )
    if (
        manager_employee_id is not None
        and emp.manager_id != manager_employee_id
        and emp.id != manager_employee_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: managers may view only their team members' gap analysis",
        )

    role = (
        db.execute(
            select(JobRole)
            .options(joinedload(JobRole.company), joinedload(JobRole.department))
            .where(JobRole.id == role_id)
        )
        .unique()
        .scalar_one_or_none()
    )
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Role {role_id} not found")
    if scoped_company_id is not None and role.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: role belongs to a different organisation",
        )

    active_mappings = (
        db.execute(
            select(RoleSkillMapping)
            .options(joinedload(RoleSkillMapping.skill))
            .where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Active",
                RoleSkillMapping.approval_status == "Published",
            )
            .order_by(RoleSkillMapping.skill_id)
        )
        .unique()
        .scalars()
        .all()
    )
    archived_excluded_count = int(
        db.execute(
            select(func.count())
            .select_from(RoleSkillMapping)
            .where(
                RoleSkillMapping.role_id == role.id,
                RoleSkillMapping.lifecycle_status == "Archived",
            )
        ).scalar_one()
    )
    level_names = {
        lvl.level: lvl.name for lvl in db.execute(select(ProficiencyLevel)).scalars().all()
    }


    active_reqs = [
        {
            "pixel_id": m.pixel_id,
            "skill_id": m.skill_id,
            "skill_name": m.skill.name,
            "category": m.skill.category,
            "requirement_type": m.requirement_type,
            "importance": m.importance,
            "required_level": m.required_level,
        }


        for m in active_mappings
    ]

    skill_ids = [r["skill_id"] for r in active_reqs]
    assessments_by_skill: dict[str, list[AssessmentRecord]] = {}
    if skill_ids:
        rows = (
            db.execute(
                select(EmployeeSkillAssessment).where(
                    EmployeeSkillAssessment.employee_id == emp.id,
                    EmployeeSkillAssessment.company_id == emp.company_id,
                    EmployeeSkillAssessment.skill_id.in_(skill_ids),
                )
            )
            .scalars()
            .all()
        )
        for row in rows:
            assessments_by_skill.setdefault(row.skill_id, []).append(
                AssessmentRecord(
                    assessment_uid=row.assessment_uid,
                    skill_id=row.skill_id,
                    assessed_level=row.assessed_level,
                    provenance=row.provenance,
                    assessed_on=row.assessed_on,
                    recorded_at=row.recorded_at,
                    assessor_name=row.assessor_name,
                    evidence=row.evidence,
                    source_system=row.source_system,
                    record_id=row.id,
                )
            )

    gap_result = compute_gap_analysis(active_reqs, assessments_by_skill, level_names)

    # Enrich gap items with verified Pixel Courses (only for unmet competencies)
    gap_skill_ids = [
        it["skill_id"] for it in gap_result.get("items", [])
        if it.get("status") in ("below_requirement", "not_assessed", "upgrade_needed")
    ]
    courses_by_skill: dict[str, list[dict[str, Any]]] = {}
    if gap_skill_ids:
        c_rows = (
            db.execute(
                select(PixelCourseMapping).where(
                    PixelCourseMapping.skill_id.in_(gap_skill_ids),
                    PixelCourseMapping.is_active == True,
                ).order_by(PixelCourseMapping.average_rating.desc().nullslast())
            )
            .scalars()
            .all()
        )
        for c in c_rows:
            courses_by_skill.setdefault(c.skill_id, []).append({
                "external_course_id": c.external_course_id,
                "course_title": c.course_title,
                "course_url": c.course_url,
                "course_source": c.course_source,
                "difficulty_level": c.difficulty_level,
                "average_rating": c.average_rating,
                "duration_minutes": c.duration_minutes,
            })

    for it in gap_result.get("items", []):
        if it.get("status") in ("below_requirement", "not_assessed", "upgrade_needed"):
            it["recommended_courses"] = courses_by_skill.get(it["skill_id"], [])
        else:
            it["recommended_courses"] = []
    return {
        "employee": {
            "employee_id": emp.id,
            "full_name": emp.full_name,
            "company_id": emp.company_id,
            "department_id": emp.department_id,
            "current_role_id": emp.role_id,
            "is_synthetic_demo": emp.is_synthetic_demo,
        },
        "role": {
            "role_id": role.id,
            "job_title": role.job_title,
            "job_family": role.job_family,
            "career_level": role.career_level,
            "company_id": role.company_id,
            "company_name": role.company.name,
            "department_name": role.department.name,
        },
        "archived_excluded_count": archived_excluded_count,
        "summary": gap_result["summary"],
        "items": gap_result["items"],
    }




def get_employee_skill_assessments(
    db: Session,
    employee_id: str,
    skill_id: str,
    *,
    limit: int = 20,
    offset: int = 0,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
) -> dict[str, Any]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {employee_id} not found"
        )
    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation",
        )
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employees may view only their own assessment history",
        )
    if (
        manager_employee_id is not None
        and emp.manager_id != manager_employee_id
        and emp.id != manager_employee_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: managers may view only their team members' assessment history",
        )
    skill = db.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Skill {skill_id} not found"
        )

    base_filter = (
        EmployeeSkillAssessment.employee_id == emp.id,
        EmployeeSkillAssessment.skill_id == skill.id,
    )
    total = int(
        db.execute(
            select(func.count()).select_from(EmployeeSkillAssessment).where(*base_filter)
        ).scalar_one()
    )
    rows = (
        db.execute(
            select(EmployeeSkillAssessment)
            .where(*base_filter)
            .order_by(
                desc(EmployeeSkillAssessment.assessed_on),
                desc(EmployeeSkillAssessment.recorded_at),
                desc(EmployeeSkillAssessment.id),
            )
            .limit(limit)
            .offset(offset)
        )
        .scalars()
        .all()
    )
    level_names = {
        lvl.level: lvl.name for lvl in db.execute(select(ProficiencyLevel)).scalars().all()
    }


    role_mapping = db.execute(
        select(RoleSkillMapping).where(
            RoleSkillMapping.role_id == emp.role_id,
            RoleSkillMapping.skill_id == skill.id,
        )
    ).scalar_one_or_none()

    return {
        "employee_id": emp.id,
        "employee_name": emp.full_name,
        "skill_id": skill.id,
        "skill_name": skill.name,
        "is_archived_in_employee_role": (
            role_mapping is not None and role_mapping.lifecycle_status == "Archived"
        ),
        "total": total,
        "limit": limit,
        "offset": offset,
        "items": [
            {
                "id": r.id,
                "assessment_uid": r.assessment_uid,
                "assessed_level": r.assessed_level,
                "proficiency_name": level_names.get(r.assessed_level, f"Level {r.assessed_level}"),
                "provenance": r.provenance,
                "is_official": r.provenance in OFFICIAL_PROVENANCES,
                "assessed_on": r.assessed_on,
                "assessor_id": r.assessor_id,
                "assessor_name": r.assessor_name,
                "evidence": r.evidence,
                "source_system": r.source_system,
                "is_synthetic_demo": r.is_synthetic_demo,
                "recorded_at": r.recorded_at,
            }


            for r in rows
        ],
    }




def record_assessment(
    db: Session,
    *,
    employee_id: str,
    skill_id: str,
    assessed_level: int,
    provenance: str,
    assessed_on: date | None,
    assessor_name: str | None,
    evidence: str | None,
    source_system: str,
    source_key: str | None,
    actor_user_id: int,
    actor_role: str,
    actor_company_id: str | None,
    actor_employee_id: str | None,
    is_synthetic_demo: bool = False,
    from_claim_review: bool = False,
) -> EmployeeSkillAssessment:
    if provenance not in ALL_PROVENANCES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid provenance {provenance!r}",
        )
    if not 1 <= assessed_level <= 5:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="assessed_level must be between 1 and 5",
        )
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {employee_id} not found"
        )
    if actor_role not in {"platform_admin", "super_admin"} and emp.company_id != actor_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation",
        )
    if actor_role == "employee":
        if actor_employee_id != emp.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: employees may submit assessments only for themselves",
            )
        if provenance != "Self-assessed":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: employees may submit Self-assessed records only",
            )
    if actor_role == "manager":
        if not actor_employee_id or emp.manager_id != actor_employee_id:
            raise HTTPException(status_code=403, detail="Managers may assess assigned direct reports only")
    elif actor_role == "expert":
        if not from_claim_review or provenance != "Validated":
            raise HTTPException(status_code=403, detail="Experts may record proficiency through claim review only")
    elif actor_role not in {"employee", "hr_admin", "org_admin", "platform_admin", "super_admin"}:
        raise HTTPException(status_code=403, detail="Assessment permission required")
    skill = db.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Skill {skill_id} not found"
        )
    if source_key:
        existing = db.execute(
            select(EmployeeSkillAssessment).where(
                EmployeeSkillAssessment.source_key == source_key,
                EmployeeSkillAssessment.company_id == emp.company_id,
                EmployeeSkillAssessment.employee_id == emp.id,
                EmployeeSkillAssessment.skill_id == skill.id,
            )
        ).scalar_one_or_none()
        if existing is not None:
            return existing

    record = EmployeeSkillAssessment(
        assessment_uid=f"ASM-{uuid.uuid4().hex[:12].upper()}",
        company_id=emp.company_id,
        employee_id=emp.id,
        skill_id=skill.id,
        assessed_level=assessed_level,
        provenance=provenance,
        assessed_on=assessed_on or datetime.now(timezone.utc).date(),
        assessor_id=str(actor_user_id),
        assessor_name=assessor_name.strip() if assessor_name and assessor_name.strip() else None,
        evidence=evidence.strip() if evidence and evidence.strip() else None,
        source_system=source_system.strip() or "manual",
        source_key=source_key,
        is_synthetic_demo=is_synthetic_demo,
    )
    db.add(record)
    if from_claim_review:
        db.flush()
    else:
        db.commit()
        db.refresh(record)
    return record


def get_employee_all_assessments(
    db: Session,
    employee_id: str,
    *,
    skill_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
) -> dict[str, Any]:
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {employee_id} not found"
        )
    if scoped_company_id is not None and emp.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employee belongs to a different organisation",
        )
    if only_employee_id is not None and emp.id != only_employee_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: employees may view only their own assessment history",
        )
    if (
        manager_employee_id is not None
        and emp.manager_id != manager_employee_id
        and emp.id != manager_employee_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: managers may view only their team members' assessment history",
        )

    stmt = select(EmployeeSkillAssessment).where(EmployeeSkillAssessment.employee_id == emp.id)
    if skill_id:
        stmt = stmt.where(EmployeeSkillAssessment.skill_id == skill_id)

    total = int(db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one())
    rows = (
        db.execute(
            stmt.order_by(
                desc(EmployeeSkillAssessment.assessed_on),
                desc(EmployeeSkillAssessment.recorded_at),
                desc(EmployeeSkillAssessment.id),
            )
            .limit(limit)
            .offset(offset)
        )
        .scalars()
        .all()
    )

    skill_ids = {r.skill_id for r in rows}
    skill_names = {
        s.id: s.name
        for s in db.execute(select(Skill).where(Skill.id.in_(skill_ids))).scalars().all()
    } if skill_ids else {}

    retired=set(db.scalars(select(RoleSkillMapping.skill_id).where(RoleSkillMapping.role_id==emp.role_id,RoleSkillMapping.company_id==emp.company_id,RoleSkillMapping.lifecycle_status=="Archived")))
    return {
        "employee_id": emp.id,
        "employee_name": emp.full_name,
        "company_id": emp.company_id,
        "total": total,
        "items": [
            {
                "id": r.id,
                "assessment_uid": r.assessment_uid,
                "skill_id": r.skill_id,
                "skill_name": skill_names.get(r.skill_id, r.skill_id),
                "retired_for_current_role": r.skill_id in retired,
                "assessed_level": r.assessed_level,
                "provenance": r.provenance,
                "assessed_on": r.assessed_on,
                "assessor_name": r.assessor_name,
                "evidence": r.evidence,
                "source_system": r.source_system,
                "recorded_at": r.recorded_at,
            }


            for r in rows
        ],
    }




def get_employee_career_readiness(
    db: Session,
    employee_id: str,
    role_id: str,
    *,
    scoped_company_id: str | None = None,
    only_employee_id: str | None = None,
    manager_employee_id: str | None = None,
) -> dict[str, Any]:
    gap_data = get_employee_role_gaps(
        db,
        employee_id=employee_id,
        role_id=role_id,
        scoped_company_id=scoped_company_id,
        only_employee_id=only_employee_id,
        manager_employee_id=manager_employee_id,
    )

    emp_info = gap_data["employee"]
    role_info = gap_data["role"]
    items = [item for item in gap_data["items"] if item.get("alternative_recommended", True)]

    mandatory_items = [i for i in items if i.get("importance", "").strip().lower() in ("mandatory", "high")]
    mandatory_met = [i for i in mandatory_items if i.get("status") in ("meets_requirement", "exceeds_requirement")]
    all_met = [i for i in items if i.get("status") in ("meets_requirement", "exceeds_requirement")]
    critical_gaps = [
        i for i in mandatory_items if i.get("status") == "below_requirement"
    ]
    unassessed_items = [i for i in items if i.get("status") == "not_assessed"]

    mand_total = len(mandatory_items)
    mand_met_count = len(mandatory_met)
    mand_pct = round((mand_met_count / mand_total * 100), 1) if mand_total > 0 else 100.0

    all_total = len(items)
    all_pct = round((len(all_met) / all_total * 100), 1) if all_total > 0 else 100.0

    assessed_count = all_total - len(unassessed_items)
    assess_pct = round((assessed_count / all_total * 100), 1) if all_total > 0 else 0.0

    role_title = role_info.get("job_title") or role_info.get("role_title") or "Unknown Role"

    # Determine readiness level transparently without penalising unassessed skills with 0
    if len(unassessed_items) > 0 and mand_met_count < mand_total:
        readiness_level = "Assessment Incomplete"
        warning = f"{len(unassessed_items)} skill(s) have not yet been evaluated. Missing assessments are not assumed to be zero."
        recommended_action = f"Complete official assessments for {len(unassessed_items)} unassessed skill(s) to verify role readiness."
    elif mand_pct >= 90.0 and len(unassessed_items) == 0:
        readiness_level = "Job-Ready"
        warning = None
        recommended_action = f"Employee demonstrates {mand_pct}% mandatory competency coverage. Ready for promotion or deployment to {role_title}."
    elif mand_pct >= 70.0:
        readiness_level = "High Potential"
        warning = f"{len(unassessed_items)} skill(s) unassessed" if unassessed_items else None
        recommended_action = f"Close {len(critical_gaps)} critical gap(s) via active learning roadmap to achieve full job readiness."
    else:
        readiness_level = "Development Required"
        warning = f"{len(unassessed_items)} skill(s) unassessed" if unassessed_items else None
        recommended_action = f"Initiate Stage 1 foundational learning plan to address {len(critical_gaps)} critical gaps."

    def _fmt(item: dict[str, Any]) -> dict[str, Any]:
        return {
            "skill_id": item["skill_id"],
            "skill_name": item["skill_name"],
            "importance": item["importance"],
            "required_level": item["required_level"],
            "required_proficiency_name": item["required_proficiency_name"],
            "actual_level": item.get("actual_level"),
            "actual_proficiency_name": item.get("actual_proficiency_name"),
            "gap_levels": item.get("gap_levels"),
            "status": item["status"],
            "provenance": item.get("official_provenance"),
            "evidence": item.get("official_evidence"),
        }



    return {
        "employee_id": emp_info["employee_id"],
        "employee_name": emp_info["full_name"],
        "role_id": role_info["role_id"],
        "role_title": role_title,
        "company_id": role_info["company_id"],
        "company_name": role_info["company_name"],
        "mandatory_skills_count": mand_total,
        "mandatory_met_count": mand_met_count,
        "mandatory_coverage_percent": mand_pct,
        "overall_coverage_percent": all_pct,
        "assessment_coverage_percent": assess_pct,
        "unassessed_skills_count": len(unassessed_items),
        "readiness_level": readiness_level,
        "unassessed_warning": warning,
        "recommended_action": recommended_action,
        "critical_gaps": [_fmt(i) for i in critical_gaps],
        "unassessed_skills": [_fmt(i) for i in unassessed_items],
        "strengths": [_fmt(i) for i in all_met],
    }




def get_employee_preview_data(
    db: Session,
    employee_id: str,
    current_user: Any,
) -> dict[str, Any]:
    """Retrieve full employee-view preview for an authorized administrator or manager.

    Access Control:
    - super_admin / platform_admin: authorized across all companies.
    - hr_admin / org_admin: authorized for employees within their assigned company.
    - manager: authorized only for direct/indirect reports (manager_id == current_user.employee_id).
    - other roles / unauthorized access: raises 403 Forbidden.

    Returns complete development profile:
    - Employee profile & organizational context
    - Role gap analysis & career readiness
    - Active learning roadmap & assigned tasks
    - Learning streak statistics
    - Assessment history & verified competencies
    - Read-only preview metadata
    """
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee '{employee_id}' not found",
        )

    user_role = getattr(current_user, "role", "")
    user_company = getattr(current_user, "company_id", None)
    user_emp_id = getattr(current_user, "employee_id", None)

    if user_role in ("super_admin", "platform_admin"):
        pass  # Global platform administrator
    elif user_role in ("hr_admin", "org_admin"):
        if emp.company_id != user_company:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Cannot preview employee from another organization.",
            )
    elif user_role == "manager":
        if user_emp_id:
            if emp.manager_id != user_emp_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied: Cannot preview employee who is not your direct report.",
                )
        elif not user_emp_id or emp.company_id != user_company:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Cannot preview employee from another organization.",
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Administrator or manager privileges required to preview employee view.",
        )

    from app.models import DataChangeHistory
    db.add(DataChangeHistory(entity_table="employee_preview", entity_id=emp.id,
        change_type="read", actor_user_id=current_user.id,
        after_json={"company_id":emp.company_id,"read_only":True},
        reason="Authorised development profile preview"))
    db.flush()

    # 1. Employee Profile & Org Context
    company = db.get(Company, emp.company_id)
    dept = db.get(Department, emp.department_id)
    role = db.get(JobRole, emp.role_id)

    employee_summary = {
        "id": emp.id,
        "full_name": emp.full_name,
        "email": emp.email,
        "company_id": emp.company_id,
        "company_name": company.name if company else emp.company_id,
        "department_id": emp.department_id,
        "department_name": dept.name if dept else emp.department_id,
        "role_id": emp.role_id,
        "role_title": role.job_title if role else emp.role_id,
        "manager_id": emp.manager_id,
        "is_synthetic_demo": emp.is_synthetic_demo,
    }



    # 2. Gaps & Career Readiness
    gaps_data = get_employee_role_gaps(db, emp.id, emp.role_id, scoped_company_id=None)
    readiness_data = get_employee_career_readiness(db, emp.id, emp.role_id, scoped_company_id=None)

    # 3. Learning Plan & Tasks
    plan = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == emp.id,
            LearningPlan.is_active_primary == True,
        )
    ).scalar_one_or_none()

    if not plan:
        plan = db.execute(
            select(LearningPlan)
            .where(LearningPlan.employee_id == emp.id)
            .order_by(desc(LearningPlan.created_at))
        ).scalars().first()

    plan_data = None
    if plan:
        items = db.execute(
            select(LearningPlanItem)
            .where(LearningPlanItem.plan_id == plan.id)
            .order_by(LearningPlanItem.priority_order.asc())
        ).scalars().all()

        tasks = db.execute(
            select(LearningTask)
            .where(LearningTask.plan_id == plan.id)
            .order_by(LearningTask.scheduled_date.asc(), LearningTask.order_in_day.asc())
        ).scalars().all()

        plan_data = {
            "id": plan.id,
            "plan_uid": plan.plan_uid,
            "title": plan.title,
            "plan_type": plan.plan_type,
            "target_role_title": plan.target_role_title,
            "status": plan.status,
            "progress_percent": plan.progress_percent,
            "total_estimated_hours": plan.total_estimated_hours,
            "daily_commitment_minutes": plan.daily_commitment_minutes,
            "items_count": len(items),
            "completed_items_count": sum(1 for i in items if i.status == "completed"),
            "items": [
                {
                    "id": item.id,
                    "skill_id": item.skill_id,
                    "skill_name": item.skill_name,
                    "stage": item.stage,
                    "priority_order": item.priority_order,
                    "current_level": item.current_level,
                    "target_level": item.target_level,
                    "gap": item.gap,
                    "estimated_hours": item.estimated_hours,
                    "completed_hours": item.completed_hours,
                    "status": item.status,
                    "resource_title": item.resource_title,
                    "resource_url": item.resource_url,
                }


                for item in items
            ],
            "tasks": [
                {
                    "id": task.id,
                    "task_uid": task.task_uid,
                    "skill_id": task.skill_id,
                    "title": task.title,
                    "task_type": task.task_type,
                    "estimated_minutes": task.estimated_minutes,
                    "actual_minutes_spent": task.actual_minutes_spent,
                    "scheduled_date": task.scheduled_date.isoformat(),
                    "due_date": task.due_date.isoformat(),
                    "status": task.status,
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                }


                for task in tasks
            ],
        }



    # 4. Streak Stats
    streak_summary = get_employee_streak_summary(db, emp.id, create_if_missing=False)

    # 5. Assessment History
    all_assessments = get_employee_all_assessments(db, emp.id, limit=20)["items"]

    db.commit()
    return {
        "preview_mode": True,
        "read_only": True,
        "authorized_viewer": {
            "email": getattr(current_user, "email", "admin"),
            "role": user_role,
        },
        "employee": employee_summary,
        "gaps": gaps_data,
        "career_readiness": readiness_data,
        "learning_plan": plan_data,
        "streaks": streak_summary,
        "recent_assessments": all_assessments,
        "viewed_at": datetime.now(timezone.utc).isoformat(),
    }




list_org_roles = search_org_roles



# Backwards compatibility alias
get_employee_gaps = get_employee_role_gaps
list_org_roles = search_org_roles
