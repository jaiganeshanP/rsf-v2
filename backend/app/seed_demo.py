"""Idempotent synthetic demo seed for Organization & Admin Portal testing.

NEVER mixed into the authoritative v3_1 workbook importer. All seeded employee
and assessment records carry is_synthetic_demo=True.
"""
from __future__ import annotations

import sys
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.auth import upsert_user
from app.database import SessionLocal
from app.models import (
    Employee,
    EmployeeSkillAssessment,
    JobRole,
    Skill,
    Assessment,
    AssessmentSkill,
    AssessmentQuestion,
    AssessmentSchedule,
    AssessmentAssignment,
    CompanyMobilitySettings,
    CareerPath,
    EmployeeCareerAspiration,
    CareerMoveDecision,
)
from app.services.collection.registry import seed_global_sources_registry
from app.services.market_research import seed_priority_market_jds
from sqlalchemy import select

DEMO_PASSWORD = "demo-password-123"


def run_seed_demo(db: Session, *, include_synthetic_market: bool = False) -> dict[str, int]:
    # Verify KB is imported before seeding org-scoped demo data
    r001 = db.get(JobRole, "R001")
    if r001 is None:
        raise RuntimeError(
            "Framework KB not found. Run 'python -m app.importer ...' before seed_demo."
        )

    demo_employees = [
        {
            "id": "E001",
            "company_id": "C001",
            "department_id": "D001",
            "role_id": "R001",
            "manager_id": "M001",
            "full_name": "Rahul Sharma (Demo)",
            "email": "emp.finedge@rsf.local",
        },
        {
            "id": "E002",
            "company_id": "C001",
            "department_id": "D002",
            "role_id": "R004",
            "manager_id": "M001",
            "full_name": "Priya Nair (Demo)",
            "email": "priya.finedge@rsf.local",
        },
        {
            "id": "E003",
            "company_id": "C002",
            "department_id": "D005",
            "role_id": "R013",
            "manager_id": "M002",
            "full_name": "Maya Patel (Demo)",
            "email": "maya.medicore@rsf.local",
        },
    ]

    demo_employees.append(dict(id="M001",company_id="C001",department_id="D001",role_id="R001",manager_id=None,full_name="FinEdge Manager (Demo)",email="mgr.finedge@rsf.local"))

    for emp_data in demo_employees:
        existing = db.get(Employee, emp_data["id"])
        if existing is None:
            db.add(Employee(**emp_data, is_synthetic_demo=True))
        else:
            for k, v in emp_data.items():
                setattr(existing, k, v)
            existing.is_synthetic_demo = True
    db.flush()

    demo_users = [
        ("platform@rsf.local", "Platform Admin (Demo)", "platform_admin", None, None),
        ("hr.finedge@rsf.local", "FinEdge HR Admin (Demo)", "hr_admin", "C001", None),
        ("mgr.finedge@rsf.local", "FinEdge Manager (Demo)", "manager", "C001", "M001"),
        ("emp.finedge@rsf.local", "Rahul Sharma (Demo)", "employee", "C001", "E001"),
        ("hr.medicore@rsf.local", "MediCore HR Admin (Demo)", "hr_admin", "C002", None),
        ("hr.cloudnova@rsf.local", "CloudNova HR Admin (Demo)", "hr_admin", "C003", None),
    ]
    for email, name, role, cid, eid in demo_users:
        upsert_user(
            db,
            email=email,
            full_name=name,
            password=DEMO_PASSWORD,
            role=role,
            company_id=cid,
            employee_id=eid,
        )
    db.flush()

    # Synthetic assessments demonstrating:
    # - Official Validated / Manager assessed
    # - Newer Self-assessed that must NOT override older official level
    # - Below requirement gaps
    # - Unassessed skills (omitted intentionally -> never 0)
    # - Historical assessment on archived skill S057 (excluded from R001 gaps, kept in history)
    assessments = [
        (
            "DEMO-E001-S001-1",
            "C001",
            "E001",
            "S001",
            4,
            "Validated",
            date(2026, 9, 10),
            "SQL Practical Lab",
            "Completed timed analytical SQL query optimisation lab.",
        ),
        (
            "DEMO-E001-S002-1",
            "C001",
            "E001",
            "S002",
            2,
            "Manager assessed",
            date(2026, 8, 15),
            "FinEdge Manager (Demo)",
            "Reviewed quarterly ETL scripts; requires mentoring on pandas optimisation.",
        ),
        (
            "DEMO-E001-S002-2",
            "C001",
            "E001",
            "S002",
            4,
            "Self-assessed",
            date(2026, 10, 20),
            None,
            "Self-rated L4 after completing internal Python course (unverified).",
        ),
        (
            "DEMO-E001-S003-1",
            "C001",
            "E001",
            "S003",
            3,
            "Validated",
            date(2026, 7, 20),
            "Spreadsheet Assessment",
            "Passed financial reconciliation pivot & lookup benchmark.",
        ),
        (
            "DEMO-E001-S004-1",
            "C001",
            "E001",
            "S004",
            4,
            "Self-assessed",
            date(2026, 10, 5),
            None,
            "Built sample Power BI dashboard (unverified self-assessment; official status stays not_assessed).",
        ),
        (
            "DEMO-E001-S057-1",
            "C001",
            "E001",
            "S057",
            2,
            "Validated",
            date(2024, 3, 1),
            "Legacy Audit",
            "Historical LIBOR Rate Reporting record preserved even after S057 was archived.",
        ),
        (
            "DEMO-E003-S001-1",
            "C002",
            "E003",
            "S001",
            3,
            "Manager assessed",
            date(2026, 9, 1),
            "Clinical Lead",
            "Clinical SQL reporting review.",
        ),
    ]

    inserted_assessments = 0
    for uid, cid, eid, sid, lvl, prov, on_date, assessor, ev in assessments:
        existing = db.execute(
            select(EmployeeSkillAssessment).where(
                EmployeeSkillAssessment.source_key == uid
            )
        ).scalar_one_or_none()
        if existing is None:
            db.add(
                EmployeeSkillAssessment(
                    assessment_uid=uid,
                    company_id=cid,
                    employee_id=eid,
                    skill_id=sid,
                    assessed_level=lvl,
                    provenance=prov,
                    assessed_on=on_date,
                    assessor_name=assessor,
                    evidence=ev,
                    source_system="seed_demo",
                    source_key=uid,
                    is_synthetic_demo=True,
                    recorded_at=datetime.now(timezone.utc),
                )
            )
            inserted_assessments += 1

    # v0.5.0 Assessment Management demo assessment and assignment
    existing_asm = db.query(Assessment).filter(Assessment.company_id == "C001").first()
    if not existing_asm:
        from datetime import timedelta
        asm = Assessment(
            assessment_uid="ASM-DEMO-FIN-001",
            company_id="C001",
            title="Financial Data Analytics Certification Exam",
            description="Comprehensive evaluation of SQL financial aggregations and Python analytical queries.",
            assessment_type="exam",
            target_role_id="R001",
            target_proficiency_level=3,
            time_limit_minutes=30,
            passing_score_percent=70.0,
            max_attempts=10,
            is_auto_graded=True,
            requires_manager_review=False,
            status="active",
        )
        db.add(asm)
        db.flush()

        s1 = db.query(Skill).filter(Skill.id == "S001").first()
        s2 = db.query(Skill).filter(Skill.id == "S002").first()
        if s1:
            db.add(AssessmentSkill(assessment_id=asm.id, skill_id=s1.id, target_level=3, weight=1.0))
        if s2:
            db.add(AssessmentSkill(assessment_id=asm.id, skill_id=s2.id, target_level=3, weight=1.0))

        db.add(AssessmentQuestion(
            question_uid="Q-FIN-001",
            assessment_id=asm.id,
            skill_id=s1.id if s1 else None,
            question_text="Which SQL clause is used to filter aggregated group records?",
            question_type="single_choice",
            options_json=[
                {"id": "a", "text": "WHERE"},
                {"id": "b", "text": "HAVING"},
                {"id": "c", "text": "GROUP BY"},
                {"id": "d", "text": "ORDER BY"},
            ],
            correct_answers_json=["b"],
            explanation="HAVING filters groups created by GROUP BY, while WHERE filters individual rows before grouping.",
            points=5.0,
            sequence_order=1,
        ))

        db.add(AssessmentQuestion(
            question_uid="Q-FIN-002",
            assessment_id=asm.id,
            skill_id=s2.id if s2 else None,
            question_text="Select all valid Pandas methods for aggregating financial timeseries data:",
            question_type="multiple_choice",
            options_json=[
                {"id": "a", "text": "resample"},
                {"id": "b", "text": "groupby"},
                {"id": "c", "text": "pivot_table"},
                {"id": "d", "text": "truncate_all"},
            ],
            correct_answers_json=["a", "b", "c"],
            explanation="resample, groupby, and pivot_table are core pandas aggregation functions; truncate_all is invalid.",
            points=5.0,
            sequence_order=2,
        ))

        now_dt = datetime.now(timezone.utc)
        sch = AssessmentSchedule(
            schedule_uid="SCH-DEMO-FIN-001",
            company_id="C001",
            assessment_id=asm.id,
            title="Q4 2026 Financial Analytics Certification Window",
            start_time=now_dt - timedelta(days=1),
            end_time=now_dt + timedelta(days=30),
            timezone="Asia/Kolkata",
            is_proctored=False,
        )
        db.add(sch)
        db.flush()

        emp_r = db.query(Employee).filter(Employee.id == "E001").first()
        if emp_r:
            db.add(AssessmentAssignment(
                assignment_uid="ASG-DEMO-FIN-001",
                company_id="C001",
                assessment_id=asm.id,
                employee_id=emp_r.id,
                schedule_id=sch.id,
                assigned_by_user_id=None,
                status="assigned",
                due_date=sch.end_time,
            ))

    # Seed Company Mobility Settings (CM-07)
    for cid in ["C001", "C002", "C003"]:
        existing_setting = db.execute(select(CompanyMobilitySettings).where(CompanyMobilitySettings.company_id == cid)).scalar_one_or_none()
        if not existing_setting:
            db.add(CompanyMobilitySettings(
                id=f"CMS-{cid}",
                company_id=cid,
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
            ))

    # Seed Official Career Paths (CM-01, CM-02)
    demo_paths = [
        {"id": "CP-R001-R002", "company_id": "C001", "from_role_id": "R001", "to_role_id": "R002", "movement_type": "lateral", "typical_months": 18, "status": "Published"},
        {"id": "CP-R001-R010", "company_id": "C001", "from_role_id": "R001", "to_role_id": "R010", "movement_type": "cross_functional", "typical_months": 24, "status": "Published"},
        {"id": "CP-R004-R005", "company_id": "C001", "from_role_id": "R004", "to_role_id": "R005", "movement_type": "lateral", "typical_months": 12, "status": "Published"},
        {"id": "CP-R004-R012", "company_id": "C001", "from_role_id": "R004", "to_role_id": "R012", "movement_type": "cross_functional", "typical_months": 24, "status": "Draft"},
        {"id": "CP-R033-R031", "company_id": "C003", "from_role_id": "R033", "to_role_id": "R031", "movement_type": "lateral", "typical_months": 18, "status": "Published"},
        {"id": "CP-R031-R032", "company_id": "C003", "from_role_id": "R031", "to_role_id": "R032", "movement_type": "lateral", "typical_months": 24, "status": "Published"},
    ]
    for dp in demo_paths:
        existing_cp = db.execute(select(CareerPath).where(CareerPath.id == dp["id"])).scalar_one_or_none()
        if not existing_cp:
            db.add(CareerPath(
                id=dp["id"],
                company_id=dp["company_id"],
                from_role_id=dp["from_role_id"],
                to_role_id=dp["to_role_id"],
                movement_type=dp["movement_type"],
                level_change=0,
                typical_months_in_role=dp["typical_months"],
                approval_required=True,
                status=dp["status"],
                version=1,
            ))

    # Seed Employee Career Aspirations (CM-08, CM-10)
    # E001 shares with manager
    if not db.execute(select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == "E001", EmployeeCareerAspiration.aspiration_type == "PRIMARY")).scalar_one_or_none():
        db.add(EmployeeCareerAspiration(
            id="ASP-DEMO-001",
            employee_id="E001",
            target_role_id="R002",
            aspiration_type="PRIMARY",
            shared_with_manager=True,
            notes="Targeting BI Analyst specialization in Q3",
        ))
    if not db.execute(select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == "E001", EmployeeCareerAspiration.aspiration_type == "SECONDARY")).scalar_one_or_none():
        db.add(EmployeeCareerAspiration(
            id="ASP-DEMO-002",
            employee_id="E001",
            target_role_id="R010",
            aspiration_type="SECONDARY",
            shared_with_manager=True,
            notes="Secondary interest in Product Analytics",
        ))

    # E002 does NOT share with manager (privacy isolation test CM-10)
    if not db.execute(select(EmployeeCareerAspiration).where(EmployeeCareerAspiration.employee_id == "E002", EmployeeCareerAspiration.aspiration_type == "PRIMARY")).scalar_one_or_none():
        db.add(EmployeeCareerAspiration(
            id="ASP-DEMO-003",
            employee_id="E002",
            target_role_id="R012",
            aspiration_type="PRIMARY",
            shared_with_manager=False,
            notes="Personal goal: move to Product Management",
        ))

    db.commit()
    from app.services.competency_breakdown import seed_skill_level_competencies
    comp_count = seed_skill_level_competencies(db)
    jd_seed = seed_priority_market_jds(db, include_kb_and_catalog=True) if include_synthetic_market else {"inserted_postings":0}
    registry_seed = seed_global_sources_registry(db, target_min_sources=520)
    return {
        "employees": len(demo_employees),
        "users": len(demo_users),
        "new_assessments": inserted_assessments,
        "competencies_seeded": comp_count,
        "market_jds_inserted": jd_seed["inserted_postings"],
        "global_sources_total": registry_seed["total_sources"],
    }


def main() -> int:
    db = SessionLocal()
    try:
        counts = run_seed_demo(db)
        print("Synthetic demo seed complete:", counts)
        return 0
    except Exception as exc:
        print(f"Seed failed: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())

