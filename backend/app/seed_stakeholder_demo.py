"""Seed the isolated Acme FinTech Bank stakeholder rehearsal database."""
from __future__ import annotations

import argparse
from datetime import date

from sqlalchemy import func, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.auth import upsert_user
from app.database import get_engine
from app.importer import compute_pixel_id
from app.models import (
    Assessment, AssessmentAssignment, AssessmentQuestion, AssessmentSkill, Company,
    Department, Employee, EmployeeCareerAspiration, EmployeeSkillAssessment,
    EmployeeSkillClaim, JobRole, LearningTask, ProficiencyLevel, RoleSkillMapping,
    Skill, User, WorkforcePlanRole,
)
from app.schemas import WorkforcePlanCreate
from app.services.career_mobility_engine import create_learning_plan_from_readiness_gaps
from app.services.workforce_planning_engine import calculate_workforce_plan, create_workforce_plan

COMPANY = "ACME-DEMO"
DEPARTMENT = "ACME-RISK"
SOURCE_ROLE = "ACME-ANALYST"
TARGET_ROLE = "ACME-SENIOR"
EMPLOYEE = "ACME-MAYA"
MANAGER = "ACME-DANIEL"
PASSWORD = "Acme-demo-only-2026!"
PERSONAS = (
    ("priya", "Priya Shah", "hr_admin", None),
    ("daniel", "Daniel Reyes", "manager", MANAGER),
    ("maya", "Maya Chen", "employee", EMPLOYEE),
    ("aisha", "Aisha Morgan", "expert", None),
    ("sofia", "Sofia Patel", "executive", None),
)
BASELINE = date(2025, 1, 15)


def seed(db: Session) -> bool:
    db.execute(text("SELECT pg_advisory_xact_lock(620151923)"))
    company_ids = set(db.scalars(select(Company.id)))
    if company_ids == {COMPANY} and db.get(Company, COMPANY).name == "Acme FinTech Bank":
        if not db.scalar(select(LearningTask.id).where(LearningTask.task_uid == "ACME-TASK-1")):
            raise ValueError("Acme exists without the seed completion record")
        return False
    if company_ids or db.scalar(select(User.id).limit(1)):
        raise ValueError("Use a dedicated database with no existing tenants or users")

    db.add(Company(id=COMPANY, name="Acme FinTech Bank", industry="Financial Services",
                   industry_domain="Banking"))
    db.flush()
    db.add(Department(id=DEPARTMENT, company_id=COMPANY, name="Risk Analytics"))
    db.flush()

    for level, name in enumerate(("Awareness", "Foundational", "Proficient", "Advanced", "Expert"), 1):
        if db.get(ProficiencyLevel, level) is None:
            db.add(ProficiencyLevel(level=level, name=name, descriptor=f"Proficiency level {level}"))

    for role, title, level in (
        (SOURCE_ROLE, "Risk Data Analyst", "L2"),
        (TARGET_ROLE, "Senior Risk Data Analyst", "L3"),
    ):
        db.add(JobRole(id=role, company_id=COMPANY, department_id=DEPARTMENT, job_title=title,
                       job_family="Risk Analytics", career_level=level, industry="Financial Services"))
    db.flush()

    skills = {}
    for suffix, name, definition in (
        ("SQL", "SQL", "Query and reconcile risk datasets."),
        ("MODELS", "Model Validation", "Test model performance and document limitations."),
        ("CONTROLS", "Risk Control Testing", "Design and test operational risk controls."),
    ):
        skill = db.scalar(select(Skill).where(func.lower(Skill.name) == name.lower()).order_by(Skill.id))
        if skill is None:
            skill = Skill(id=f"ACME-{suffix}", name=name, category="Risk Analytics",
                          skill_type="Technical", definition=definition)
            db.add(skill)
        skills[suffix] = skill.id
    db.flush()

    for role, levels in ((SOURCE_ROLE, (2, 2, 2)), (TARGET_ROLE, (3, 4, 4))):
        for skill, level in zip(skills.values(), levels, strict=True):
            db.add(RoleSkillMapping(
                pixel_id=compute_pixel_id(role, skill), company_id=COMPANY, department_id=DEPARTMENT,
                role_id=role, skill_id=skill, industry="Financial Services", required_level=level,
                requirement_type="Mandatory", importance="High", lifecycle_status="Active",
                approval_status="Published", skill_trend="Current", demand_direction="Stable",
                observation_period="Synthetic demo", trend_rationale="Acme training baseline",
                confidence_score=1,
            ))
    db.flush()

    for key, name, role, emp_id in PERSONAS:
        if emp_id:
            db.add(Employee(id=emp_id, company_id=COMPANY, department_id=DEPARTMENT,
                            role_id=SOURCE_ROLE, manager_id=MANAGER if emp_id == EMPLOYEE else None,
                            full_name=name, email=f"{key}@acme-demo.rsf.local", is_synthetic_demo=True))
    db.flush()
    users = {
        key: upsert_user(db, email=f"{key}@acme-demo.rsf.local", full_name=name, password=PASSWORD,
                         role=role, company_id=COMPANY, employee_id=emp_id)
        for key, name, role, emp_id in PERSONAS
    }

    for suffix, level, provenance in (
        ("SQL", 3, "Validated"), ("MODELS", 2, "Validated"), ("CONTROLS", 3, "Validated"),
        ("MODELS", 5, "Self-assessed"),
    ):
        uid = f"ACME-{suffix}-{level}"
        db.add(EmployeeSkillAssessment(
            assessment_uid=uid, source_key=uid, company_id=COMPANY, employee_id=EMPLOYEE,
            skill_id=skills[suffix], assessed_level=level, provenance=provenance,
            assessed_on=date(2025, 2, 15) if provenance == "Self-assessed" else BASELINE,
            source_system="acme_demo", assessor_name="Aisha Morgan" if provenance == "Validated" else None,
            evidence="Synthetic rehearsal evidence", is_synthetic_demo=True,
        ))
    db.add(EmployeeSkillClaim(
        claim_uid="ACME-MODEL-CLAIM", company_id=COMPANY, employee_id=EMPLOYEE,
        skill_id=skills["MODELS"], claimed_level=4, validation_status="validation_requested",
        evidence_summary="Back-tested a synthetic credit-risk model and documented drift thresholds.",
    ))
    assessment = Assessment(
        assessment_uid="ACME-MODEL-QUIZ", company_id=COMPANY, title="Model Validation Fundamentals",
        target_role_id=TARGET_ROLE, target_proficiency_level=3, created_by_user_id=users["priya"].id,
        skills=[AssessmentSkill(skill_id=skills["MODELS"], target_level=3)],
        questions=[AssessmentQuestion(
            question_uid="ACME-MODEL-Q1", skill_id=skills["MODELS"], question_type="single_choice",
            question_text="Which dataset should be used to check out-of-sample performance?",
            options_json=[{"id": "holdout", "text": "An untouched holdout set"},
                          {"id": "training", "text": "The training set only"}],
            correct_answers_json=["holdout"],
        )],
        assignments=[AssessmentAssignment(assignment_uid="ACME-MODEL-ASSIGN", company_id=COMPANY,
                                           employee_id=EMPLOYEE, assigned_by_user_id=users["priya"].id)],
    )
    db.add(assessment)
    db.add(EmployeeCareerAspiration(id="ACME-MAYA-TARGET", employee_id=EMPLOYEE,
                                   target_role_id=TARGET_ROLE, aspiration_type="PRIMARY",
                                   shared_with_manager=True))
    db.flush()

    for name, headcount in (("Risk Modernisation Baseline", 1), ("Risk Modernisation Expansion", 3)):
        scenario = create_workforce_plan(db, COMPANY, WorkforcePlanCreate(name=name))
        target = db.scalar(select(WorkforcePlanRole).where(
            WorkforcePlanRole.plan_id == scenario.id, WorkforcePlanRole.role_id == TARGET_ROLE,
        ))
        target.planned_headcount = headcount
        db.flush()
        calculate_workforce_plan(db, scenario.id)

    # Keep the service commit inside a savepoint under the seed transaction.
    with Session(bind=db.connection(), join_transaction_mode="create_savepoint") as plan_db:
        plan = create_learning_plan_from_readiness_gaps(plan_db, EMPLOYEE, TARGET_ROLE)
        item = next(item for item in plan.items if item.skill_id == skills["CONTROLS"])
        db.add(LearningTask(
            task_uid="ACME-TASK-1", plan_id=plan.id, plan_item_id=item.id, employee_id=EMPLOYEE,
            skill_id=item.skill_id, title="Test a synthetic approval control", task_type="practice",
            description="Document the test, expected result and exception handling.",
            scheduled_date=date.today(), due_date=date.today(), assigned_by=MANAGER,
        ))
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database-url", required=True)
    args = parser.parse_args()
    url = make_url(args.database_url)
    if (url.get_backend_name() != "postgresql" or url.host not in {"127.0.0.1", "localhost"}
            or not url.database or not url.database.startswith("rsf_acme_demo")):
        parser.error("Use a loopback PostgreSQL database named rsf_acme_demo or rsf_acme_demo_*")
    with Session(get_engine(args.database_url)) as db, db.begin():
        created = seed(db)
    print("Acme fixture created." if created else "Acme fixture already exists. Rehearsal state preserved.")


if __name__ == "__main__":
    main()
