"""
Role Skill Framework - Workforce Intelligence Engine (Module 13)
PRD v3.0 Sections 17.1-17.6, Section 21.8, Section 27 (Privacy Suppression)
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.models import (
    Company,
    Department,
    Employee,
    JobRole,
    RoleSkillMapping,
    Skill,
    EmployeeSkillAssessment,
    EmployeeCareerAspiration,
    CareerPath,
)
from app.schemas import (
    CompanyIntelligenceSummary,
    DepartmentIntelligenceItem,
    CriticalSkillShortageItem,
    SkillCoverageHeatmapItem,
    MobilityPipelineRoleSummary,
)
from app.services.career_mobility_engine import calculate_employee_readiness


def get_company_intelligence_summary(
    db: Session,
    company_id: str,
    department_id: Optional[str] = None,
    job_family: Optional[str] = None,
    min_group_size: int = 5,
    user_role: str = "employee",
) -> CompanyIntelligenceSummary:
    """
    Computes company-wide and department-filtered workforce intelligence metrics.
    Strictly uses active mappings (Section 17.6).
    Enforces privacy suppression for groups smaller than min_group_size (Section 17.5 & Section 27).
    """
    company = db.query(Company).filter(Company.id == company_id).first()
    company_name = company.name if company else company_id

    # Base query for employees
    emp_query = db.query(Employee).filter(Employee.company_id == company_id)
    if department_id:
        emp_query = emp_query.filter(Employee.department_id == department_id)
    employees = emp_query.all()
    total_employees = len(employees)

    # Base query for roles
    role_query = db.query(JobRole).filter(
        JobRole.company_id == company_id,
    )
    if department_id:
        role_query = role_query.filter(JobRole.department_id == department_id)
    if job_family:
        role_query = role_query.filter(JobRole.job_family == job_family)
    roles = role_query.all()
    total_roles = len(roles)
    role_ids = [r.id for r in roles]

    # Active-only role skill mappings (Section 17.6)
    mapping_query = db.query(RoleSkillMapping).filter(
        RoleSkillMapping.company_id == company_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )
    if job_family:
        employees = [employee for employee in employees if employee.role_id in role_ids]
        total_employees = len(employees)
    if department_id or job_family:
        mapping_query = mapping_query.filter(RoleSkillMapping.role_id.in_(role_ids))
    mappings = mapping_query.all()

    distinct_active_skills = {m.skill_id for m in mappings}
    total_mapped_skills = len(distinct_active_skills)

    roles_with_mappings = {m.role_id for m in mappings}
    roles_with_complete_profiles = len(roles_with_mappings.intersection(set(role_ids)))

    # Assessed employees
    assessed_emp_ids = set()
    all_assessments = (
        db.query(EmployeeSkillAssessment)
        .filter(EmployeeSkillAssessment.company_id == company_id)
        .all()
    )
    for a in all_assessments:
        if a.employee_id in {e.id for e in employees}:
            assessed_emp_ids.add(a.employee_id)

    employees_assessed = len(assessed_emp_ids)
    assessment_coverage_pct = (
        round((employees_assessed / total_employees) * 100, 1) if total_employees > 0 else 0.0
    )

    # Emerging skills count from active mappings
    emerging_skills_count = len({m.skill_id for m in mappings if m.skill_trend == "Emerging"})

    # Pre-index role required proficiencies
    # role_id -> {skill_id: required_level}
    role_reqs: Dict[str, Dict[str, int]] = {}
    for m in mappings:
        if m.role_id not in role_reqs:
            role_reqs[m.role_id] = {}
        role_reqs[m.role_id][m.skill_id] = m.required_level

    # Pre-index employee assessed proficiencies (anti-degradation / highest assessed level)
    # employee_id -> {skill_id: assessed_level}
    emp_skills: Dict[str, Dict[str, int]] = {}
    for a in all_assessments:
        if a.employee_id not in emp_skills:
            emp_skills[a.employee_id] = {}
        curr = emp_skills[a.employee_id].get(a.skill_id, 0)
        emp_skills[a.employee_id][a.skill_id] = max(curr, a.assessed_level or 0)

    # Calculate gap distribution and critical skill shortages
    gap_dist = {
        "No Gap": 0,
        "Low (1-5)": 0,
        "Moderate (6-15)": 0,
        "Critical (>15)": 0,
    }

    # skill_id -> {roles: set(), emp_gap_count: int, total_deficit: int, req_sum: int, curr_sum: int, count: int}
    skill_deficit_tracker: Dict[str, Dict[str, Any]] = {}

    for emp in employees:
        reqs = role_reqs.get(emp.role_id, {})
        emp_prof = emp_skills.get(emp.id, {})
        emp_total_gap = 0

        for skill_id, req_lvl in reqs.items():
            curr_lvl = emp_prof.get(skill_id, 0)
            diff = max(0, req_lvl - curr_lvl)
            emp_total_gap += diff

            if skill_id not in skill_deficit_tracker:
                skill_deficit_tracker[skill_id] = {
                    "roles": set(),
                    "emp_gap_count": 0,
                    "total_deficit": 0,
                    "req_sum": 0,
                    "curr_sum": 0,
                    "eval_count": 0,
                }
            skill_deficit_tracker[skill_id]["roles"].add(emp.role_id)
            skill_deficit_tracker[skill_id]["eval_count"] += 1
            skill_deficit_tracker[skill_id]["req_sum"] += req_lvl
            skill_deficit_tracker[skill_id]["curr_sum"] += curr_lvl
            if diff > 0:
                skill_deficit_tracker[skill_id]["emp_gap_count"] += 1
                skill_deficit_tracker[skill_id]["total_deficit"] += diff

        if emp_total_gap == 0:
            gap_dist["No Gap"] += 1
        elif emp_total_gap <= 5:
            gap_dist["Low (1-5)"] += 1
        elif emp_total_gap <= 15:
            gap_dist["Moderate (6-15)"] += 1
        else:
            gap_dist["Critical (>15)"] += 1

    # Format critical skill shortages
    skill_objs = {
        s.id: s
        for s in db.query(Skill).filter(Skill.id.in_(list(skill_deficit_tracker.keys()))).all()
    }
    shortages_list: List[CriticalSkillShortageItem] = []
    skill_trend_map = {m.skill_id: m.skill_trend for m in mappings}
    for skill_id, data in skill_deficit_tracker.items():
        if data["total_deficit"] > 0:
            s_obj = skill_objs.get(skill_id)
            name = s_obj.name if s_obj else skill_id
            cat = s_obj.category if s_obj else "General"
            trend = skill_trend_map.get(skill_id, "Current")
            eval_c = max(1, data["eval_count"])
            shortages_list.append(
                CriticalSkillShortageItem(
                    skill_id=skill_id,
                    skill_name=name,
                    category=cat,
                    trend=trend,
                    roles_requiring_count=len(data["roles"]),
                    employees_with_gap_count=data["emp_gap_count"],
                    total_gap_points_deficit=data["total_deficit"],
                    avg_required_level=round(data["req_sum"] / eval_c, 1),
                    avg_current_level=round(data["curr_sum"] / eval_c, 1),
                )
            )
    shortages_list.sort(key=lambda x: x.total_gap_points_deficit, reverse=True)
    critical_shortages = shortages_list[:10]

    # Department Breakdown with Privacy Suppression (Section 17.5 & 27)
    departments = db.query(Department).filter(Department.company_id == company_id).all()
    dept_items: List[DepartmentIntelligenceItem] = []
    can_bypass_privacy = user_role in ["super_admin", "admin", "hr_admin"]

    for d in departments:
        dept_emps = [e for e in employees if e.department_id == d.id]
        d_total = len(dept_emps)
        if d_total == 0:
            continue

        # Check suppression threshold
        is_suppressed = d_total < min_group_size and not can_bypass_privacy

        if is_suppressed:
            dept_items.append(
                DepartmentIntelligenceItem(
                    department_id=d.id,
                    department_name=d.name,
                    total_employees=0,  # masked
                    assessed_employees=0,  # masked
                    assessment_rate_pct=0.0,
                    avg_gap_points=0.0,
                    critical_gap_roles_count=0,
                    is_suppressed=True,
                )
            )
        else:
            d_assessed = len([e for e in dept_emps if e.id in assessed_emp_ids])
            d_rate = round((d_assessed / d_total) * 100, 1) if d_total else 0.0

            # Dept gap points
            d_gap_sum = 0
            for e in dept_emps:
                r_reqs = role_reqs.get(e.role_id, {})
                e_prof = emp_skills.get(e.id, {})
                d_gap_sum += sum(max(0, req - e_prof.get(s, 0)) for s, req in r_reqs.items())
            avg_gaps = round(d_gap_sum / d_total, 1) if d_total else 0.0

            # Count roles in dept with critical gaps
            d_roles = [r for r in roles if r.department_id == d.id]
            crit_roles = 0
            for r in d_roles:
                r_emps = [e for e in dept_emps if e.role_id == r.id]
                if r_emps:
                    role_gap_total = sum(
                        sum(
                            max(0, req - emp_skills.get(e.id, {}).get(s, 0))
                            for s, req in role_reqs.get(r.id, {}).items()
                        )
                        for e in r_emps
                    )
                    if (role_gap_total / len(r_emps)) > 10:
                        crit_roles += 1

            dept_items.append(
                DepartmentIntelligenceItem(
                    department_id=d.id,
                    department_name=d.name,
                    total_employees=d_total,
                    assessed_employees=d_assessed,
                    assessment_rate_pct=d_rate,
                    avg_gap_points=avg_gaps,
                    critical_gap_roles_count=crit_roles,
                    is_suppressed=False,
                )
            )

    # Potential internal mobility & roles without pipeline (CM-01 to CM-16 / Section 21.8)
    emp_ids = [e.id for e in employees]
    aspirations = (
        db.query(EmployeeCareerAspiration)
        .filter(EmployeeCareerAspiration.employee_id.in_(emp_ids))
        .all()
    ) if emp_ids else []
    published_paths = (
        db.query(CareerPath)
        .filter(
            CareerPath.company_id == company_id,
            CareerPath.status == "Published",
        )
        .all()
    )

    ready_candidates_by_role: Dict[str, int] = {r.id: 0 for r in roles}
    mobile_employees = set()

    for asp in aspirations:
        try:
            readiness = calculate_employee_readiness(db, asp.employee_id, asp.target_role_id)
            if readiness.share_met_percent >= 70.0:
                mobile_employees.add(asp.employee_id)
                if asp.target_role_id in ready_candidates_by_role:
                    ready_candidates_by_role[asp.target_role_id] += 1
        except Exception:
            pass

    for path in published_paths:
        source_emps = [e for e in employees if e.role_id == path.from_role_id]
        for se in source_emps:
            try:
                readiness = calculate_employee_readiness(db, se.id, path.to_role_id)
                if readiness.share_met_percent >= 70.0:
                    mobile_employees.add(se.id)
                    if path.to_role_id in ready_candidates_by_role:
                        ready_candidates_by_role[path.to_role_id] += 1
            except Exception:
                pass

    potential_mobility_count = len(mobile_employees)
    roles_without_pipeline_count = sum(1 for r_id, count in ready_candidates_by_role.items() if count == 0)

    return CompanyIntelligenceSummary(
        company_id=company_id,
        company_name=company_name,
        total_employees=total_employees,
        total_roles=total_roles,
        total_mapped_skills=total_mapped_skills,
        roles_with_complete_profiles=roles_with_complete_profiles,
        employees_assessed=employees_assessed,
        assessment_coverage_pct=assessment_coverage_pct,
        emerging_skills_count=emerging_skills_count,
        potential_mobility_count=potential_mobility_count,
        roles_without_pipeline_count=roles_without_pipeline_count,
        gap_distribution=gap_dist,
        critical_shortages=critical_shortages,
        department_breakdown=dept_items,
        reporting_period="FY2026 / Active Framework",
        last_refreshed_at=datetime.now(timezone.utc).isoformat(),
        privacy_threshold=min_group_size,
    )


def get_skill_coverage_heatmap(
    db: Session,
    company_id: str,
    department_id: Optional[str] = None,
    min_group_size: int = 5,
) -> List[SkillCoverageHeatmapItem]:
    """
    Evaluates skill coverage across roles and verified employee capabilities.
    Section 17.3 Heatmap visualization.
    """
    # Active role skill mappings
    mapping_query = db.query(RoleSkillMapping).filter(
        RoleSkillMapping.company_id == company_id,
        RoleSkillMapping.lifecycle_status == "Active",
        RoleSkillMapping.approval_status == "Published",
    )
    if department_id:
        dept_roles = (
            db.query(JobRole.id)
            .filter(JobRole.company_id == company_id, JobRole.department_id == department_id)
            .all()
        )
        mapping_query = mapping_query.filter(RoleSkillMapping.role_id.in_([r[0] for r in dept_roles]))
    mappings = mapping_query.all()

    # Pre-index mappings by skill_id
    # skill_id -> list of RoleSkillMapping
    skill_maps: Dict[str, List[RoleSkillMapping]] = {}
    for m in mappings:
        if m.skill_id not in skill_maps:
            skill_maps[m.skill_id] = []
        skill_maps[m.skill_id].append(m)

    # Assessments in company
    assessments = (
        db.query(EmployeeSkillAssessment)
        .filter(EmployeeSkillAssessment.company_id == company_id)
        .all()
    )
    # skill_id -> employee_id -> max verified level
    emp_skill_verified: Dict[str, Dict[str, int]] = {}
    for a in assessments:
        if a.skill_id not in emp_skill_verified:
            emp_skill_verified[a.skill_id] = {}
        curr = emp_skill_verified[a.skill_id].get(a.employee_id, 0)
        emp_skill_verified[a.skill_id][a.employee_id] = max(curr, a.assessed_level or 0)

    # Get skill models
    all_skills = {
        s.id: s
        for s in db.query(Skill).filter(Skill.id.in_(list(skill_maps.keys()))).all()
    }

    # Employees in scope
    emp_query = db.query(Employee).filter(Employee.company_id == company_id)
    if department_id:
        emp_query = emp_query.filter(Employee.department_id == department_id)
    employees = emp_query.all()
    emp_role_map = {e.id: e.role_id for e in employees}

    heatmap: List[SkillCoverageHeatmapItem] = []

    for skill_id, maps in skill_maps.items():
        s_obj = all_skills.get(skill_id)
        name = s_obj.name if s_obj else skill_id
        cat = s_obj.category if s_obj else "General"
        trend = maps[0].skill_trend if maps else "Current"

        roles_requiring = len({m.role_id for m in maps})
        role_req_dict = {m.role_id: m.required_level for m in maps}

        # Employees who are in roles requiring this skill
        target_emps = [e_id for e_id, r_id in emp_role_map.items() if r_id in role_req_dict]
        evaluated_count = len(target_emps)
        if evaluated_count < min_group_size:
            continue

        proficient_count = 0
        skill_emp_levels = emp_skill_verified.get(skill_id, {})
        for e_id in target_emps:
            req_lvl = role_req_dict[emp_role_map[e_id]]
            actual_lvl = skill_emp_levels.get(e_id, 0)
            if actual_lvl >= req_lvl:
                proficient_count += 1

        coverage_pct = round((proficient_count / evaluated_count) * 100, 1)

        # Risk classification
        if coverage_pct >= 80.0:
            risk = "Low"
        elif coverage_pct >= 60.0:
            risk = "Moderate"
        elif coverage_pct >= 40.0:
            risk = "High"
        else:
            risk = "Critical"

        heatmap.append(
            SkillCoverageHeatmapItem(
                skill_id=skill_id,
                skill_name=name,
                category=cat,
                trend=trend,
                roles_requiring=roles_requiring,
                employees_proficient=proficient_count,
                employees_evaluated=evaluated_count,
                coverage_pct=coverage_pct,
                shortage_risk=risk,
            )
        )

    heatmap.sort(key=lambda x: x.coverage_pct)
    return heatmap


def get_mobility_pipeline_overview(
    db: Session,
    company_id: str,
    department_id: Optional[str] = None,
    min_group_size: int = 0,
    candidate_department_id: str | None = None,
) -> List[MobilityPipelineRoleSummary]:
    """
    Evaluates internal talent pipeline for all published roles in the company.
    Section 21.8 Mobility pipeline table.
    """
    role_query = db.query(JobRole).filter(
        JobRole.company_id == company_id,
    )
    if department_id:
        role_query = role_query.filter(JobRole.department_id == department_id)
    roles = role_query.all()

    # Pre-index departments
    dept_map = {d.id: d.name for d in db.query(Department).filter(Department.company_id == company_id).all()}

    # Incoming paths
    paths = (
        db.query(CareerPath)
        .filter(
            CareerPath.company_id == company_id,
            CareerPath.status == "Published",
        )
        .all()
    )
    incoming_paths_by_role: Dict[str, List[CareerPath]] = {}
    for p in paths:
        if p.to_role_id not in incoming_paths_by_role:
            incoming_paths_by_role[p.to_role_id] = []
        incoming_paths_by_role[p.to_role_id].append(p)

    # Aspirations
    employee_query = db.query(Employee).filter(Employee.company_id == company_id)
    if candidate_department_id:
        employee_query = employee_query.filter(Employee.department_id == candidate_department_id)
    employees = employee_query.all()
    employee_ids_by_role: dict[str, set[str]] = {}
    for employee in employees:
        employee_ids_by_role.setdefault(employee.role_id, set()).add(employee.id)
    emp_ids = [e.id for e in employees]
    aspiration_query = db.query(EmployeeCareerAspiration).filter(EmployeeCareerAspiration.employee_id.in_(emp_ids))
    if candidate_department_id:
        aspiration_query = aspiration_query.filter(EmployeeCareerAspiration.shared_with_manager.is_(True))
    aspirations = aspiration_query.all() if emp_ids else []
    asp_by_target: Dict[str, List[EmployeeCareerAspiration]] = {}
    for a in aspirations:
        if a.target_role_id not in asp_by_target:
            asp_by_target[a.target_role_id] = []
        asp_by_target[a.target_role_id].append(a)

    pipeline_summaries: List[MobilityPipelineRoleSummary] = []

    for role in roles:
        has_paths = role.id in incoming_paths_by_role
        in_paths = incoming_paths_by_role.get(role.id, [])
        in_asps = asp_by_target.get(role.id, [])

        # Collect candidate employee IDs (from incoming paths + aspirations)
        candidate_emp_ids = set()
        for p in in_paths:
            candidate_emp_ids.update(employee_ids_by_role.get(p.from_role_id, set()))
        for a in in_asps:
            candidate_emp_ids.add(a.employee_id)

        if 0 < len(candidate_emp_ids) < min_group_size:
            continue

        ready_now = 0
        ready_6_12m = 0
        ready_12_24m = 0
        long_term = 0

        for emp_id in candidate_emp_ids:
            try:
                readiness = calculate_employee_readiness(db, emp_id, role.id)
                if readiness.readiness_band == "Ready now":
                    ready_now += 1
                elif readiness.readiness_band == "Ready in 6-12 months":
                    ready_6_12m += 1
                elif readiness.readiness_band == "Ready in 12-24 months":
                    ready_12_24m += 1
                else:
                    long_term += 1
            except Exception:
                pass

        # Classify pipeline health
        if ready_now >= 2 or (ready_now >= 1 and ready_6_12m >= 1):
            health = "Healthy"
        elif ready_now >= 1 or ready_6_12m >= 1:
            health = "Developing"
        elif ready_12_24m >= 1 or long_term >= 1:
            health = "Vulnerable"
        else:
            health = "No Pipeline"

        pipeline_summaries.append(
            MobilityPipelineRoleSummary(
                role_id=role.id,
                role_title=role.job_title,
                department_name=dept_map.get(role.department_id, "General"),
                ready_now_count=ready_now,
                ready_6_12m_count=ready_6_12m,
                ready_12_24m_count=ready_12_24m,
                long_term_count=long_term,
                has_incoming_paths=has_paths,
                pipeline_health=health,
            )
        )

    pipeline_summaries.sort(
        key=lambda x: (
            0 if x.pipeline_health == "No Pipeline" else 1 if x.pipeline_health == "Vulnerable" else 2,
            -(x.ready_now_count + x.ready_6_12m_count),
        )
    )
    return pipeline_summaries
