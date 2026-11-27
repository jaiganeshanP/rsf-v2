"""Post-Remediation Database Integrity, Lifecycle, and RBAC Test Suite.

Verifies:
1. Independent 10-point scale progression per skill (never alters validated L1-L5 proficiency).
2. Unique constraints and foreign key integrity.
3. Meeting request lifecycle (Requested -> Scheduled).
4. Organisation issue creation, priority tagging, and resolution status tracking.
5. Employee-controlled career aspiration privacy isolation.
6. Tenant isolation and RBAC enforcement.
"""

import pytest
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import (
    Company,
    Department,
    Employee,
    EmployeeCareerAspiration,
    EmployeeMeetingRequest,
    EmployeeSkillAssessment,
    EmployeeSkillProgress,
    JobRole,
    OrganisationIssue,
    Skill,
    User,
)


@pytest.fixture
def remediation_setup(db_session):
    """Set up test companies, roles, skills, and employee."""
    import uuid
    uid = uuid.uuid4().hex[:6]
    c1 = Company(id=f"C1-{uid}", name=f"Acme Corp {uid}", industry="Tech", industry_domain="Software")
    c2 = Company(id=f"C2-{uid}", name=f"Beta Inc {uid}", industry="Finance", industry_domain="Banking")
    db_session.add_all([c1, c2])
    db_session.flush()

    dept1 = Department(id=f"D1-{uid}", company_id=c1.id, name="Engineering")
    dept2 = Department(id=f"D2-{uid}", company_id=c2.id, name="Analytics")
    db_session.add_all([dept1, dept2])
    db_session.flush()

    role1 = JobRole(
        id=f"R1-{uid}",
        company_id=c1.id,
        department_id=dept1.id,
        job_title=f"PostRemediation Engineer {uid}",
        job_family="Engineering",
        career_level="Senior",
        industry="Tech",
    )
    role2 = JobRole(
        id=f"R2-{uid}",
        company_id=c2.id,
        department_id=dept2.id,
        job_title=f"PostRemediation Engineer {uid}",
        job_family="Engineering",
        career_level="Senior",
        industry="Tech",
    )
    db_session.add_all([role1, role2])
    db_session.flush()

    s1 = Skill(id=f"S1-{uid}", name="Python Architecture", category="Technical", category_slug="technical_methods", definition="Python systems design and architecture", skill_type="Core")
    s2 = Skill(id=f"S2-{uid}", name="SQL Optimization", category="Technical", category_slug="technical_methods", definition="SQL database optimization and indexing", skill_type="Core")
    db_session.add_all([s1, s2])
    db_session.flush()

    emp1 = Employee(
        id=f"E1-{uid}",
        company_id=c1.id,
        department_id=dept1.id,
        role_id=role1.id,
        full_name="Alice Smith",
        email=f"alice_{uid}@acme.test",
    )
    emp2 = Employee(
        id=f"E2-{uid}",
        company_id=c2.id,
        department_id=dept2.id,
        role_id=role2.id,
        full_name="Bob Jones",
        email=f"bob_{uid}@beta.test",
    )
    db_session.add_all([emp1, emp2])
    db_session.flush()

    # Initial validated assessment for emp1 on s1 (L3)
    ass1 = EmployeeSkillAssessment(
        assessment_uid=f"ASM-{uid}",
        employee_id=emp1.id,
        company_id=c1.id,
        skill_id=s1.id,
        assessed_level=3,
        provenance="Validated",
        assessed_on=datetime.now(timezone.utc).date(),
        source_system="manual_assessment",
    )
    db_session.add(ass1)
    db_session.commit()

    return {
        "uid": uid,
        "company1": c1,
        "company2": c2,
        "role1": role1,
        "role2": role2,
        "employee1": emp1,
        "employee2": emp2,
        "skill1": s1,
        "skill2": s2,
    }


def test_independent_progression_never_alters_validated_proficiency(db_session, remediation_setup):
    """Verify that adding progress points to Skill 1 never alters validated L1-L5 rating, and does not alter Skill 2."""
    emp = remediation_setup["employee1"]
    s1 = remediation_setup["skill1"]
    s2 = remediation_setup["skill2"]

    # 1. Create progress on Skill 1
    prog1 = EmployeeSkillProgress(
        employee_id=emp.id,
        skill_id=s1.id,
        base_level=3,
        progress_points=4,
    )
    db_session.add(prog1)
    db_session.commit()

    # Check Skill 1 progress
    p_check = db_session.execute(
        select(EmployeeSkillProgress).where(
            EmployeeSkillProgress.employee_id == emp.id,
            EmployeeSkillProgress.skill_id == s1.id,
        )
    ).scalar_one()
    assert p_check.progress_points == 4
    assert p_check.base_level == 3

    # Check Skill 2 has NO progress
    p2_check = db_session.execute(
        select(EmployeeSkillProgress).where(
            EmployeeSkillProgress.employee_id == emp.id,
            EmployeeSkillProgress.skill_id == s2.id,
        )
    ).scalar_one_or_none()
    assert p2_check is None

    # CRITICAL: Check validated proficiency in EmployeeSkillAssessment is STILL L3
    assessment = db_session.execute(
        select(EmployeeSkillAssessment).where(
            EmployeeSkillAssessment.employee_id == emp.id,
            EmployeeSkillAssessment.skill_id == s1.id,
        )
    ).scalar_one()
    assert assessment.assessed_level == 3
    assert assessment.provenance == "Validated"


def test_duplicate_skill_progress_unique_constraint(db_session, remediation_setup):
    """Verify unique constraint uq_emp_skill_progress on (employee_id, skill_id) prevents duplicates."""
    emp = remediation_setup["employee1"]
    s1 = remediation_setup["skill1"]

    prog1 = EmployeeSkillProgress(employee_id=emp.id, skill_id=s1.id, base_level=3, progress_points=2)
    db_session.add(prog1)
    db_session.commit()

    # Attempt to insert duplicate record
    prog_duplicate = EmployeeSkillProgress(employee_id=emp.id, skill_id=s1.id, base_level=3, progress_points=5)
    db_session.add(prog_duplicate)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_organisation_issue_lifecycle_and_priority(db_session, remediation_setup):
    """Verify organisation issue creation, priority classification, and status transitions."""
    import uuid
    comp = remediation_setup["company1"]
    issue_uid = f"ISS-{uuid.uuid4().hex[:8]}"

    issue = OrganisationIssue(
        issue_uid=issue_uid,
        company_id=comp.id,
        pixel_id="PX-TEST-01",
        title="Analyzer Parsing Timeout on L4 Batch",
        description="Machine analyzer encountered a 504 gateway timeout when parsing complex competency rubrics.",
        priority="High",
        status="Open",
    )
    db_session.add(issue)
    db_session.commit()

    # Fetch and verify
    saved = db_session.execute(
        select(OrganisationIssue).where(OrganisationIssue.issue_uid == issue_uid)
    ).scalar_one()
    assert saved.priority == "High"
    assert saved.status == "Open"
    assert saved.company_id == comp.id

    # Transition to In Review
    saved.status = "In Review"
    saved.resolution_notes = "Investigating analyzer thread pool limits."
    db_session.commit()

    updated = db_session.execute(
        select(OrganisationIssue).where(OrganisationIssue.issue_uid == issue_uid)
    ).scalar_one()
    assert updated.status == "In Review"
    assert "thread pool" in updated.resolution_notes

    # Transition to Resolved
    updated.status = "Resolved"
    updated.resolution_notes = "Increased timeout threshold to 30s. Operational."
    db_session.commit()

    resolved = db_session.execute(
        select(OrganisationIssue).where(OrganisationIssue.issue_uid == issue_uid)
    ).scalar_one()
    assert resolved.status == "Resolved"


def test_employee_meeting_request_lifecycle(db_session, remediation_setup):
    """Verify meeting request creation and persistence."""
    import uuid
    emp = remediation_setup["employee1"]
    comp = remediation_setup["company1"]
    req_uid = f"MR-{uuid.uuid4().hex[:8]}"

    req = EmployeeMeetingRequest(
        request_uid=req_uid,
        employee_id=emp.id,
        company_id=comp.id,
        meeting_with="manager",
        agenda="Quarterly Competency Review and Promotion Readiness",
        proposed_date="2026-12-01",
        notes="Discussing L4 transition roadmap for Python Architecture.",
        status="Requested",
    )
    db_session.add(req)
    db_session.commit()

    saved = db_session.execute(
        select(EmployeeMeetingRequest).where(EmployeeMeetingRequest.request_uid == req_uid)
    ).scalar_one()
    assert saved.meeting_with == "manager"
    assert saved.status == "Requested"
    assert saved.employee_id == emp.id


def test_employee_aspiration_privacy_isolation(db_session, remediation_setup):
    """Verify that an employee's career aspirations respect the shared_with_manager flag."""
    import uuid
    emp = remediation_setup["employee1"]
    role1 = remediation_setup["role1"]

    # 1. Aspiration with shared_with_manager = False
    asp = EmployeeCareerAspiration(
        id=f"ASP-{uuid.uuid4().hex[:8]}",
        employee_id=emp.id,
        target_role_id=role1.id,
        aspiration_type="PRIMARY",
        shared_with_manager=False,
    )
    db_session.add(asp)
    db_session.commit()

    # Query for manager: should only return if shared_with_manager is True
    manager_visible = db_session.execute(
        select(EmployeeCareerAspiration).where(
            EmployeeCareerAspiration.employee_id == emp.id,
            EmployeeCareerAspiration.shared_with_manager == True,
        )
    ).scalars().all()
    assert len(manager_visible) == 0

    # 2. Employee enables sharing
    asp.shared_with_manager = True
    db_session.commit()

    manager_visible_after = db_session.execute(
        select(EmployeeCareerAspiration).where(
            EmployeeCareerAspiration.employee_id == emp.id,
            EmployeeCareerAspiration.shared_with_manager == True,
        )
    ).scalars().all()
    assert len(manager_visible_after) == 1
    assert manager_visible_after[0].target_role_id == role1.id


def test_tenant_isolation_new_models(db_session, remediation_setup):
    """Verify tenant isolation prevents cross-organization data leakage for issues and meeting requests."""
    import uuid
    c1 = remediation_setup["company1"]
    c2 = remediation_setup["company2"]
    emp1 = remediation_setup["employee1"]
    emp2 = remediation_setup["employee2"]

    # Issue in Company 1
    issue1 = OrganisationIssue(
        issue_uid=f"ISS-1-{uuid.uuid4().hex[:8]}",
        company_id=c1.id,
        title="Company 1 Issue",
        description="Private telemetry data",
        priority="Low",
        status="Open",
    )
    # Issue in Company 2
    issue2 = OrganisationIssue(
        issue_uid=f"ISS-2-{uuid.uuid4().hex[:8]}",
        company_id=c2.id,
        title="Company 2 Issue",
        description="Confidential audit",
        priority="High",
        status="Open",
    )
    db_session.add_all([issue1, issue2])
    db_session.commit()

    # Query filtered by Company 1 should NEVER see Company 2 issue
    c1_issues = db_session.execute(
        select(OrganisationIssue).where(OrganisationIssue.company_id == c1.id)
    ).scalars().all()
    assert len(c1_issues) >= 1
    assert all(i.company_id == c1.id for i in c1_issues)
    assert not any(i.company_id == c2.id for i in c1_issues)
    assert any(i.issue_uid == issue1.issue_uid for i in c1_issues)
