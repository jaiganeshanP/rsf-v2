"""Competency Recognition & Experience-Aware Role Mapping Engine (v0.6.0)

Implements:
1. Experience-Aware Role Gap Analysis:
   - Combines official role requirements, verified employment history, declared skill claims,
     diagnostic assessment results, and verified proficiency records.
   - Distinguishes clearly between claimed proficiency, diagnostic results, and verified proficiency.
   - Categorizes skills into:
     - Skills already demonstrated (verified >= required)
     - Skills needing validation (claimed but unverified)
     - Missing foundation competencies (required but not claimed or demonstrated)
     - Required next proficiency levels
2. Personalized Roadmap Generation:
   - Assigns only unmet competencies.
   - Skips unnecessary foundation learning based on recognized prior competencies.
   - Supplements higher levels (L3–L5) with relevant practical assessments.
   - Generates daily learning tasks and estimated study time.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from app.models import (
    DiagnosticAssessment,
    DiagnosticSkillResult,
    Employee,
    EmployeeEmploymentRecord,
    EmployeeSkillAssessment,
    EmployeeSkillClaim,
    JobRole,
    RoleSkillMapping,
    Skill,
)
from app.services.adaptive_proficiency import evaluate_adaptive_proficiency
from app.services.learning_engine import generate_learning_roadmap
from app.services.proficiency_records import latest_verified_by_skill


def compute_experience_aware_role_gaps(
    db: Session,
    *,
    employee_id: str,
    target_role_id: str,
    scoped_company_id: str | None = None,
) -> dict[str, Any]:
    """Calculate experience-aware role skill gaps combining employment history,
    declared skill claims, diagnostic results, and verified proficiency.
    """
    emp = db.get(Employee, employee_id)
    if not emp:
        raise ValueError(f"Employee '{employee_id}' not found")
    if scoped_company_id and emp.company_id != scoped_company_id:
        raise ValueError("Tenant isolation: employee belongs to a different organisation")

    role = db.execute(
        select(JobRole)
        .options(joinedload(JobRole.mappings).joinedload(RoleSkillMapping.skill))
        .where(JobRole.id == target_role_id)
    ).unique().scalar_one_or_none()
    if not role:
        raise ValueError(f"Role '{target_role_id}' not found")
    if role.company_id != emp.company_id:
        raise ValueError("Tenant isolation: role belongs to a different organisation")

    # 1. Experience Analysis
    emp_records = db.execute(
        select(EmployeeEmploymentRecord)
        .where(EmployeeEmploymentRecord.employee_id == employee_id)
        .order_by(desc(EmployeeEmploymentRecord.start_date))
    ).scalars().all()

    total_months = sum(r.duration_months for r in emp_records)
    verified_months = sum(r.duration_months for r in emp_records if r.hr_verification_status == "verified")
    total_years = round(total_months / 12.0, 1)
    verified_years = round(verified_months / 12.0, 1)

    # Experience Seniority Tier
    if verified_years >= 7.0 or total_years >= 8.0:
        seniority_tier = "Principal / Lead"
    elif verified_years >= 4.0 or total_years >= 5.0:
        seniority_tier = "Senior"
    elif verified_years >= 2.0 or total_years >= 2.0:
        seniority_tier = "Mid-Level"
    elif total_years >= 0.5:
        seniority_tier = "Junior / Associate"
    else:
        seniority_tier = "Fresher / Entry"

    # 2. Declared Claims
    claims = db.execute(
        select(EmployeeSkillClaim).where(EmployeeSkillClaim.employee_id == employee_id)
        .order_by(EmployeeSkillClaim.created_at, EmployeeSkillClaim.id)
    ).scalars().all()
    claims_by_skill = {c.skill_id: c for c in claims}

    # 3. Diagnostic Results
    diag_results = db.execute(
        select(DiagnosticSkillResult)
        .join(DiagnosticAssessment)
        .where(DiagnosticAssessment.employee_id == employee_id)
        .order_by(desc(DiagnosticSkillResult.created_at))
    ).scalars().all()
    latest_diag_by_skill: dict[str, DiagnosticSkillResult] = {}
    for dr in diag_results:
        if dr.skill_id not in latest_diag_by_skill:
            latest_diag_by_skill[dr.skill_id] = dr

    # 4. Official Verified Assessments
    assessments = db.execute(
        select(EmployeeSkillAssessment)
        .where(EmployeeSkillAssessment.employee_id == employee_id)
        .order_by(desc(EmployeeSkillAssessment.assessed_level), desc(EmployeeSkillAssessment.assessed_on))
    ).scalars().all()

    official_by_skill = latest_verified_by_skill(assessments, company_id=emp.company_id)

    # 5. Evaluate each role required skill
    active_mappings = [m for m in role.mappings if m.lifecycle_status == "Active"]

    skills_demonstrated = []
    skills_needing_validation = []
    missing_foundation = []
    all_skill_gaps = []

    demonstrated_count = 0
    total_required_skills = len(active_mappings)

    for m in active_mappings:
        skill = m.skill
        sid = m.skill_id
        req_level = m.required_level
        importance = m.importance

        verified_asm = official_by_skill.get(sid)
        verified_level = verified_asm.assessed_level if verified_asm else None

        claim = claims_by_skill.get(sid)
        claimed_level = claim.claimed_level if claim else None

        diag_res = latest_diag_by_skill.get(sid)

        # Adaptive evaluation
        eval_res = evaluate_adaptive_proficiency(
            required_level=req_level,
            verified_level=verified_level,
            self_assessed_level=claimed_level,
        )

        item_data = {
            "skill_id": sid,
            "skill_name": skill.name,
            "category": skill.category,
            "required_level": req_level,
            "importance": importance,
            "verified_level": verified_level,
            "claimed_level": claimed_level,
            "status": eval_res.status,
            "status_label": eval_res.status_label,
            "gap_levels": eval_res.gap_levels,
            "recommended_levels": eval_res.recommended_levels,
            "next_recommended_level": eval_res.next_recommended_level,
            "skip_levels": eval_res.skip_levels,
            "skip_message": eval_res.skip_message,
            "claim_evidence_source": claim.evidence_source if claim else None,
            "claim_confidence": claim.extraction_confidence if claim else None,
            "diagnostic_status": (
                "passed" if diag_res and diag_res.passed else ("failed" if diag_res else "not_taken")
            ),
            "diagnostic_score": diag_res.score_percent if diag_res else None,
        }

        all_skill_gaps.append(item_data)

        if eval_res.status in ["meets_requirement", "exceeds_requirement"]:
            skills_demonstrated.append(item_data)
            demonstrated_count += 1
        elif claim is not None and verified_level is None:
            # Claimed by employee but not yet officially verified
            skills_needing_validation.append(item_data)
        elif verified_level is not None and verified_level < req_level:
            # In progress upgrade needed
            skills_needing_validation.append(item_data)
        else:
            # Not claimed and not verified
            missing_foundation.append(item_data)

    # Readiness Indicator: based strictly on verified coverage of role skills
    readiness_score = (
        round((demonstrated_count / total_required_skills) * 100.0, 1)
        if total_required_skills > 0
        else 0.0
    )

    return {
        "employee": {
            "id": emp.id,
            "full_name": emp.full_name,
            "email": emp.email,
            "company_id": emp.company_id,
        },
        "role": {
            "id": role.id,
            "job_title": role.job_title,
            "job_family": role.job_family,
            "career_level": role.career_level,
            "total_skills_count": total_required_skills,
        },
        "experience_profile": {
            "total_experience_years": total_years,
            "verified_experience_years": verified_years,
            "seniority_tier": seniority_tier,
            "employment_records_count": len(emp_records),
            "hr_verified_records_count": sum(1 for r in emp_records if r.hr_verification_status == "verified"),
            "policy_notice": "Employment duration verified by HR. Technical proficiency certified separately via competency assessment.",
        },
        "readiness_indicator": {
            "readiness_percent": readiness_score,
            "demonstrated_skills_count": demonstrated_count,
            "skills_needing_validation_count": len(skills_needing_validation),
            "missing_foundation_count": len(missing_foundation),
            "total_required_skills": total_required_skills,
        },
        "skills_already_demonstrated": skills_demonstrated,
        "skills_needing_validation": skills_needing_validation,
        "missing_foundation_competencies": missing_foundation,
        "all_skill_gaps": all_skill_gaps,
    }


def generate_experience_aware_roadmap(
    db: Session,
    *,
    employee_id: str,
    target_role_id: str,
    daily_commitment_minutes: int = 30,
) -> dict[str, Any]:
    """Generate a personalized learning roadmap that incorporates prior skill recognition,
    skips demonstrated levels, schedules validation diagnostics for claimed skills,
    and assigns practical tasks for higher levels (L3–L5).
    """
    gaps_analysis = compute_experience_aware_role_gaps(
        db,
        employee_id=employee_id,
        target_role_id=target_role_id,
    )

    # Use learning engine to generate foundational & adaptive stages
    roadmap = generate_learning_roadmap(
        db,
        target_role_id=target_role_id,
        employee_id=employee_id,
        daily_commitment_minutes=daily_commitment_minutes,
        generation_source="experience_aware_engine_v060",
    )

    # Enrich roadmap output with experience-aware diagnostic suggestions
    skills_to_validate = [
        s["skill_id"] for s in gaps_analysis["skills_needing_validation"] if s["claimed_level"]
    ]

    roadmap["experience_context"] = {
        "seniority_tier": gaps_analysis["experience_profile"]["seniority_tier"],
        "verified_experience_years": gaps_analysis["experience_profile"]["verified_experience_years"],
        "readiness_percent": gaps_analysis["readiness_indicator"]["readiness_percent"],
        "recommended_diagnostic_skills": skills_to_validate[:5],  # top 5 claimed skills to validate immediately
        "practical_assessments_required": [
            s["skill_id"] for s in gaps_analysis["all_skill_gaps"] if s["required_level"] >= 3 and s["status"] not in ("meets_requirement", "exceeds_requirement")
        ],
    }

    return roadmap
