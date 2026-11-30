"""API Endpoints for Career Mobility Hub (CM-01 through CM-16)."""

from __future__ import annotations

import uuid
from typing import Any
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.database import get_db
from app.models import (
    Company,
    JobRole,
    Employee,
    User,
    CareerPath,
    CareerPathSuggestion,
    CompanyMobilitySettings,
    EmployeeCareerAspiration,
    CareerMoveDecision,
    DataChangeHistory,
    DepartmentProfile,
    UserNotification,
    WorkforcePlan,
    WorkforcePlanRole,
)
from app.schemas import (
    RoleComparisonMetricsOut,
    CompanyMobilitySettingsOut,
    CompanyMobilitySettingsUpdate,
    CareerPathCreate,
    CareerPathUpdate,
    CareerPathOut,
    CareerPathSuggestionOut,
    EmployeeReadinessOut,
    EmployeeCareerAspirationCreate,
    EmployeeCareerAspirationOut,
    CareerMoveDecisionCreate,
    CareerMoveDecisionAction,
    CareerMoveDecisionOut,
)
from app.services.career_mobility_engine import (
    compare_roles,
    calculate_employee_readiness,
    get_or_create_mobility_settings,
    suggest_candidate_career_paths,
    create_learning_plan_from_readiness_gaps,
    create_career_move_proposal,
    get_related_roles,
    CAREER_LEVEL_RANKS,
)
from app.services.workforce_planning_engine import calculate_workforce_plan

router = APIRouter(prefix="/mobility", tags=["Career Mobility"])


def _company(user, requested=None):
    scope=get_scoped_company_id(user)
    if scope and requested and requested!=scope:raise HTTPException(404,"Organisation not found")
    result=scope or requested
    if not result:raise HTTPException(422,"Select an organisation explicitly")
    return result


def _tenant(user, company_id):
    scope=get_scoped_company_id(user)
    if scope and scope!=company_id:raise HTTPException(404,"Record not found")


def _employee(db,user,employee_id,owner=False,private=False,reason=None,target_role_id=None):
    emp=db.get(Employee,employee_id)
    if not emp:raise HTTPException(404,"Employee not found")
    _tenant(user,emp.company_id)
    own = user.employee_id == employee_id
    if owner and not own:raise HTTPException(403,"Only the employee can change their aspirations")
    if user.role=="employee" and not own:raise HTTPException(403,"Access denied")
    if user.role=="manager" and not own:
        if not user.employee_id or emp.manager_id!=user.employee_id:raise HTTPException(403,"Assigned team access only")
        if private and not db.scalar(select(EmployeeCareerAspiration.id).where(EmployeeCareerAspiration.employee_id==employee_id,EmployeeCareerAspiration.shared_with_manager==True,*([EmployeeCareerAspiration.target_role_id==target_role_id] if target_role_id else [])).limit(1)):
            raise HTTPException(403,"Employee has not shared career information")
    if user.role == "dept_head" and not own:
        department_head = db.get(Employee, user.employee_id) if user.employee_id else None
        if (
            not department_head
            or department_head.company_id != emp.company_id
            or department_head.department_id != emp.department_id
        ):
            raise HTTPException(403, "Assigned department access only")
    if private and not own and user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(403, "Individual career information is restricted")
    if private and not own and user.role in ("hr_admin","org_admin","platform_admin","super_admin"):
        if not reason or len(reason.strip())<3:raise HTTPException(403,"A reason is required to access individual career information")
        from app.models import DataChangeHistory
        db.add(DataChangeHistory(entity_table="career_information_access",entity_id=employee_id,change_type="read",actor_user_id=user.id,reason=reason.strip(),after_json={"company_id":emp.company_id}))
        db.commit()
    return emp


# ---------------------------------------------------------------------------
# 1. Role Comparison Metrics (CM-05, CM-06, CM-07)
# ---------------------------------------------------------------------------


@router.get("/compare", response_model=RoleComparisonMetricsOut)
def get_role_comparison(
    source_role_id: str = Query(..., description="Source role ID"),
    target_role_id: str = Query(..., description="Target role ID"),
    company_id: str | None = Query(None, description="Optional company ID scope"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Compare any two published roles with Section 16.4 metrics and difficulty classification."""
    user_company = _company(current_user,company_id)
    try:
        return compare_roles(db, source_role_id, target_role_id, user_company)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/move")
def get_mobility_move(
    from_role_id: str | None = Query(None, alias="from", description="Source role ID"),
    to_role_id: str | None = Query(None, alias="to", description="Target role ID"),
    mandatory_only: bool = Query(False, description="Filter to Mandatory requirements only"),
    include_archived: bool = Query(False, description="Include archived mappings (requires archive:read)"),
    company_id: str | None = Query(None, description="Optional company scope"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Move planner API endpoint matching Section 16.4 and spec F9."""
    from app.models import RoleSkillMapping, Skill, JobRole
    user_company = _company(current_user, company_id)

    roles_query = db.query(JobRole)
    if user_company:
        roles_query = roles_query.filter(JobRole.company_id == user_company)
    roles = roles_query.order_by(JobRole.job_title).all()

    if len(roles) < 2:
        return {"roles": [{"id": r.id, "title": r.job_title} for r in roles], "empty": True}

    from_id = from_role_id or roles[0].id
    from_role = next((r for r in roles if r.id == from_id), roles[0])

    mapping_query = (
        db.query(RoleSkillMapping, Skill)
        .join(Skill, Skill.id == RoleSkillMapping.skill_id)
        .filter(
            RoleSkillMapping.lifecycle_status == "Active",
            RoleSkillMapping.approval_status == "Published",
        )
    )
    if user_company:
        mapping_query = mapping_query.filter(RoleSkillMapping.company_id == user_company)
    all_mappings = mapping_query.all()

    req_by_role: dict[str, list[dict]] = {}
    for m, s in all_mappings:
        req_by_role.setdefault(m.role_id, []).append({
            "skill_id": m.skill_id,
            "skill_name": s.name,
            "category": s.category,
            "required_level": m.required_level,
            "requirement_type": m.requirement_type,
            "importance": m.importance,
            "pixel_id": m.pixel_id,
            "trend": m.skill_trend,
        })

    w_trend = {"Emerging": 1.0, "Current": 0.75, "Declining": 0.25}
    def calc_fpi(r_id: str) -> int:
        ms = req_by_role.get(r_id, [])
        if mandatory_only:
            ms = [m for m in ms if m["requirement_type"] == "Mandatory"]
        if not ms:
            return 0
        return round(100.0 * sum(w_trend.get(m["trend"], 0.75) for m in ms) / len(ms))

    nearest = []
    for r in roles:
        if r.id == from_role.id:
            continue
        try:
            comp = compare_roles(db, from_role.id, r.id, user_company)
            nearest.append({
                "id": r.id,
                "title": r.job_title,
                "overlap": comp.skill_overlap_percent,
                "difficulty": comp.difficulty,
                "new_skills": comp.new_skills_count,
                "level_points": comp.level_points_to_close,
            })
        except Exception:
            continue

    nearest.sort(key=lambda x: (-x["overlap"], x["level_points"]))
    nearest_7 = nearest[:7]

    to_id = to_role_id or (nearest_7[0]["id"] if nearest_7 else next((r.id for r in roles if r.id != from_role.id), roles[1].id))
    to_role = next((r for r in roles if r.id == to_id), roles[1])

    comp_res = compare_roles(db, from_role.id, to_role.id, user_company)

    from_skills = req_by_role.get(from_role.id, [])
    to_skills = req_by_role.get(to_role.id, [])
    if mandatory_only:
        from_skills = [s for s in from_skills if s["requirement_type"] == "Mandatory"]
        to_skills = [s for s in to_skills if s["requirement_type"] == "Mandatory"]

    to_skill_ids = {s["skill_id"] for s in to_skills}
    from_skill_map = {s["skill_id"]: s for s in from_skills}

    lines = []
    for ts in to_skills:
        fs = from_skill_map.get(ts["skill_id"])
        source_lvl = fs["required_level"] if fs else 0
        target_lvl = ts["required_level"]
        pts = max(0, target_lvl - source_lvl)
        kind = "new" if fs is None else ("higher" if pts > 0 else "same_or_lower")
        lines.append({
            "skill_id": ts["skill_id"],
            "skill_name": ts["skill_name"],
            "category": ts["category"],
            "pixel_id": ts["pixel_id"],
            "trend": ts["trend"],
            "requirement_type": ts["requirement_type"],
            "source_level": source_lvl,
            "target_level": target_lvl,
            "points": pts,
            "kind": kind,
        })
    lines.sort(key=lambda l: (-l["points"], l["skill_name"]))

    shed = [
        {"skill_id": s["skill_id"], "skill_name": s["skill_name"], "level": s["required_level"], "trend": s["trend"]}
        for s in from_skills if s["skill_id"] not in to_skill_ids
    ]

    all_cats = sorted(list({s["category"] for s in from_skills + to_skills if s.get("category")}))
    def fingerprint(skill_list: list[dict]) -> list[int]:
        res = []
        for c in all_cats:
            lvls = [s["required_level"] for s in skill_list if s.get("category") == c]
            res.append(max(lvls) if lvls else 0)
        return res

    emerging_gained = sum(1 for l in lines if l["kind"] == "new" and l["trend"] == "Emerging")
    declining_shed = sum(1 for s in shed if s["trend"] == "Declining")

    def _parse_level(lvl: str | None) -> int:
        if not lvl:
            return 0
        s = "".join(c for c in str(lvl) if c.isdigit())
        return int(s) if s else 0

    level_change = _parse_level(to_role.career_level) - _parse_level(from_role.career_level)

    existing_path = db.query(CareerPath).filter(
        CareerPath.from_role_id == from_role.id,
        CareerPath.to_role_id == to_role.id,
    ).first()
    defined_path = existing_path is not None and existing_path.status == "Published"

    archived_list: list[dict] = []
    if include_archived:
        from app.auth import ROLE_PERMISSIONS
        user_perms = ROLE_PERMISSIONS.get(current_user.role, set())
        if "archive:read" not in user_perms and current_user.role not in ("super_admin", "platform_admin", "hr_admin", "org_admin"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission 'archive:read' required to view archived mappings",
            )
        archived_query = (
            db.query(RoleSkillMapping, Skill)
            .join(Skill, Skill.id == RoleSkillMapping.skill_id)
            .filter(
                RoleSkillMapping.lifecycle_status == "Archived",
                RoleSkillMapping.role_id.in_([from_role.id, to_role.id]),
            )
        )
        if user_company:
            archived_query = archived_query.filter(RoleSkillMapping.company_id == user_company)
        for am, ak in archived_query.all():
            archived_list.append({
                "pixel_id": am.pixel_id,
                "role_id": am.role_id,
                "skill_id": am.skill_id,
                "skill_name": ak.name,
                "archived_reason": am.archived_reason,
                "archived_at": am.archived_at.isoformat() if am.archived_at else None,
            })

    result_data = {
        "roles": [{"id": r.id, "title": r.job_title} for r in roles],
        "from": {"id": from_role.id, "title": from_role.job_title, "career_level": from_role.career_level},
        "to": {"id": to_role.id, "title": to_role.job_title, "career_level": to_role.career_level},
        "level_change": level_change,
        "defined_path": defined_path,
        "has_defined_path": defined_path,
        "mandatory_only": mandatory_only,
        "overlap_percent": comp_res.skill_overlap_percent,
        "difficulty": comp_res.difficulty,
        "new_skills_count": comp_res.new_skills_count,
        "level_points_to_close": comp_res.level_points_to_close,
        "fpi": {
            "from": calc_fpi(from_role.id),
            "to": calc_fpi(to_role.id),
        },
        "emerging_gained": emerging_gained,
        "declining_shed": declining_shed,
        "fingerprint": {
            "categories": all_cats,
            "from": fingerprint(from_skills),
            "to": fingerprint(to_skills),
        },
        "nearest": nearest_7,
        "lines": lines,
        "shed": shed,
    }
    if include_archived:
        result_data["archived"] = archived_list
    return result_data


# ---------------------------------------------------------------------------
# 2. Company Mobility Settings (CM-07, CM-13)
# ---------------------------------------------------------------------------


@router.get("/settings", response_model=CompanyMobilitySettingsOut)
def get_company_settings(
    company_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    eff_company_id = _company(current_user,company_id)
    settings = get_or_create_mobility_settings(db, eff_company_id)
    return CompanyMobilitySettingsOut(
        company_id=settings.company_id,
        version=settings.version,
        low_new_skills_max=settings.low_new_skills_max,
        low_level_points_max=settings.low_level_points_max,
        medium_new_skills_max=settings.medium_new_skills_max,
        medium_level_points_max=settings.medium_level_points_max,
        count_self_assessed=settings.count_self_assessed,
        ready_now_percent=settings.ready_now_percent,
        ready_6_12_months_percent=settings.ready_6_12_months_percent,
        ready_12_24_months_percent=settings.ready_12_24_months_percent,
        mandatory_skills_only=settings.mandatory_skills_only,
        created_at=settings.created_at,
        updated_at=settings.updated_at,
    )


@router.put("/settings", response_model=CompanyMobilitySettingsOut)
def update_company_settings(
    payload: CompanyMobilitySettingsUpdate,
    company_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("platform_admin", "super_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")

    eff_company_id = _company(current_user,company_id)
    settings = get_or_create_mobility_settings(db, eff_company_id)

    for field, val in payload.model_dump(exclude_unset=True).items():
        setattr(settings, field, val)

    settings.version += 1
    settings.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(settings)

    return CompanyMobilitySettingsOut(
        company_id=settings.company_id,
        version=settings.version,
        low_new_skills_max=settings.low_new_skills_max,
        low_level_points_max=settings.low_level_points_max,
        medium_new_skills_max=settings.medium_new_skills_max,
        medium_level_points_max=settings.medium_level_points_max,
        count_self_assessed=settings.count_self_assessed,
        ready_now_percent=settings.ready_now_percent,
        ready_6_12_months_percent=settings.ready_6_12_months_percent,
        ready_12_24_months_percent=settings.ready_12_24_months_percent,
        mandatory_skills_only=settings.mandatory_skills_only,
        created_at=settings.created_at,
        updated_at=settings.updated_at,
    )


# ---------------------------------------------------------------------------
# 3. Career Paths CRUD & Governance (CM-01, CM-02, CM-03)
# ---------------------------------------------------------------------------


@router.get("/paths", response_model=list[CareerPathOut])
def list_career_paths(
    status_filter: str | None = Query(None, alias="status"),
    from_role_id: str | None = None,
    to_role_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    eff_company_id = _company(current_user)
    q = select(CareerPath).where(CareerPath.company_id == eff_company_id)

    if status_filter:
        q = q.where(CareerPath.status == status_filter)
    if from_role_id:
        q = q.where(CareerPath.from_role_id == from_role_id)
    if to_role_id:
        q = q.where(CareerPath.to_role_id == to_role_id)

    if current_user.role in ("employee","manager"):q=q.where(CareerPath.status=="Published")
    paths = db.execute(q.order_by(CareerPath.created_at.desc())).scalars().all()
    results = []
    for p in paths:
        from_r = db.execute(select(JobRole).where(JobRole.id == p.from_role_id)).scalar_one_or_none()
        to_r = db.execute(select(JobRole).where(JobRole.id == p.to_role_id)).scalar_one_or_none()
        results.append(
            CareerPathOut(
                id=p.id,
                company_id=p.company_id,
                from_role_id=p.from_role_id,
                from_role_title=from_r.job_title if from_r else p.from_role_id,
                to_role_id=p.to_role_id,
                to_role_title=to_r.job_title if to_r else p.to_role_id,
                movement_type=p.movement_type,
                level_change=p.level_change,
                typical_months_in_role=p.typical_months_in_role,
                extra_requirements=p.extra_requirements,
                approval_required=p.approval_required,
                status=p.status,
                version=p.version,
                review_flag=p.review_flag,
                archived_reason=p.archived_reason,
                created_at=p.created_at,
                updated_at=p.updated_at,
            )
        )
    return results


@router.post("/paths", response_model=CareerPathOut, status_code=status.HTTP_201_CREATED)
def create_career_path(
    payload: CareerPathCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("platform_admin", "super_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin permission required")

    from_role = db.execute(select(JobRole).where(JobRole.id == payload.from_role_id)).scalar_one_or_none()
    to_role = db.execute(select(JobRole).where(JobRole.id == payload.to_role_id)).scalar_one_or_none()

    if not from_role or not to_role:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Source or Target role not found")

    if from_role.company_id != to_role.company_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Roles must belong to the same organisation")

    _tenant(current_user,from_role.company_id)

    # Calculate level change
    s_rank = CAREER_LEVEL_RANKS.get(from_role.career_level.lower().strip(), 3)
    t_rank = CAREER_LEVEL_RANKS.get(to_role.career_level.lower().strip(), 3)
    level_change = t_rank - s_rank

    path_id = f"CP-{from_role.id}-{to_role.id}"
    existing = db.execute(select(CareerPath).where(CareerPath.id == path_id)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Path {path_id} already exists")

    path = CareerPath(
        id=path_id,
        company_id=from_role.company_id,
        from_role_id=from_role.id,
        to_role_id=to_role.id,
        movement_type=payload.movement_type,
        level_change=level_change,
        typical_months_in_role=payload.typical_months_in_role,
        extra_requirements=payload.extra_requirements or [],
        approval_required=payload.approval_required,
        status="Published" if payload.publish_now else "Draft",
        version=1,
        created_by_user_id=current_user.id,
    )
    db.add(path)
    db.commit()
    db.refresh(path)

    metrics = compare_roles(db, from_role.id, to_role.id, from_role.company_id)

    return CareerPathOut(
        id=path.id,
        company_id=path.company_id,
        from_role_id=path.from_role_id,
        from_role_title=from_role.job_title,
        to_role_id=path.to_role_id,
        to_role_title=to_role.job_title,
        movement_type=path.movement_type,
        level_change=path.level_change,
        typical_months_in_role=path.typical_months_in_role,
        extra_requirements=path.extra_requirements,
        approval_required=path.approval_required,
        status=path.status,
        version=path.version,
        review_flag=path.review_flag,
        archived_reason=path.archived_reason,
        created_at=path.created_at,
        updated_at=path.updated_at,
        metrics=metrics,
    )


@router.get("/paths/{path_id}", response_model=CareerPathOut)
def get_career_path(
    path_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    path = db.execute(select(CareerPath).where(CareerPath.id == path_id)).scalar_one_or_none()
    if not path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career path not found")
    _tenant(current_user,path.company_id)
    if current_user.role=="employee" and path.status!="Published":raise HTTPException(404,"Career path not found")

    from_r = db.execute(select(JobRole).where(JobRole.id == path.from_role_id)).scalar_one_or_none()
    to_r = db.execute(select(JobRole).where(JobRole.id == path.to_role_id)).scalar_one_or_none()
    metrics = compare_roles(db, path.from_role_id, path.to_role_id, path.company_id)

    return CareerPathOut(
        id=path.id,
        company_id=path.company_id,
        from_role_id=path.from_role_id,
        from_role_title=from_r.job_title if from_r else path.from_role_id,
        to_role_id=path.to_role_id,
        to_role_title=to_r.job_title if to_r else path.to_role_id,
        movement_type=path.movement_type,
        level_change=path.level_change,
        typical_months_in_role=path.typical_months_in_role,
        extra_requirements=path.extra_requirements,
        approval_required=path.approval_required,
        status=path.status,
        version=path.version,
        review_flag=path.review_flag,
        archived_reason=path.archived_reason,
        created_at=path.created_at,
        updated_at=path.updated_at,
        metrics=metrics,
    )


@router.post("/paths/{path_id}/publish", response_model=CareerPathOut)
def publish_career_path(
    path_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("platform_admin", "super_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin permission required")

    path = db.execute(select(CareerPath).where(CareerPath.id == path_id)).scalar_one_or_none()
    if not path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career path not found")
    _tenant(current_user,path.company_id)
    if current_user.role=="employee" and path.status!="Published":raise HTTPException(404,"Career path not found")

    path.status = "Published"
    path.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(path)

    from_r = db.execute(select(JobRole).where(JobRole.id == path.from_role_id)).scalar_one_or_none()
    to_r = db.execute(select(JobRole).where(JobRole.id == path.to_role_id)).scalar_one_or_none()

    return CareerPathOut(
        id=path.id,
        company_id=path.company_id,
        from_role_id=path.from_role_id,
        from_role_title=from_r.job_title if from_r else path.from_role_id,
        to_role_id=path.to_role_id,
        to_role_title=to_r.job_title if to_r else path.to_role_id,
        movement_type=path.movement_type,
        level_change=path.level_change,
        typical_months_in_role=path.typical_months_in_role,
        extra_requirements=path.extra_requirements,
        approval_required=path.approval_required,
        status=path.status,
        version=path.version,
        review_flag=path.review_flag,
        archived_reason=path.archived_reason,
        created_at=path.created_at,
        updated_at=path.updated_at,
    )


@router.post("/paths/{path_id}/archive", response_model=CareerPathOut)
def archive_career_path(
    path_id: str,
    reason: str = Query(..., description="Archival reason"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("platform_admin", "super_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin permission required")

    path = db.execute(select(CareerPath).where(CareerPath.id == path_id)).scalar_one_or_none()
    if not path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Career path not found")
    _tenant(current_user,path.company_id)
    if current_user.role=="employee" and path.status!="Published":raise HTTPException(404,"Career path not found")

    path.status = "Archived"
    path.archived_reason = reason
    path.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(path)

    from_r = db.execute(select(JobRole).where(JobRole.id == path.from_role_id)).scalar_one_or_none()
    to_r = db.execute(select(JobRole).where(JobRole.id == path.to_role_id)).scalar_one_or_none()

    return CareerPathOut(
        id=path.id,
        company_id=path.company_id,
        from_role_id=path.from_role_id,
        from_role_title=from_r.job_title if from_r else path.from_role_id,
        to_role_id=path.to_role_id,
        to_role_title=to_r.job_title if to_r else path.to_role_id,
        movement_type=path.movement_type,
        level_change=path.level_change,
        typical_months_in_role=path.typical_months_in_role,
        extra_requirements=path.extra_requirements,
        approval_required=path.approval_required,
        status=path.status,
        version=path.version,
        review_flag=path.review_flag,
        archived_reason=path.archived_reason,
        created_at=path.created_at,
        updated_at=path.updated_at,
    )


# ---------------------------------------------------------------------------
# 4. Candidate Path Suggestions (CM-04, RE-11)
# ---------------------------------------------------------------------------


@router.get("/roles/{role_id}/related")
def get_role_related_roles(
    role_id: str,
    limit: int = Query(default=10, ge=1, le=50),
    company_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve ranked related roles with explainable skill overlap, job family, seniority, and movement type."""
    eff_company_id = _company(current_user, company_id)
    try:
        return get_related_roles(db, role_id, company_id=eff_company_id, limit=limit)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.get("/suggestions", response_model=list[CareerPathSuggestionOut])
def list_path_suggestions(
    from_role_id: str | None = Query(None, description="Optional source role filter"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    eff_company_id = _company(current_user)
    stmt = select(CareerPathSuggestion).where(CareerPathSuggestion.company_id == eff_company_id)
    if from_role_id:
        stmt = stmt.where(CareerPathSuggestion.from_role_id == from_role_id)
    suggestions = db.execute(stmt).scalars().all()

    results = []
    for s in suggestions:
        from_r = db.execute(select(JobRole).where(JobRole.id == s.from_role_id)).scalar_one_or_none()
        to_r = db.execute(select(JobRole).where(JobRole.id == s.to_role_id)).scalar_one_or_none()
        results.append(
            CareerPathSuggestionOut(
                id=s.id,
                company_id=s.company_id,
                from_role_id=s.from_role_id,
                from_role_title=from_r.job_title if from_r else s.from_role_id,
                to_role_id=s.to_role_id,
                to_role_title=to_r.job_title if to_r else s.to_role_id,
                movement_type=s.movement_type,
                level_change=s.level_change,
                skill_overlap_percent=s.skill_overlap_percent,
                level_points_to_close=s.level_points_to_close,
                move_difficulty=s.move_difficulty,
                status=s.status,
            )
        )
    return results


@router.post("/suggestions/generate", response_model=list[CareerPathSuggestionOut])
def trigger_generate_suggestions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in ("platform_admin", "super_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin permission required")

    eff_company_id = _company(current_user)
    created = suggest_candidate_career_paths(db, eff_company_id)

    results = []
    for s in created:
        from_r = db.execute(select(JobRole).where(JobRole.id == s.from_role_id)).scalar_one_or_none()
        to_r = db.execute(select(JobRole).where(JobRole.id == s.to_role_id)).scalar_one_or_none()
        results.append(
            CareerPathSuggestionOut(
                id=s.id,
                company_id=s.company_id,
                from_role_id=s.from_role_id,
                from_role_title=from_r.job_title if from_r else s.from_role_id,
                to_role_id=s.to_role_id,
                to_role_title=to_r.job_title if to_r else s.to_role_id,
                movement_type=s.movement_type,
                level_change=s.level_change,
                skill_overlap_percent=s.skill_overlap_percent,
                level_points_to_close=s.level_points_to_close,
                move_difficulty=s.move_difficulty,
                status=s.status,
            )
        )
    return results


# ---------------------------------------------------------------------------
# 5. Employee Career Aspirations (CM-08 through CM-11)
# ---------------------------------------------------------------------------


@router.get("/aspirations", response_model=list[EmployeeCareerAspirationOut])
def get_aspirations(
    employee_id: str | None = None,
    reason: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve employee aspirations. Enforces CM-10 manager sharing privacy."""
    target_emp_id = employee_id or current_user.employee_id
    if not target_emp_id:
        return []

    emp = db.execute(select(Employee).where(Employee.id == target_emp_id)).scalar_one_or_none()
    if not emp:
        return []

    _employee(db,current_user,target_emp_id,private=True,reason=reason)

    # Scoping check
    is_own_request = current_user.employee_id == target_emp_id
    is_manager = current_user.role in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin")

    q = select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == target_emp_id)

    # CM-10: Managers only see aspirations after employee shares them!
    if not is_own_request and is_manager:
        q = q.where(EmployeeCareerAspiration.shared_with_manager == True)

    aspirations = db.execute(q).scalars().all()
    results = []

    for a in aspirations:
        target_role = db.execute(select(JobRole).where(JobRole.id == a.target_role_id)).scalar_one_or_none()
        readiness = calculate_employee_readiness(db, a.employee_id, a.target_role_id)
        results.append(
            EmployeeCareerAspirationOut(
                id=a.id,
                employee_id=a.employee_id,
                employee_name=emp.full_name,
                target_role_id=a.target_role_id,
                target_role_title=target_role.job_title if target_role else a.target_role_id,
                aspiration_type=a.aspiration_type,
                shared_with_manager=a.shared_with_manager,
                notes=a.notes,
                created_at=a.created_at,
                updated_at=a.updated_at,
                readiness=readiness,
            )
        )

    return results


@router.post("/aspirations", response_model=EmployeeCareerAspirationOut, status_code=status.HTTP_201_CREATED)
def create_or_update_aspiration(
    payload: EmployeeCareerAspirationCreate,
    employee_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    eff_emp_id = employee_id or current_user.employee_id
    if not eff_emp_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="An assigned employee account is required to record career aspirations")
    _employee(db,current_user,eff_emp_id,owner=True)
    emp = db.scalar(select(Employee).where(Employee.id == eff_emp_id).with_for_update())
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {eff_emp_id} not found")

    target_role = db.execute(select(JobRole).where(JobRole.id == payload.target_role_id)).scalar_one_or_none()
    if not target_role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Target role {payload.target_role_id} not found")

    _tenant(current_user,target_role.company_id)
    if target_role.company_id!=emp.company_id:raise HTTPException(404,"Target role not found")

    if payload.target_role_id == emp.role_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current assigned role cannot be selected as a career mobility aspiration. Choose an alternative target role.",
        )

    duplicate = db.scalar(select(EmployeeCareerAspiration.id).where(
        EmployeeCareerAspiration.employee_id == eff_emp_id,
        EmployeeCareerAspiration.target_role_id == target_role.id,
        EmployeeCareerAspiration.aspiration_type != payload.aspiration_type,
    ))
    if duplicate:
        raise HTTPException(409, "This role is already selected in the other career destination")

    # Upsert aspiration for this aspiration_type (PRIMARY / SECONDARY)
    existing = db.execute(
        select(EmployeeCareerAspiration).where(
            EmployeeCareerAspiration.employee_id == eff_emp_id,
            EmployeeCareerAspiration.aspiration_type == payload.aspiration_type,
        )
    ).scalar_one_or_none()

    if existing:
        existing.target_role_id = payload.target_role_id
        existing.shared_with_manager = payload.shared_with_manager
        existing.notes = payload.notes
        existing.updated_at = datetime.now(timezone.utc)
        aspiration = existing
    else:
        aspiration = EmployeeCareerAspiration(
            id=f"ASP-{uuid.uuid4().hex[:8].upper()}",
            employee_id=eff_emp_id,
            target_role_id=payload.target_role_id,
            aspiration_type=payload.aspiration_type,
            shared_with_manager=payload.shared_with_manager,
            notes=payload.notes,
        )
        db.add(aspiration)

    readiness = calculate_employee_readiness(db, eff_emp_id, target_role.id)
    if any(not skill.is_met for skill in readiness.skills):
        create_learning_plan_from_readiness_gaps(
            db, eff_emp_id, target_role.id, current_user.id, payload.aspiration_type,
            readiness=readiness, commit=False,
        )
    db.commit()
    db.refresh(aspiration)

    return EmployeeCareerAspirationOut(
        id=aspiration.id,
        employee_id=aspiration.employee_id,
        employee_name=emp.full_name,
        target_role_id=aspiration.target_role_id,
        target_role_title=target_role.job_title,
        aspiration_type=aspiration.aspiration_type,
        shared_with_manager=aspiration.shared_with_manager,
        notes=aspiration.notes,
        created_at=aspiration.created_at,
        updated_at=aspiration.updated_at,
        readiness=readiness,
    )


@router.delete("/aspirations/{aspiration_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_aspiration(
    aspiration_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    aspiration = db.execute(
        select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.id == aspiration_id)
    ).scalar_one_or_none()
    if not aspiration:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aspiration not found")
    _employee(db,current_user,aspiration.employee_id,owner=True)

    db.delete(aspiration)
    db.commit()


@router.post("/aspirations/{aspiration_id}/share", response_model=EmployeeCareerAspirationOut)
def toggle_share_aspiration(
    aspiration_id: str,
    shared: bool = Query(..., description="Share with manager boolean"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    aspiration = db.execute(
        select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.id == aspiration_id)
    ).scalar_one_or_none()
    if not aspiration:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aspiration not found")
    _employee(db,current_user,aspiration.employee_id,owner=True)

    aspiration.shared_with_manager = shared
    aspiration.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(aspiration)

    emp = db.execute(select(Employee).where(Employee.id == aspiration.employee_id)).scalar_one_or_none()
    target_role = db.execute(select(JobRole).where(JobRole.id == aspiration.target_role_id)).scalar_one_or_none()
    readiness = calculate_employee_readiness(db, aspiration.employee_id, aspiration.target_role_id)

    return EmployeeCareerAspirationOut(
        id=aspiration.id,
        employee_id=aspiration.employee_id,
        employee_name=emp.full_name if emp else aspiration.employee_id,
        target_role_id=aspiration.target_role_id,
        target_role_title=target_role.job_title if target_role else aspiration.target_role_id,
        aspiration_type=aspiration.aspiration_type,
        shared_with_manager=aspiration.shared_with_manager,
        notes=aspiration.notes,
        created_at=aspiration.created_at,
        updated_at=aspiration.updated_at,
        readiness=readiness,
    )


# ---------------------------------------------------------------------------
# 6. Readiness Evaluation & Hand-off to Development Planning (CM-12 to CM-15)
# ---------------------------------------------------------------------------


@router.get("/readiness/{employee_id}/{target_role_id}", response_model=EmployeeReadinessOut)
def get_readiness(
    employee_id: str,
    target_role_id: str,
    reason: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _employee(db,current_user,employee_id,private=True,reason=reason,target_role_id=target_role_id)
    target=db.get(JobRole,target_role_id)
    if not target:raise HTTPException(404,"Target role not found")
    _tenant(current_user,target.company_id)
    try:
        return calculate_employee_readiness(db, employee_id, target_role_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


@router.post("/aspirations/{aspiration_id}/create-learning-plan")
def create_plan_from_aspiration(
    aspiration_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send target role skill gaps to Development Planning (Module 11) (CM-15)."""
    aspiration = db.execute(
        select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.id == aspiration_id)
    ).scalar_one_or_none()
    if not aspiration:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aspiration not found")
    _employee(db,current_user,aspiration.employee_id,owner=True)

    plan = create_learning_plan_from_readiness_gaps(
        db,
        aspiration.employee_id,
        aspiration.target_role_id,
        current_user.id,
        aspiration_type=aspiration.aspiration_type,
    )

    return {
        "status": "success",
        "plan_uid": plan.plan_uid,
        "title": plan.title,
        "total_estimated_hours": plan.total_estimated_hours,
        "message": f"Learning roadmap created for aspiration {aspiration.target_role_id}",
    }


# ---------------------------------------------------------------------------
# 7. Career Move Decisions Governance (CM-16)
# ---------------------------------------------------------------------------


@router.get("/decisions", response_model=list[CareerMoveDecisionOut])
def list_career_move_decisions(
    status_filter: str | None = Query(None, alias="status"),
    company_id: str | None = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    role = current_user.role
    if role not in ("employee", "manager", "dept_head", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(403, "Career move records are restricted")
    scope = get_scoped_company_id(current_user)
    if scope and company_id and company_id != scope:
        raise HTTPException(404, "Organisation not found")
    eff_company_id = scope or company_id
    q = select(CareerMoveDecision)
    if eff_company_id:
        q = q.where(CareerMoveDecision.company_id == eff_company_id)
    if status_filter:
        q = q.where(CareerMoveDecision.decision_status == status_filter)

    if current_user.role=="employee":q=q.where(CareerMoveDecision.employee_id==current_user.employee_id)
    elif current_user.role=="manager":
        team=select(Employee.id).where(Employee.manager_id==current_user.employee_id,Employee.company_id==eff_company_id) if current_user.employee_id else select(Employee.id).where(False)
        q=q.where(CareerMoveDecision.employee_id.in_(team))
    elif role == "dept_head":
        head = db.get(Employee, current_user.employee_id) if current_user.employee_id else None
        if not head or head.company_id != eff_company_id:
            raise HTTPException(403, "An assigned department is required")
        q = q.where(CareerMoveDecision.employee_id.in_(select(Employee.id).where(
            Employee.company_id == eff_company_id, Employee.department_id == head.department_id,
        )))
    decisions = db.execute(q.order_by(CareerMoveDecision.created_at.desc())).scalars().all()
    results = []
    for d in decisions:
        emp = db.execute(select(Employee).where(Employee.id == d.employee_id)).scalar_one_or_none()
        from_r = db.execute(select(JobRole).where(JobRole.id == d.from_role_id)).scalar_one_or_none()
        to_r = db.execute(select(JobRole).where(JobRole.id == d.to_role_id)).scalar_one_or_none()
        results.append(
            CareerMoveDecisionOut(
                id=d.id,
                company_id=d.company_id,
                employee_id=d.employee_id,
                employee_name=emp.full_name if emp else d.employee_id,
                from_role_id=d.from_role_id,
                from_role_title=from_r.job_title if from_r else d.from_role_id,
                to_role_id=d.to_role_id,
                to_role_title=to_r.job_title if to_r else d.to_role_id,
                career_path_id=d.career_path_id,
                decision_status=d.decision_status,
                is_skip_level_or_track_change=d.is_skip_level_or_track_change,
                readiness_percentage=d.readiness_percentage,
                readiness_band=d.readiness_band,
                effective_date=d.effective_date,
                notes=d.notes,
                created_at=d.created_at,
                updated_at=d.updated_at,
            )
        )
    return results


@router.post("/decisions", response_model=CareerMoveDecisionOut, status_code=status.HTTP_201_CREATED)
def propose_career_move(
    payload: CareerMoveDecisionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Propose an official career move (CM-16). Never automatically promotes."""
    if current_user.role not in ("employee", "manager", "dept_head", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(403, "Career move proposal permission required")
    emp = db.execute(select(Employee).where(Employee.id == payload.employee_id)).scalar_one_or_none()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {payload.employee_id} not found")

    to_role = db.execute(select(JobRole).where(JobRole.id == payload.to_role_id)).scalar_one_or_none()
    if not to_role:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Role {payload.to_role_id} not found")

    from_role = db.execute(select(JobRole).where(JobRole.id == emp.role_id)).scalar_one_or_none()

    _employee(db,current_user,emp.id)
    _tenant(current_user,to_role.company_id)

    try:
        decision = create_career_move_proposal(
            db, emp, to_role, current_user.id, effective_date=payload.effective_date, notes=payload.notes,
        )
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    db.commit()
    db.refresh(decision)

    return CareerMoveDecisionOut(
        id=decision.id,
        company_id=decision.company_id,
        employee_id=decision.employee_id,
        employee_name=emp.full_name,
        from_role_id=decision.from_role_id,
        from_role_title=from_role.job_title if from_role else decision.from_role_id,
        to_role_id=decision.to_role_id,
        to_role_title=to_role.job_title,
        career_path_id=decision.career_path_id,
        decision_status=decision.decision_status,
        is_skip_level_or_track_change=decision.is_skip_level_or_track_change,
        readiness_percentage=decision.readiness_percentage,
        readiness_band=decision.readiness_band,
        effective_date=decision.effective_date,
        notes=decision.notes,
        created_at=decision.created_at,
        updated_at=decision.updated_at,
    )


@router.post("/decisions/{decision_id}/action", response_model=CareerMoveDecisionOut)
def act_on_career_move_decision(
    decision_id: str,
    action_payload: CareerMoveDecisionAction,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Review, recommend, approve or reject career move (CM-16)."""
    decision = db.execute(
        select(CareerMoveDecision).where(CareerMoveDecision.id == decision_id).with_for_update()
    ).scalar_one_or_none()
    if not decision:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Decision record not found")
    _tenant(current_user,decision.company_id)
    _employee(db,current_user,decision.employee_id)

    if current_user.role not in ("manager", "hr_admin", "org_admin", "platform_admin", "super_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Approver permission required")

    if decision.decision_status in ("APPROVED", "REJECTED"):
        raise HTTPException(409, "This career move already has a final decision")

    emp = db.scalar(select(Employee).where(Employee.id == decision.employee_id).with_for_update())
    from_r = db.execute(select(JobRole).where(JobRole.id == decision.from_role_id)).scalar_one_or_none()
    to_r = db.execute(select(JobRole).where(JobRole.id == decision.to_role_id)).scalar_one_or_none()

    if action_payload.action == "RECOMMEND":
        decision.decision_status = "MANAGER_RECOMMENDED"
        decision.manager_approver_id = current_user.id
    elif action_payload.action == "REJECT":
        decision.decision_status = "REJECTED"
        if action_payload.notes:
            decision.notes = f"{decision.notes or ''}\nRejection note: {action_payload.notes}".strip()
    elif action_payload.action == "APPROVE":
        if current_user.role not in ("hr_admin", "org_admin", "platform_admin", "super_admin"):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only HR or Org Admin can approve moves")

        decision.decision_status = "APPROVED"
        decision.hr_approver_id = current_user.id
        if decision.is_skip_level_or_track_change and not decision.executive_approver_id:
            raise HTTPException(409,"Skip-level or track-change moves require a separately recorded additional approval; no employee assignment changed")

        if not emp or emp.role_id != decision.from_role_id:
            raise HTTPException(409, "The employee's current role has changed. Review a new move decision.")
        if not to_r or to_r.company_id != emp.company_id:
            raise HTTPException(409, "The target role is unavailable in the employee's organisation")

        target_department = db.get(DepartmentProfile, to_r.department_id)
        if target_department and not target_department.is_active:
            raise HTTPException(409, "The target department is inactive")
        previous_department = emp.department_id
        emp.role_id = decision.to_role_id
        emp.department_id = to_r.department_id
        db.add(DataChangeHistory(
            entity_table="employees", entity_id=emp.id, change_type="career_move",
            actor_user_id=current_user.id,
            before_json={"role_id": decision.from_role_id, "department_id": previous_department},
            after_json={"role_id": decision.to_role_id, "department_id": emp.department_id, "decision_id": decision.id},
            reason=action_payload.notes,
        ))
        db.flush()
        impacted_plans = db.scalars(select(WorkforcePlan.id).where(
            WorkforcePlan.company_id == emp.company_id,
            WorkforcePlan.status == "Draft",
            WorkforcePlan.id.in_(select(WorkforcePlanRole.plan_id).where(
                WorkforcePlanRole.role_id.in_((decision.from_role_id, decision.to_role_id))
            )),
        ).order_by(WorkforcePlan.id).with_for_update()).all()
        for plan_id in impacted_plans:
            calculate_workforce_plan(db, plan_id)
        for employee_user_id in db.scalars(select(User.id).where(
            User.company_id == emp.company_id, User.employee_id == emp.id, User.is_active.is_(True)
        )):
            db.add(UserNotification(
                user_id=employee_user_id, tenant_id=emp.company_id, category="CAREER_MOVE",
                title="Career move approved", message=f"Your role assignment changed to {to_r.job_title}.",
                action_url="/me/career",
            ))

    decision.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(decision)

    return CareerMoveDecisionOut(
        id=decision.id,
        company_id=decision.company_id,
        employee_id=decision.employee_id,
        employee_name=emp.full_name if emp else decision.employee_id,
        from_role_id=decision.from_role_id,
        from_role_title=from_r.job_title if from_r else decision.from_role_id,
        to_role_id=decision.to_role_id,
        to_role_title=to_r.job_title if to_r else decision.to_role_id,
        career_path_id=decision.career_path_id,
        decision_status=decision.decision_status,
        is_skip_level_or_track_change=decision.is_skip_level_or_track_change,
        readiness_percentage=decision.readiness_percentage,
        readiness_band=decision.readiness_band,
        effective_date=decision.effective_date,
        notes=decision.notes,
        created_at=decision.created_at,
        updated_at=decision.updated_at,
    )
