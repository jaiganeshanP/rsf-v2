"""Career Mobility Engine (CM-01 through CM-16).

Implements:
- CM-01 to CM-04: Career Path Lifecycle, Directionality, Governance, Candidate Suggestions
- CM-05 to CM-07: Role Comparison Metrics, Difficulty Engine, Configurable Thresholds
- CM-08 to CM-11: Employee Aspirations, Privacy Isolation, No-Defined-Path Prompts
- CM-12 to CM-14: Readiness Calculation, Anti-Degradation, Provenance Transparency
- CM-15: Direct Hand-off from Gap List to Development Planning (Module 11)
- CM-16: Formal Career Move Decisions and Multi-Step Human Approval Governance
"""

from __future__ import annotations

from app.services.proficiency_records import latest_verified_by_skill
from app.services.org_portal import role_alternative_group

import logging
from datetime import date, datetime, timezone
from typing import Any
import uuid

from sqlalchemy import select, and_, or_, func
from sqlalchemy.orm import Session

from app.models import (
    Company,
    JobRole,
    Skill,
    RoleSkillMapping,
    Employee,
    EmployeeSkillAssessment,
    CompanyMobilitySettings,
    CareerPath,
    CareerPathSuggestion,
    EmployeeCareerAspiration,
    CareerMoveDecision,
    LearningPlan,
    LearningPlanItem,
    LearningResource,
    User,
)
from app.schemas import (
    RoleComparisonMetricsOut,
    RoleComparisonSkillItem,
    EmployeeReadinessOut,
    EmployeeReadinessSkillItem,
)

logger = logging.getLogger(__name__)

CAREER_LEVEL_RANKS: dict[str, int] = {
    "junior": 1,
    "entry": 1,
    "associate": 2,
    "mid-level": 3,
    "mid_level": 3,
    "mid level": 3,
    "senior": 4,
    "lead": 5,
    "principal": 5,
    "staff": 5,
    "head": 6,
    "director": 6,
    "vp": 7,
}


def create_career_move_proposal(
    db: Session,
    employee: Employee,
    target: JobRole,
    actor_user_id: int,
    *,
    effective_date: date | None = None,
    notes: str | None = None,
    readiness: EmployeeReadinessOut | None = None,
    reuse_active: bool = False,
) -> CareerMoveDecision:
    source = db.get(JobRole, employee.role_id)
    if source is None or source.company_id != employee.company_id or target.company_id != employee.company_id:
        raise ValueError("The current and target roles must belong to the employee's organisation")
    if reuse_active:
        db.execute(select(Employee.id).where(Employee.id == employee.id).with_for_update())
        existing = db.scalar(select(CareerMoveDecision).where(
            CareerMoveDecision.employee_id == employee.id, CareerMoveDecision.company_id == employee.company_id,
            CareerMoveDecision.from_role_id == source.id, CareerMoveDecision.to_role_id == target.id,
            CareerMoveDecision.decision_status.in_(("PROPOSED", "MANAGER_RECOMMENDED")),
        ).order_by(CareerMoveDecision.created_at.desc(), CareerMoveDecision.id))
        if existing is not None:
            return existing
    if readiness is None:
        readiness = calculate_employee_readiness(db, employee.id, target.id)
    source_rank = CAREER_LEVEL_RANKS.get(source.career_level.lower().strip(), 3)
    target_rank = CAREER_LEVEL_RANKS.get(target.career_level.lower().strip(), 3)
    path_id = db.scalar(select(CareerPath.id).where(
        CareerPath.company_id == employee.company_id,
        CareerPath.from_role_id == source.id,
        CareerPath.to_role_id == target.id,
        CareerPath.status == "Published",
    ).order_by(CareerPath.id))
    decision = CareerMoveDecision(
        id=f"CMD-{uuid.uuid4().hex[:16].upper()}",
        company_id=employee.company_id,
        employee_id=employee.id,
        from_role_id=source.id,
        to_role_id=target.id,
        career_path_id=path_id,
        decision_status="PROPOSED",
        is_skip_level_or_track_change=target_rank - source_rank >= 2 or source.job_family != target.job_family,
        proposed_by_user_id=actor_user_id,
        readiness_percentage=readiness.share_met_percent,
        readiness_band=readiness.readiness_band,
        effective_date=effective_date,
        notes=notes,
    )
    db.add(decision)
    return decision


def get_or_create_mobility_settings(
    db: Session, company_id: str, *, persist_defaults: bool = True,
) -> CompanyMobilitySettings:
    """Retrieve or initialize default company mobility settings (CM-07)."""
    settings = db.execute(
        select(CompanyMobilitySettings).where(CompanyMobilitySettings.company_id == company_id)
    ).scalar_one_or_none()

    if not settings:
        settings = CompanyMobilitySettings(
            id=f"CMS-{uuid.uuid4().hex[:8].upper()}",
            company_id=company_id,
            version=1,
            low_new_skills_max=2,
            low_level_points_max=14,
            medium_new_skills_max=5,
            medium_level_points_max=22,
            count_self_assessed=False,
            ready_now_percent=90.0,
            ready_6_12_months_percent=70.0,
            ready_12_24_months_percent=50.0,
            mandatory_skills_only=False,
        )
        if persist_defaults:
            db.add(settings)
            db.commit()
            db.refresh(settings)

    return settings


def infer_movement_type(
    source_role: JobRole,
    target_role: JobRole,
    s_rank: int,
    t_rank: int,
    overlap_percent: float = 0.0,
) -> str:
    """Infer pathway transition type distinguishing vertical, lateral, specialization changes, and cross-domain."""
    level_change = t_rank - s_rank
    same_family = source_role.job_family.lower().strip() == target_role.job_family.lower().strip()
    s_title = source_role.job_title.lower().strip()
    t_title = target_role.job_title.lower().strip()

    if s_rank == t_rank:
        # Check explicit specialization change
        spec_markers = ["specialist", "specialization", "stack", "track"]
        if (any(m in s_title for m in spec_markers) or any(m in t_title for m in spec_markers)) and s_title != t_title:
            return "specialization_change"
        return "lateral"
    elif same_family and level_change > 0:
        if level_change >= 2 and s_rank >= 3:
            return "vertical_skip_level"
        return "vertical"
    elif level_change > 0:
        return "vertical_track_change"
    else:
        return "cross_functional"


def compare_roles(
    db: Session,
    source_role_id: str,
    target_role_id: str,
    company_id: str | None = None,
) -> RoleComparisonMetricsOut:
    """Calculate Section 16.4 path comparison metrics on demand (CM-05, CM-06, CM-07)."""
    source_role = db.execute(select(JobRole).where(JobRole.id == source_role_id)).scalar_one_or_none()
    target_role = db.execute(select(JobRole).where(JobRole.id == target_role_id)).scalar_one_or_none()

    if not source_role or not target_role:
        raise ValueError(f"One or both roles not found: {source_role_id}, {target_role_id}")

    eff_company_id = company_id or target_role.company_id
    settings = get_or_create_mobility_settings(db, eff_company_id)

    # Active role skill mappings (v_framework: Active AND Published)
    source_mappings_q = select(RoleSkillMapping, Skill).join(Skill, Skill.id == RoleSkillMapping.skill_id).where(
        RoleSkillMapping.role_id == source_role_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )
    target_mappings_q = select(RoleSkillMapping, Skill).join(Skill, Skill.id == RoleSkillMapping.skill_id).where(
        RoleSkillMapping.role_id == target_role_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )

    if settings.mandatory_skills_only:
        source_mappings_q = source_mappings_q.where(RoleSkillMapping.requirement_type == "Mandatory")
        target_mappings_q = target_mappings_q.where(RoleSkillMapping.requirement_type == "Mandatory")

    source_maps = {m.skill_id: (m, s) for m, s in db.execute(source_mappings_q).all()}
    target_maps = {m.skill_id: (m, s) for m, s in db.execute(target_mappings_q).all()}

    target_skills_count = len(target_maps)
    shared_skills_count = 0
    new_skills_count = 0
    higher_level_skills_count = 0
    level_points_to_close = 0
    comparison_items: list[RoleComparisonSkillItem] = []

    for skill_id, (t_map, skill) in sorted(target_maps.items(), key=lambda x: x[1][1].name):
        t_req = t_map.required_level
        if skill_id in source_maps:
            s_map, _ = source_maps[skill_id]
            s_req = s_map.required_level
            is_shared = True
            is_new = False
            shared_skills_count += 1
            diff = max(0, t_req - s_req)
            if diff > 0:
                higher_level_skills_count += 1
                level_points_to_close += diff
        else:
            s_req = 0
            is_shared = False
            is_new = True
            new_skills_count += 1
            diff = t_req
            level_points_to_close += diff  # New skill counts at full required level

        comparison_items.append(
            RoleComparisonSkillItem(
                skill_id=skill_id,
                skill_name=skill.name,
                category=skill.category,
                source_required_level=s_req,
                target_required_level=t_req,
                difference=diff,
                is_shared=is_shared,
                is_new=is_new,
                requirement_type=t_map.requirement_type,
            )
        )

    # Overlap %: shared skills divided by skills in target role
    overlap_percent = round((shared_skills_count / target_skills_count * 100.0), 1) if target_skills_count > 0 else 0.0

    # Difficulty thresholds
    if (new_skills_count <= settings.low_new_skills_max and
            level_points_to_close <= settings.low_level_points_max):
        difficulty = "Low"
    elif (new_skills_count <= settings.medium_new_skills_max and
          level_points_to_close <= settings.medium_level_points_max):
        difficulty = "Medium"
    else:
        difficulty = "High"

    # Career level change
    s_rank = CAREER_LEVEL_RANKS.get(source_role.career_level.lower().strip(), 3)
    t_rank = CAREER_LEVEL_RANKS.get(target_role.career_level.lower().strip(), 3)
    level_change = t_rank - s_rank

    # Movement type inference (CM-01, Section 16.2 & Specialization Pathways)
    movement_type = infer_movement_type(source_role, target_role, s_rank, t_rank, overlap_percent)

    # Check defined path (CM-01, CM-02, CM-11)
    existing_path = db.execute(
        select(CareerPath).where(
            CareerPath.from_role_id == source_role_id,
            CareerPath.to_role_id == target_role_id,
            CareerPath.status.in_(["Published", "Draft"]),
        )
    ).scalar_one_or_none()

    return RoleComparisonMetricsOut(
        source_role_id=source_role.id,
        source_role_name=source_role.job_title,
        target_role_id=target_role.id,
        target_role_name=target_role.job_title,
        target_skills_count=target_skills_count,
        shared_skills_count=shared_skills_count,
        new_skills_count=new_skills_count,
        higher_level_skills_count=higher_level_skills_count,
        level_points_to_close=level_points_to_close,
        skill_overlap_percent=overlap_percent,
        difficulty=difficulty,
        movement_type=movement_type,
        level_change=level_change,
        has_defined_path=existing_path is not None and existing_path.status == "Published",
        path_id=existing_path.id if existing_path else None,
        path_status=existing_path.status if existing_path else None,
        skills=comparison_items,
    )


def calculate_employee_readiness(
    db: Session,
    employee_id: str,
    target_role_id: str,
    *,
    settings: CompanyMobilitySettings | None = None,
) -> EmployeeReadinessOut:
    """Calculate Employee Readiness for a target role (CM-12, CM-13, CM-14, Section 16.6)."""
    employee = db.execute(select(Employee).where(Employee.id == employee_id)).scalar_one_or_none()
    target_role = db.execute(select(JobRole).where(JobRole.id == target_role_id)).scalar_one_or_none()

    if not employee or not target_role:
        raise ValueError(f"Employee {employee_id} or Target Role {target_role_id} not found")

    if target_role.company_id != employee.company_id:
        raise ValueError("Tenant isolation: target role belongs to a different organisation")

    current_role = db.execute(select(JobRole).where(JobRole.id == employee.role_id)).scalar_one_or_none()
    current_role_title = current_role.job_title if current_role else "Unassigned"

    settings = settings or get_or_create_mobility_settings(db, employee.company_id)

    # Active target role skill mappings (v_framework: Active AND Published)
    target_mappings_q = select(RoleSkillMapping, Skill).join(Skill, Skill.id == RoleSkillMapping.skill_id).where(
        RoleSkillMapping.role_id == target_role_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )
    if settings.mandatory_skills_only:
        target_mappings_q = target_mappings_q.where(or_(
            RoleSkillMapping.requirement_type == "Mandatory",
            RoleSkillMapping.requirement_type.ilike("alternative:%"),
        ))

    target_maps = {m.skill_id: (m, s) for m, s in db.execute(target_mappings_q).all()}

    # Employee skill assessments
    assessments_q = select(EmployeeSkillAssessment).where(
        EmployeeSkillAssessment.employee_id == employee_id
    ).order_by(EmployeeSkillAssessment.assessed_on.desc(), EmployeeSkillAssessment.recorded_at.desc())
    all_assessments = db.execute(assessments_q).scalars().all()

    best_assessed = latest_verified_by_skill(all_assessments, company_id=employee.company_id)

    readiness_items: list[EmployeeReadinessSkillItem] = []

    for skill_id, (t_map, skill) in sorted(target_maps.items(), key=lambda x: x[1][1].name):
        req_level = t_map.required_level
        ass = best_assessed.get(skill_id)

        actual_level: int | None = None
        provenance: str | None = None
        ass_date: date | None = None

        if ass:
            provenance = ass.provenance
            ass_date = ass.assessed_on
            if ass.provenance in ("Validated", "Manager assessed"):
                actual_level = ass.assessed_level
            elif settings.count_self_assessed and ass.provenance == "Self-assessed":
                actual_level = ass.assessed_level

        # A skill is met when employee's verified level is >= target requirement
        is_met = actual_level is not None and actual_level >= req_level
        gap = max(0, req_level - actual_level) if actual_level is not None else None

        # 7-Tier Assessment Spectrum (§9 & §16):
        # 1. exceeding: actual_level > req_level
        # 2. fully_satisfied: actual_level == req_level
        # 3. partially_satisfied: 0 < actual_level < req_level
        # 4. self_declared: self-assessed only (not counted as verified)
        # 5. unassessed: required by role, but zero assessment record
        if actual_level is not None:
            if actual_level > req_level:
                tier = "exceeding"
            elif actual_level == req_level:
                tier = "fully_satisfied"
            elif actual_level > 0:
                tier = "partially_satisfied"
            else:
                tier = "unassessed"
        elif ass and ass.provenance == "Self-assessed":
            tier = "self_declared"
        else:
            tier = "unassessed"

        readiness_items.append(
            EmployeeReadinessSkillItem(
                skill_id=skill_id,
                skill_name=skill.name,
                category=skill.category,
                required_level=req_level,
                employee_level=actual_level,
                gap=gap,
                is_met=is_met,
                provenance=provenance,
                assessment_date=ass_date,
                assessment_tier=tier,
            )
        )

    representative_by_group = {}
    for item in readiness_items:
        group = role_alternative_group(target_maps[item.skill_id][0].requirement_type)
        if not group:
            continue
        previous = representative_by_group.get(group)
        if not previous or (
            item.required_level - (item.employee_level or 0), item.skill_id
        ) < (
            previous.required_level - (previous.employee_level or 0), previous.skill_id
        ):
            representative_by_group[group] = item
    counted = [
        item for item in readiness_items
        if not role_alternative_group(target_maps[item.skill_id][0].requirement_type)
    ] + list(representative_by_group.values())
    counted.sort(key=lambda item: item.skill_name)
    readiness_items = counted
    target_skills_count = len(counted)
    skills_met_count = sum(item.is_met for item in counted)
    gap_points = sum(item.gap or 0 for item in counted)

    # Share met % = skills met divided by skills in target role
    share_met = round((skills_met_count / target_skills_count * 100.0), 1) if target_skills_count > 0 else 0.0

    # Default readiness bands (configurable)
    if share_met >= settings.ready_now_percent:
        readiness_band = "Ready now"
    elif share_met >= settings.ready_6_12_months_percent:
        readiness_band = "Ready in 6-12 months"
    elif share_met >= settings.ready_12_24_months_percent:
        readiness_band = "Ready in 12-24 months"
    else:
        readiness_band = "Long-term / stretch"

    # Check defined path
    existing_path = db.execute(
        select(CareerPath).where(
            CareerPath.from_role_id == employee.role_id,
            CareerPath.to_role_id == target_role_id,
            CareerPath.status == "Published",
        )
    ).scalar_one_or_none()

    return EmployeeReadinessOut(
        employee_id=employee.id,
        employee_name=employee.full_name,
        current_role_id=employee.role_id,
        current_role_title=current_role_title,
        target_role_id=target_role.id,
        target_role_title=target_role.job_title,
        target_skills_count=target_skills_count,
        skills_met_count=skills_met_count,
        share_met_percent=share_met,
        gap_points=gap_points,
        readiness_band=readiness_band,
        has_defined_path=existing_path is not None,
        path_id=existing_path.id if existing_path else None,
        path_status=existing_path.status if existing_path else None,
        count_self_assessed_used=False,
        skills=readiness_items,
    )


def suggest_candidate_career_paths(db: Session, company_id: str) -> list[CareerPathSuggestion]:
    """Identify candidate career paths from skill overlap and level change (CM-04, RE-11)."""
    roles = db.execute(select(JobRole).where(JobRole.company_id == company_id)).scalars().all()
    if not roles:
        return []

    settings = get_or_create_mobility_settings(db, company_id)

    existing_paths = set(
        db.execute(
            select(CareerPath.from_role_id, CareerPath.to_role_id).where(CareerPath.company_id == company_id)
        ).all()
    )
    existing_suggestions = set(
        db.execute(
            select(CareerPathSuggestion.from_role_id, CareerPathSuggestion.to_role_id).where(
                CareerPathSuggestion.company_id == company_id
            )
        ).all()
    )

    mappings_q = select(RoleSkillMapping.role_id, RoleSkillMapping.skill_id, RoleSkillMapping.required_level).where(
        RoleSkillMapping.company_id == company_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )
    if settings.mandatory_skills_only:
        mappings_q = mappings_q.where(RoleSkillMapping.requirement_type == "Mandatory")

    role_skill_levels: dict[str, dict[str, int]] = {}
    for r_id, s_id, req_lvl in db.execute(mappings_q).all():
        if r_id not in role_skill_levels:
            role_skill_levels[r_id] = {}
        role_skill_levels[r_id][s_id] = req_lvl

    created_suggestions: list[CareerPathSuggestion] = []

    for source in roles:
        s_maps = role_skill_levels.get(source.id, {})
        s_rank = CAREER_LEVEL_RANKS.get(source.career_level.lower().strip(), 3)
        for target in roles:
            if source.id == target.id or (source.id, target.id) in existing_paths or (source.id, target.id) in existing_suggestions:
                continue

            t_maps = role_skill_levels.get(target.id, {})
            target_count = len(t_maps)
            if target_count == 0:
                continue

            shared = 0
            new_cnt = 0
            level_points = 0
            for skill_id, t_req in t_maps.items():
                if skill_id in s_maps:
                    shared += 1
                    diff = max(0, t_req - s_maps[skill_id])
                    level_points += diff
                else:
                    new_cnt += 1
                    level_points += t_req

            overlap = round((shared / target_count * 100.0), 1)

            if (new_cnt <= settings.low_new_skills_max and level_points <= settings.low_level_points_max):
                diff_label = "Low"
            elif (new_cnt <= settings.medium_new_skills_max and level_points <= settings.medium_level_points_max):
                diff_label = "Medium"
            else:
                diff_label = "High"

            if overlap >= 30.0 or diff_label in ("Low", "Medium"):
                t_rank = CAREER_LEVEL_RANKS.get(target.career_level.lower().strip(), 3)
                lvl_chg = t_rank - s_rank
                m_type = infer_movement_type(source, target, s_rank, t_rank, overlap)

                sugg_id = f"CPS-{uuid.uuid4().hex[:8].upper()}"
                suggestion = CareerPathSuggestion(
                    id=sugg_id,
                    company_id=company_id,
                    from_role_id=source.id,
                    to_role_id=target.id,
                    movement_type=m_type,
                    level_change=lvl_chg,
                    skill_overlap_percent=overlap,
                    level_points_to_close=level_points,
                    move_difficulty=diff_label,
                    status="Suggested",
                )
                db.add(suggestion)
                created_suggestions.append(suggestion)

    db.commit()
    return created_suggestions


def create_learning_plan_from_readiness_gaps(
    db: Session,
    employee_id: str,
    target_role_id: str,
    user_id: int | None = None,
    aspiration_type: str = "PRIMARY",
    *,
    readiness: EmployeeReadinessOut | None = None,
    commit: bool = True,
    plan_type: str = "role_elevation",
) -> LearningPlan:
    """Send target role skill gaps to Development Planning (Module 11) (CM-15).

    Isolates PRIMARY vs SECONDARY aspiration plans and avoids destructive overwrites.
    """
    if readiness is None:
        readiness = calculate_employee_readiness(db, employee_id, target_role_id)
    target_role = db.execute(select(JobRole).where(JobRole.id == target_role_id)).scalar_one_or_none()
    employee = db.execute(select(Employee).where(Employee.id == employee_id)).scalar_one_or_none()

    if not target_role or not employee or target_role.company_id != employee.company_id:
        raise ValueError(f"Role {target_role_id} or Employee {employee_id} not found")

    gap_skills = [
        (s, s.gap if s.gap is not None else s.required_level)
        for s in readiness.skills
        if not s.is_met
    ]
    total_study_hours = sum(gap_pts * 20 for _, gap_pts in gap_skills)  # 20 hours per gap point benchmark

    is_primary = (aspiration_type.upper() == "PRIMARY")

    # If setting a new primary plan, deactivate is_active_primary flag on any older plans
    if is_primary:
        existing_primary_plans = db.execute(
            select(LearningPlan).where(
                LearningPlan.employee_id == employee_id,
                LearningPlan.is_active_primary == True,
            )
        ).scalars().all()
        for p in existing_primary_plans:
            p.is_active_primary = False

    # Check if an existing plan for this target role is already in progress
    existing_plan = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == employee_id,
            LearningPlan.target_role_id == target_role_id,
            LearningPlan.plan_type == plan_type,
            LearningPlan.status.in_(["in_progress", "draft"]),
        )
    ).scalars().first()

    if existing_plan:
        plan = existing_plan
        plan.is_active_primary = is_primary
        plan.total_estimated_hours = float(total_study_hours)
        db.flush()

        # Update items without deleting historical task logs
        existing_items = {it.skill_id: it for it in plan.items}
        gap_skill_ids = {g.skill_id for g, _ in gap_skills}

        # Automatically mark satisfied skills as completed and remove gap
        for s_id, it in existing_items.items():
            if s_id not in gap_skill_ids:
                it.gap = 0
                it.status = "completed"

        for idx, (g, eff_gap) in enumerate(gap_skills):
            stage_name = (
                "Core Role Skills"
                if idx % 2 == 0
                else ("Immediate / Prerequisites" if eff_gap >= 2 else "Advanced / Specialised Skills")
            )
            if g.skill_id in existing_items:
                it = existing_items[g.skill_id]
                it.current_level = g.employee_level or 0
                it.target_level = g.required_level
                it.gap = eff_gap
                it.estimated_hours = float(eff_gap * 20)
                it.stage = stage_name
                if it.status == "completed" and eff_gap > 0:
                    it.status = "in_progress"
            else:
                new_it = LearningPlanItem(
                    plan_id=plan.id,
                    skill_id=g.skill_id,
                    skill_name=g.skill_name,
                    stage=stage_name,
                    priority_order=idx + 1,
                    current_level=g.employee_level or 0,
                    target_level=g.required_level,
                    gap=eff_gap,
                    estimated_hours=float(eff_gap * 20),
                    completed_hours=0.0,
                    status="not_started",
                )
                db.add(new_it)
    else:
        plan_uid = f"LP-{uuid.uuid4().hex[:8].upper()}"
        plan = LearningPlan(
            plan_uid=plan_uid,
            company_id=employee.company_id,
            employee_id=employee_id,
            title=f"Career Mobility Plan: {target_role.job_title}",
            plan_type=plan_type,
            target_role_id=target_role_id,
            target_role_title=target_role.job_title,
            status="in_progress",
            is_active_primary=is_primary,
            total_estimated_hours=float(total_study_hours),
            daily_commitment_minutes=30,
            progress_percent=0.0,
            generation_source="rules_based",
        )
        db.add(plan)
        db.flush()

        for idx, (g, eff_gap) in enumerate(gap_skills):
            stage_name = (
                "Core Role Skills"
                if idx % 2 == 0
                else ("Immediate / Prerequisites" if eff_gap >= 2 else "Advanced / Specialised Skills")
            )
            item = LearningPlanItem(
                plan_id=plan.id,
                skill_id=g.skill_id,
                skill_name=g.skill_name,
                stage=stage_name,
                priority_order=idx + 1,
                current_level=g.employee_level or 0,
                target_level=g.required_level,
                gap=eff_gap,
                estimated_hours=float(eff_gap * 20),
                completed_hours=0.0,
                status="not_started",
            )
            db.add(item)

    if commit:
        db.commit()
        db.refresh(plan)
    else:
        db.flush()
    return plan


def reconcile_learning_plans_for_employee(
    db: Session,
    employee_id: str,
    skill_id: str,
    new_level: int,
) -> int:
    """Dynamically reconcile active development plans when employee proficiency increases.

    Preserves task and completion logs while advancing plan item status and overall progress.
    """
    plans = db.execute(
        select(LearningPlan).where(
            LearningPlan.employee_id == employee_id,
            LearningPlan.status.in_(["in_progress", "draft"]),
        )
    ).scalars().all()

    updated_count = 0
    for plan in plans:
        item = db.execute(
            select(LearningPlanItem).where(
                LearningPlanItem.plan_id == plan.id,
                LearningPlanItem.skill_id == skill_id,
            )
        ).scalar_one_or_none()

        if item:
            item.current_level = new_level
            item.gap = max(0, item.target_level - new_level)
            if new_level >= item.target_level:
                item.status = "completed"
                item.completed_hours = item.estimated_hours
            elif new_level > 0 and item.status == "not_started":
                item.status = "in_progress"

            # Recalculate plan total progress
            all_items = db.execute(
                select(LearningPlanItem).where(LearningPlanItem.plan_id == plan.id)
            ).scalars().all()
            if all_items:
                tot_est = sum(it.estimated_hours for it in all_items)
                tot_comp = sum(it.completed_hours for it in all_items)
                plan.progress_percent = round((tot_comp / tot_est * 100.0), 1) if tot_est > 0 else 100.0

            updated_count += 1

    if updated_count > 0:
        db.commit()
    return updated_count


def get_related_roles(
    db: Session,
    role_id: str,
    company_id: str | None = None,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Discover and rank related roles with explainable skill overlap, job family, seniority, and movement type."""
    source_role = db.execute(select(JobRole).where(JobRole.id == role_id)).scalar_one_or_none()
    if not source_role:
        raise ValueError(f"Source role {role_id} not found")

    eff_company_id = company_id or source_role.company_id
    settings = get_or_create_mobility_settings(db, eff_company_id)

    # Get target candidate roles
    candidate_roles = db.execute(
        select(JobRole).where(
            JobRole.company_id == eff_company_id,
            JobRole.id != role_id,
        )
    ).scalars().all()

    # Active role skill mappings for company
    mappings_q = select(RoleSkillMapping.role_id, RoleSkillMapping.skill_id, RoleSkillMapping.required_level).where(
        RoleSkillMapping.company_id == eff_company_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )
    if settings.mandatory_skills_only:
        mappings_q = mappings_q.where(RoleSkillMapping.requirement_type == "Mandatory")

    role_skill_levels: dict[str, dict[str, int]] = {}
    for r_id, s_id, req_lvl in db.execute(mappings_q).all():
        if r_id not in role_skill_levels:
            role_skill_levels[r_id] = {}
        role_skill_levels[r_id][s_id] = req_lvl

    s_maps = role_skill_levels.get(source_role.id, {})
    s_rank = CAREER_LEVEL_RANKS.get(source_role.career_level.lower().strip(), 3)

    scored_roles = []
    for target in candidate_roles:
        t_maps = role_skill_levels.get(target.id, {})
        target_count = len(t_maps)
        if target_count == 0:
            continue

        shared = 0
        new_cnt = 0
        level_points = 0
        for skill_id, t_req in t_maps.items():
            if skill_id in s_maps:
                shared += 1
                diff = max(0, t_req - s_maps[skill_id])
                level_points += diff
            else:
                new_cnt += 1
                level_points += t_req

        overlap_percent = round((shared / target_count * 100.0), 1) if target_count > 0 else 0.0

        if new_cnt <= settings.low_new_skills_max and level_points <= settings.low_level_points_max:
            difficulty = "Low"
        elif new_cnt <= settings.medium_new_skills_max and level_points <= settings.medium_level_points_max:
            difficulty = "Medium"
        else:
            difficulty = "High"

        t_rank = CAREER_LEVEL_RANKS.get(target.career_level.lower().strip(), 3)
        lvl_chg = t_rank - s_rank
        same_family = source_role.job_family.lower().strip() == target.job_family.lower().strip()
        same_domain = (source_role.department_id is not None and source_role.department_id == target.department_id)
        movement_type = infer_movement_type(source_role, target, s_rank, t_rank, overlap_percent)

        # Multi-factor explainable score:
        # 1. Skill overlap (0-500 pts)
        skill_score = overlap_percent * 5.0
        # 2. Job family relevance (250 pts)
        family_score = 250.0 if same_family else (120.0 if same_domain else 0.0)
        # 3. Seniority progression feasibility (lateral or +1 vertical gets highest score)
        if lvl_chg == 1 and same_family:
            seniority_score = 200.0  # Ideal natural promotion
        elif lvl_chg == 0:
            seniority_score = 180.0  # Feasible lateral or specialization move
        elif lvl_chg == 2 and same_family:
            seniority_score = 100.0  # Skip-level
        elif lvl_chg < 0:
            seniority_score = 50.0   # Step-down / pivot
        else:
            seniority_score = 80.0   # Cross-functional / track change
        # 4. Difficulty feasibility bonus (Low: 150, Medium: 100, High: 30)
        diff_score = 150.0 if difficulty == "Low" else (100.0 if difficulty == "Medium" else 30.0)

        total_score = round(skill_score + family_score + seniority_score + diff_score, 1)

        # Build human-readable explainability
        reasons = [f"{overlap_percent}% skill overlap ({shared}/{target_count} shared skills)"]
        if same_family:
            reasons.append(f"same job family ({target.job_family})")
        if movement_type == "specialization_change":
            reasons.append("specialization change within domain")
        elif movement_type == "vertical":
            reasons.append(f"vertical progression (+{lvl_chg} level)")
        elif movement_type == "vertical_skip_level":
            reasons.append(f"skip-level vertical jump (+{lvl_chg} levels)")
        elif movement_type == "lateral":
            reasons.append("lateral transition at matching seniority")
        else:
            reasons.append("cross-domain career pivot")
        reasons.append(f"{difficulty} difficulty ({level_points} points to close)")

        explainability_text = "; ".join(reasons)

        scored_roles.append({
            "target_role_id": target.id,
            "target_role_title": target.job_title,
            "job_family": target.job_family,
            "career_level": target.career_level,
            "skill_overlap_percent": overlap_percent,
            "shared_skills_count": shared,
            "target_skills_count": target_count,
            "new_skills_count": new_cnt,
            "level_points_to_close": level_points,
            "difficulty": difficulty,
            "movement_type": movement_type,
            "level_change": lvl_chg,
            "ranking_score": total_score,
            "ranking_breakdown": {
                "skill_score": skill_score,
                "family_score": family_score,
                "seniority_score": seniority_score,
                "difficulty_score": diff_score,
            },
            "explainability": explainability_text,
        })

    scored_roles.sort(key=lambda x: x["ranking_score"], reverse=True)
    return scored_roles[:limit]

