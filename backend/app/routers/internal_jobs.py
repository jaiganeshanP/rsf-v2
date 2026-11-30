from __future__ import annotations

import csv
import io
import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile, status
from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id, require_permission
from app.config import get_settings
from app.database import get_db
from app.models import (
    Company,
    DataChangeHistory,
    Employee,
    InternalJobApplication,
    InternalJobPosting,
    JobRole,
    RecruitmentIntegrationSync,
    User,
    UserNotification,
)
from app.services.career_mobility_engine import calculate_employee_readiness, create_career_move_proposal
from app.services.ats_connector import get_ats_provider

settings = get_settings()
APPLICATION_REVIEW_ROLES = ("super_admin", "platform_admin", "org_admin", "hr_admin")
router = APIRouter(
    prefix=f"{settings.api_v1_prefix}/internal-jobs",
    tags=["Internal Job Postings (IGPT)"],
)


@router.get("")
def list_internal_jobs(
    status_filter: str | None = Query(default="Published"),
    department: str | None = Query(default=None),
    q: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List internal job postings scoped to authenticated tenant with readiness calculation for employees."""
    company_id = get_scoped_company_id(current_user)
    stmt = select(InternalJobPosting).order_by(desc(InternalJobPosting.created_at))

    if company_id:
        stmt = stmt.where(InternalJobPosting.company_id == company_id)
    if current_user.role not in APPLICATION_REVIEW_ROLES:
        stmt = stmt.where(InternalJobPosting.status == "Published")
    if status_filter and status_filter.lower() != "all":
        stmt = stmt.where(InternalJobPosting.status == status_filter)
    if department:
        stmt = stmt.where(InternalJobPosting.department.ilike(f"%{department.strip()}%"))
    if q:
        query_pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            (InternalJobPosting.title.ilike(query_pattern))
            | (InternalJobPosting.description.ilike(query_pattern))
            | (InternalJobPosting.posting_uid.ilike(query_pattern))
        )

    postings = db.execute(stmt).scalars().all()

    # Pre-fetch existing employee applications
    applied_posting_ids: dict[int, str] = {}
    if current_user.employee_id:
        apps = db.execute(
            select(InternalJobApplication).where(
                InternalJobApplication.employee_id == current_user.employee_id
            )
        ).scalars().all()
        applied_posting_ids = {a.posting_id: a.status for a in apps}

    results = []
    for post in postings:
        readiness_pct: float | None = None
        has_defined_path: bool = False
        target_skills_count = 0
        skills_met_count = 0

        if current_user.employee_id and post.role_id:
            try:
                r_out = calculate_employee_readiness(db, current_user.employee_id, post.role_id)
                readiness_pct = r_out.share_met_percent
                has_defined_path = r_out.has_defined_path
                target_skills_count = r_out.target_skills_count
                skills_met_count = r_out.skills_met_count
            except Exception:
                pass

        results.append({
            "id": post.id,
            "posting_uid": post.posting_uid,
            "company_id": post.company_id,
            "company_name": post.company.name if post.company else post.company_id,
            "role_id": post.role_id,
            "role_title": post.role.job_title if post.role else None,
            "title": post.title,
            "department": post.department,
            "location": post.location,
            "employment_type": post.employment_type,
            "experience_required": post.experience_required,
            "description": post.description,
            "source_type": post.source_type,
            "status": post.status,
            "readiness_percent": readiness_pct,
            "has_defined_path": has_defined_path,
            "target_skills_count": target_skills_count,
            "skills_met_count": skills_met_count,
            "is_applied": post.id in applied_posting_ids,
            "application_status": applied_posting_ids.get(post.id),
            "created_at": post.created_at.isoformat() if post.created_at else None,
        })

    return {"postings": results, "total": len(results)}


@router.get("/template")
def download_excel_template():
    """Download standard CSV/Excel template for HR Internal Job Postings ingestion."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Job Title",
        "Department",
        "Location",
        "Employment Type",
        "Experience Required",
        "Job Role ID",
        "Description",
    ])
    writer.writerow([
        "Senior Risk Data Analyst",
        "Risk & Compliance",
        "Hybrid - New York / Remote",
        "Full-time",
        "4-6 Years",
        "R001",
        "Lead enterprise financial risk data analysis, AML query design, and regulatory reporting.",
    ])
    writer.writerow([
        "Lead BI Engineer",
        "Data Engineering",
        "Hybrid - London / Remote",
        "Full-time",
        "5+ Years",
        "R002",
        "Architect and maintain mission-critical analytics pipelines, dimensional modeling, and executive KPI dashboards.",
    ])

    csv_bytes = output.getvalue().encode("utf-8")
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="Internal_Job_Postings_Template.csv"'
        },
    )


@router.post("/upload-excel")
def upload_hr_excel(
    file: UploadFile = File(...),
    preview: bool = Form(default=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """HR upload for Internal Job Postings: file validation, preview, duplicate detection, and publishing."""
    if current_user.role not in ("hr_admin", "org_admin", "super_admin", "platform_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: HR Admin or Org Admin role required for vacancy ingestion.",
        )

    company_id = get_scoped_company_id(current_user)
    if not company_id and current_user.role not in ("super_admin", "platform_admin"):
        raise HTTPException(status_code=400, detail="Company scoping required for job ingestion.")
    if not company_id:
        company_id = "C001"  # Default fallback for platform admin

    content = file.file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Parse CSV or text
    rows: list[dict[str, str]] = []
    try:
        # Try CSV decode
        text_content = content.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text_content))
        for row in reader:
            normalized_row = {k.strip().lower().replace(" ", "_"): v.strip() for k, v in row.items() if k}
            rows.append(normalized_row)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"File parsing error: {exc}")

    if not rows:
        raise HTTPException(status_code=422, detail="No data rows found in uploaded file.")

    requested_role_ids = {
        row.get("job_role_id") or row.get("role_id")
        for row in rows
    } - {None, ""}
    valid_role_ids = set(db.scalars(
        select(JobRole.id).where(JobRole.company_id == company_id, JobRole.id.in_(requested_role_ids))
    )) if requested_role_ids else set()

    # Validation and duplicate detection
    validated_records = []
    duplicate_records = []
    error_records = []

    for idx, r in enumerate(rows, start=1):
        title = r.get("job_title") or r.get("title") or ""
        dept = r.get("department") or ""
        loc = r.get("location") or "Hybrid"
        emp_type = r.get("employment_type") or "Full-time"
        exp = r.get("experience_required") or r.get("experience") or ""
        role_id = r.get("job_role_id") or r.get("role_id") or None
        desc = r.get("description") or ""

        if not title:
            error_records.append({"row": idx, "error": "Missing required field: Job Title"})
            continue
        if not dept:
            error_records.append({"row": idx, "error": "Missing required field: Department"})
            continue
        if not desc:
            desc = f"Internal job opportunity for {title} in {dept}."

        if role_id not in valid_role_ids:
            role_id = None

        # Check duplicate in company
        existing_dup = db.scalar(
            select(InternalJobPosting).where(
                InternalJobPosting.company_id == company_id,
                InternalJobPosting.title.ilike(title),
                InternalJobPosting.department.ilike(dept),
                InternalJobPosting.status != "Archived",
            )
        )

        record_payload = {
            "title": title,
            "department": dept,
            "location": loc,
            "employment_type": emp_type,
            "experience_required": exp,
            "role_id": role_id,
            "description": desc,
            "source_type": "HR_EXCEL",
            "is_duplicate": existing_dup is not None,
            "existing_id": existing_dup.posting_uid if existing_dup else None,
        }

        if existing_dup:
            duplicate_records.append(record_payload)
        else:
            validated_records.append(record_payload)

    if preview:
        return {
            "mode": "preview",
            "total_rows": len(rows),
            "valid_count": len(validated_records),
            "duplicate_count": len(duplicate_records),
            "error_count": len(error_records),
            "validated_records": validated_records,
            "duplicates": duplicate_records,
            "errors": error_records,
        }

    # Persist non-duplicate valid records
    persisted = []
    for r in validated_records:
        uid = f"IGPT-{uuid.uuid4().hex[:8].upper()}"
        post = InternalJobPosting(
            posting_uid=uid,
            company_id=company_id,
            role_id=r["role_id"],
            title=r["title"],
            department=r["department"],
            location=r["location"],
            employment_type=r["employment_type"],
            experience_required=r["experience_required"],
            description=r["description"],
            source_type="HR_EXCEL",
            status="Published",
            created_by_user_id=current_user.id,
        )
        db.add(post)
        persisted.append(uid)

    db.commit()

    return {
        "mode": "imported",
        "imported_count": len(persisted),
        "skipped_duplicates": len(duplicate_records),
        "posting_uids": persisted,
        "message": f"Successfully ingested and published {len(persisted)} internal vacancies.",
    }


@router.post("/test-connection")
def test_recruitment_connection(
    payload: dict[str, Any],
    current_user: User = Depends(get_current_user),
):
    """Test external ATS connection before running synchronization."""
    if current_user.role not in ("hr_admin", "org_admin", "super_admin", "platform_admin"):
        raise HTTPException(status_code=403, detail="Permission denied.")

    system_name = payload.get("system_name", "Workday")
    api_endpoint = payload.get("api_endpoint", "")
    api_key = payload.get("api_key", "")

    provider = get_ats_provider(system_name, api_endpoint, api_key)
    return provider.test_connection()


@router.post("/sync-recruitment")
def sync_recruitment_system(
    payload: dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Recruitment system integration (Workday, BambooHR, SuccessFactors, MockATS) with authentication and field mapping."""
    if current_user.role not in ("hr_admin", "org_admin", "super_admin", "platform_admin"):
        raise HTTPException(status_code=403, detail="Permission denied.")

    company_id = get_scoped_company_id(current_user) or "C001"
    system_name = payload.get("system_name", "Workday")
    api_endpoint = payload.get("api_endpoint", "")
    api_key = payload.get("api_key", "")

    provider = get_ats_provider(system_name, api_endpoint, api_key)
    return provider.sync(db, company_id=company_id, user_id=current_user.id)


@router.post("/{posting_id}/apply")
def apply_to_internal_job(
    posting_id: int,
    payload: dict[str, Any] | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Employee workflow: Apply to internal job vacancy with skill match readiness calculation and notifications."""
    if not current_user.employee_id:
        raise HTTPException(status_code=400, detail="An assigned employee profile is required to apply.")

    company_id = get_scoped_company_id(current_user)
    post = db.get(InternalJobPosting, posting_id)
    if not post or (company_id and post.company_id != company_id):
        raise HTTPException(status_code=404, detail="Internal job posting not found.")

    if post.status != "Published":
        raise HTTPException(status_code=409, detail=f"Cannot apply to job in '{post.status}' status.")

    # Check already applied
    existing_app = db.scalar(
        select(InternalJobApplication).where(
            InternalJobApplication.posting_id == posting_id,
            InternalJobApplication.employee_id == current_user.employee_id,
        )
    )
    if existing_app:
        raise HTTPException(status_code=409, detail="You have already submitted an application for this vacancy.")

    notes = payload.get("notes") if payload else None

    # Calculate match readiness
    readiness_pct = None
    if post.role_id:
        try:
            r = calculate_employee_readiness(db, current_user.employee_id, post.role_id)
            readiness_pct = r.share_met_percent
        except Exception:
            pass

    app_uid = f"APP-{uuid.uuid4().hex[:8].upper()}"
    app_record = InternalJobApplication(
        application_uid=app_uid,
        posting_id=post.id,
        employee_id=current_user.employee_id,
        status="Submitted",
        notes=notes,
        match_readiness_percent=readiness_pct,
    )
    db.add(app_record)

    # Dispatch notifications
    # 1. To employee
    db.add(
        UserNotification(
            user_id=current_user.id,
            tenant_id=company_id,
            category="INTERNAL_MOBILITY",
            title="Internal Application Submitted",
            message=f"Your application for '{post.title}' ({post.department}) has been recorded. Current readiness: {readiness_pct or 0.0}%.",
            action_url="/mobility",
        )
    )

    # 2. To HR / hiring manager
    hr_users = db.execute(
        select(User).where(
            User.company_id == company_id,
            User.role.in_(("hr_admin", "org_admin")),
        )
    ).scalars().all()
    for hr_u in hr_users:
        db.add(
            UserNotification(
                user_id=hr_u.id,
                tenant_id=company_id,
                category="INTERNAL_MOBILITY",
                title="New Internal Job Application",
                message=f"Employee {current_user.full_name} ({current_user.email}) applied for '{post.title}'.",
                action_url="/mobility",
            )
        )

    db.commit()

    return {
        "status": "Submitted",
        "application_id": app_record.id,
        "application_uid": app_uid,
        "posting_title": post.title,
        "match_readiness_percent": readiness_pct,
        "message": "Internal job application submitted successfully.",
    }


@router.get("/my-applications")
def list_my_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List internal job applications submitted by the current authenticated employee."""
    if not current_user.employee_id:
        return {"applications": []}

    apps = db.execute(
        select(InternalJobApplication)
        .where(InternalJobApplication.employee_id == current_user.employee_id)
        .order_by(desc(InternalJobApplication.applied_at))
    ).scalars().all()

    results = []
    for a in apps:
        post = a.posting
        results.append({
            "id": a.id,
            "application_uid": a.application_uid,
            "posting_id": a.posting_id,
            "posting_title": post.title if post else "Unknown",
            "department": post.department if post else "",
            "location": post.location if post else "",
            "status": a.status,
            "notes": a.notes,
            "match_readiness_percent": a.match_readiness_percent,
            "applied_at": a.applied_at.isoformat() if a.applied_at else None,
        })

    return {"applications": results}


# --- Unified Talent Matching & Workforce-IJP Integration Endpoints ---

from pydantic import BaseModel, Field
from app.services.internal_talent_matching import (
    match_employee_to_vacancies,
    match_vacancy_to_employees,
    get_vacancy_framework_with_employee_gaps,
)
from app.models import WorkforcePlan


class CreateIjpFromPlanRequest(BaseModel):
    plan_id: str
    role_id: str
    headcount: int = Field(default=1, ge=1)
    hiring_justification: str
    responsibilities: str | None = None
    experience_required: str | None = None
    location: str = "Hybrid"
    employment_type: str = "Full-time"


class ApprovalDecisionRequest(BaseModel):
    admin_comments: str | None = None
    rejection_reason: str | None = None


class ApplicationDecisionRequest(BaseModel):
    decision: str = Field(..., description="Decision status: Shortlisted, Selected, Rejected")
    hr_notes: str | None = None


@router.get("/match/employee/{employee_id}")
def api_match_employee_to_vacancies(
    employee_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Scenario A: Compare one employee against all active internal vacancies in the organization."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin", "manager"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="HR or Management authorization required for talent matching.",
        )

    clean_employee_id = employee_id.strip()
    if not clean_employee_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="A valid employee_id is required.")

    target_emp = db.get(Employee, clean_employee_id)
    if not target_emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee '{clean_employee_id}' not found.")

    scoped_company_id = get_scoped_company_id(current_user)
    if scoped_company_id and target_emp.company_id != scoped_company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant isolation: employee belongs to a different organisation.",
        )

    if (
        current_user.role == "manager"
        and target_emp.manager_id != current_user.employee_id
        and target_emp.id != current_user.employee_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Assigned team access only.",
        )

    company_id = scoped_company_id or target_emp.company_id
    if not company_id:
        raise HTTPException(status_code=400, detail="Organization context could not be resolved.")

    try:
        return match_employee_to_vacancies(db, clean_employee_id, company_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/match/posting/{posting_id}")
def api_match_vacancy_to_employees(
    posting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Scenario B: Compare one vacancy against all eligible employees in the organization."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="HR or Admin authorization required for candidate matching.")

    company_id = get_scoped_company_id(current_user)
    post = db.get(InternalJobPosting, posting_id)
    if not post:
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} not found.")

    if not company_id and current_user.role in ("super_admin", "platform_admin"):
        company_id = post.company_id

    if company_id and post.company_id != company_id:
        raise HTTPException(status_code=403, detail="Tenant isolation: posting belongs to a different organisation.")

    return match_vacancy_to_employees(db, posting_id, post.company_id)


@router.get("/{posting_id}/explore")
def explore_internal_job_framework(
    posting_id: int,
    employee_id: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Explore internal vacancy framework and selected (or current) employee proficiency comparison."""
    post = db.get(InternalJobPosting, posting_id)
    if not post:
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} not found.")

    scoped_company_id = get_scoped_company_id(current_user)
    if scoped_company_id and post.company_id != scoped_company_id:
        raise HTTPException(status_code=403, detail="Tenant isolation: job posting belongs to a different organisation.")

    if current_user.role not in APPLICATION_REVIEW_ROLES and post.status != "Published":
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} is not published or unavailable.")

    requested_emp_id = employee_id.strip() if employee_id and employee_id.strip() else None
    target_employee_id = requested_emp_id or current_user.employee_id

    if requested_emp_id and requested_emp_id != current_user.employee_id:
        if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin", "manager"):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="HR or Management authorization required to explore vacancy match for another employee.",
            )
        target_emp = db.get(Employee, requested_emp_id)
        if not target_emp:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee '{requested_emp_id}' not found.")
        if target_emp.company_id != post.company_id or (scoped_company_id and target_emp.company_id != scoped_company_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tenant isolation: employee belongs to a different organisation.",
            )
        if (
            current_user.role == "manager"
            and target_emp.manager_id != current_user.employee_id
            and target_emp.id != current_user.employee_id
        ):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Assigned team access only.")

    return get_vacancy_framework_with_employee_gaps(
        db, posting_id, target_employee_id, post.company_id
    )


@router.post("/from-plan", status_code=status.HTTP_201_CREATED)
def create_ijp_from_workforce_plan(
    payload: CreateIjpFromPlanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create an internal job requisition directly from Workforce Planning demand.
    Enforces that unfulfilled workforce demand > 0 (not external_hires_needed).
    Routes to Platform Admin for approval.
    """
    if current_user.role not in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="HR or Administrator permission required to create IJP.")

    plan = db.scalar(select(WorkforcePlan).where(WorkforcePlan.id == payload.plan_id).with_for_update())
    if not plan:
        raise HTTPException(status_code=404, detail=f"Workforce plan '{payload.plan_id}' not found.")

    company_id = get_scoped_company_id(current_user)
    if company_id and plan.company_id != company_id:
        raise HTTPException(status_code=403, detail="Tenant isolation: workforce plan belongs to a different organisation.")

    role = db.get(JobRole, payload.role_id)
    if not role or role.company_id != plan.company_id:
        raise HTTPException(status_code=404, detail=f"Job role '{payload.role_id}' not found in this organization.")

    # Find the role line in the workforce plan to verify positive unfulfilled workforce demand
    plan_role = next((r for r in plan.roles if r.role_id == payload.role_id), None)
    if not plan_role:
        raise HTTPException(status_code=400, detail=f"Role '{payload.role_id}' is not configured in workforce plan '{payload.plan_id}'.")

    # Planned headcount zero check
    if plan_role.planned_headcount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot create IJP: Planned headcount is zero for this role in the selected plan.",
        )

    # Mandatory Governance: Depend on positive unfulfilled workforce demand (net_positions_to_fill > 0)
    unfulfilled_demand = getattr(plan_role, "net_positions_to_fill", 0)
    if unfulfilled_demand <= 0:
        raise HTTPException(
            status_code=400,
            detail="Cannot create IJP: No unfulfilled workforce demand exists for this role in the selected plan.",
        )

    # Check for duplicate pending requisition for the same role and plan awaiting admin review
    existing_pending = db.execute(
        select(InternalJobPosting).where(
            InternalJobPosting.company_id == plan.company_id,
            InternalJobPosting.workforce_plan_id == plan.id,
            InternalJobPosting.role_id == role.id,
            InternalJobPosting.approval_status.in_(["Pending_Approval", "Draft"]),
        )
    ).scalars().first()

    if existing_pending:
        raise HTTPException(
            status_code=409,
            detail=f"An active requisition for role '{role.job_title}' is already pending approval (ID: {existing_pending.posting_uid}).",
        )

    # Check active requisitions to prevent over-requisitioning beyond demand
    active_postings = db.execute(
        select(InternalJobPosting).where(
            InternalJobPosting.company_id == plan.company_id,
            InternalJobPosting.workforce_plan_id == plan.id,
            InternalJobPosting.role_id == role.id,
            InternalJobPosting.approval_status.in_(["Pending_Approval", "Draft", "Approved", "Published"]),
            InternalJobPosting.status.in_(["Draft", "Published"]),
        )
    ).scalars().all()

    total_active_requisitioned = sum(p.headcount for p in active_postings)
    if total_active_requisitioned >= unfulfilled_demand:
        raise HTTPException(
            status_code=409,
            detail=f"Active internal requisitions already cover the unfulfilled demand ({total_active_requisitioned}/{unfulfilled_demand} positions requisitioned).",
        )

    remaining_demand = unfulfilled_demand - total_active_requisitioned
    if payload.headcount > remaining_demand:
        raise HTTPException(
            status_code=400,
            detail=f"Requested headcount ({payload.headcount}) exceeds remaining unfulfilled demand ({remaining_demand}).",
        )

    posting_uid = f"IJP-WP-{uuid.uuid4().hex[:8].upper()}"
    new_posting = InternalJobPosting(
        posting_uid=posting_uid,
        company_id=plan.company_id,
        role_id=role.id,
        title=role.job_title,
        department=role.department.name if role.department else "General",
        location=payload.location,
        employment_type=payload.employment_type,
        experience_required=payload.experience_required or f"Calibrated for {role.career_level or 'Standard'} level",
        description=f"Internal opportunity originated from approved Workforce Plan '{plan.name}'.",
        responsibilities=payload.responsibilities or "Lead and execute domain deliverables aligned with role framework competencies.",
        hiring_justification=payload.hiring_justification.strip(),
        headcount=payload.headcount,
        workforce_plan_id=plan.id,
        source_type="WORKFORCE_PLANNING",
        status="Draft",
        approval_status="Pending_Approval",
        created_by_user_id=current_user.id,
    )

    db.add(new_posting)
    db.commit()
    db.refresh(new_posting)

    return {
        "message": "Internal job requisition created and submitted to Platform Admin for approval.",
        "posting_id": new_posting.id,
        "posting_uid": new_posting.posting_uid,
        "approval_status": new_posting.approval_status,
        "headcount": new_posting.headcount,
    }


@router.get("/pending-approvals")
def list_pending_ijp_approvals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Platform Admin / Org Admin queue: list all IJP requisitions awaiting authorization."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Platform Admin authorization required to view approval queue.")

    company_id = get_scoped_company_id(current_user)
    stmt = select(InternalJobPosting).where(
        InternalJobPosting.approval_status == "Pending_Approval"
    ).order_by(desc(InternalJobPosting.created_at))

    if company_id:
        stmt = stmt.where(InternalJobPosting.company_id == company_id)

    pending = db.execute(stmt).scalars().all()
    results = []
    for p in pending:
        results.append({
            "id": p.id,
            "posting_uid": p.posting_uid,
            "company_id": p.company_id,
            "company_name": p.company.name if p.company else p.company_id,
            "title": p.title,
            "department": p.department,
            "headcount": p.headcount,
            "source_type": p.source_type,
            "hiring_justification": p.hiring_justification,
            "responsibilities": p.responsibilities,
            "approval_status": p.approval_status,
            "created_by": p.created_by.email if p.created_by else "HR Admin",
            "created_at": p.created_at.isoformat() if p.created_at else None,
        })

    return {"pending_approvals": results, "total": len(results)}


@router.post("/{posting_id}/approve")
def approve_internal_job_posting(
    posting_id: int,
    payload: ApprovalDecisionRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Platform Admin approval: marks IJP approved and published, emits persistent in-app notifications to eligible employees."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only authorized Platform Administrators can approve internal job postings.")

    post = db.get(InternalJobPosting, posting_id)
    if not post:
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} not found.")

    company_id = get_scoped_company_id(current_user)
    if company_id and post.company_id != company_id:
        raise HTTPException(status_code=403, detail="Tenant isolation: posting belongs to a different organisation.")

    post.approval_status = "Approved"
    post.status = "Published"
    post.admin_comments = payload.admin_comments if payload else "Approved for internal publication."
    post.approved_by_user_id = current_user.id
    post.approved_at = datetime.now(timezone.utc)
    post.updated_at = datetime.now(timezone.utc)

    # Generate persistent in-app notifications for eligible employees in the organization (idempotent)
    emp_users = db.execute(
        select(User).where(
            User.company_id == post.company_id,
            User.role == "employee",
        )
    ).scalars().all()

    notif_count = 0
    notif_title = f"New Internal Opportunity: {post.title}"
    for u in emp_users:
        existing_notif = db.execute(
            select(UserNotification).where(
                UserNotification.user_id == u.id,
                UserNotification.title == notif_title,
            )
        ).scalar_one_or_none()
        if not existing_notif:
            notif = UserNotification(
                user_id=u.id,
                tenant_id=post.company_id,
                category="INTERNAL_JOB",
                title=notif_title,
                message=f"An internal position for {post.title} ({post.department}) has been approved and published. Explore the framework and check your match readiness.",
                action_url=f"/mobility?explore={post.id}",
                is_read=False,
            )
            db.add(notif)
            notif_count += 1

    db.commit()

    return {
        "message": f"Job posting '{post.title}' approved and published successfully.",
        "posting_id": post.id,
        "status": post.status,
        "approval_status": post.approval_status,
        "notifications_dispatched": notif_count,
    }


@router.post("/{posting_id}/reject")
def reject_internal_job_posting(
    posting_id: int,
    payload: ApprovalDecisionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Platform Admin rejection: marks IJP rejected with mandatory reason."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only authorized Platform Administrators can reject postings.")

    post = db.get(InternalJobPosting, posting_id)
    if not post:
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} not found.")

    if not payload.rejection_reason or not payload.rejection_reason.strip():
        raise HTTPException(status_code=422, detail="A rejection reason is required.")

    post.approval_status = "Rejected"
    post.status = "Archived"
    post.rejection_reason = payload.rejection_reason.strip()
    post.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {
        "message": f"Job posting '{post.title}' rejected.",
        "posting_id": post.id,
        "approval_status": post.approval_status,
        "rejection_reason": post.rejection_reason,
    }


@router.post("/{posting_id}/request-changes")
def request_changes_internal_job_posting(
    posting_id: int,
    payload: ApprovalDecisionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Platform Admin: request adjustments on IJP requisition before re-submission."""
    if current_user.role not in ("super_admin", "platform_admin", "org_admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only authorized Platform Administrators can request changes.")

    post = db.get(InternalJobPosting, posting_id)
    if not post:
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} not found.")

    if not payload.admin_comments or not payload.admin_comments.strip():
        raise HTTPException(status_code=422, detail="Specific feedback comments are required when requesting changes.")

    post.approval_status = "Changes_Requested"
    post.admin_comments = payload.admin_comments.strip()
    post.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {
        "message": f"Changes requested for job posting '{post.title}'.",
        "posting_id": post.id,
        "approval_status": post.approval_status,
        "admin_comments": post.admin_comments,
    }


@router.get("/{posting_id}/applications")
def list_posting_applications(
    posting_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """HR view: Review all employee applications for a specific internal job posting."""
    if current_user.role not in APPLICATION_REVIEW_ROLES:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="HR or Admin permission required to review applications.")

    post = db.get(InternalJobPosting, posting_id)
    if not post:
        raise HTTPException(status_code=404, detail=f"Job posting {posting_id} not found.")

    company_id = get_scoped_company_id(current_user)
    if company_id and post.company_id != company_id:
        raise HTTPException(status_code=403, detail="Tenant isolation: posting belongs to a different organisation.")

    apps = db.execute(
        select(InternalJobApplication).where(
            InternalJobApplication.posting_id == post.id
        ).order_by(desc(InternalJobApplication.applied_at))
    ).scalars().all()

    results = []
    for a in apps:
        emp = a.employee
        results.append({
            "id": a.id,
            "application_uid": a.application_uid,
            "posting_id": a.posting_id,
            "employee_id": a.employee_id,
            "employee_name": emp.full_name if emp else a.employee_id,
            "employee_email": emp.email if emp else "",
            "availability_status": getattr(emp, "availability_status", "Available") if emp else "Available",
            "status": a.status,
            "notes": a.notes,
            "hr_notes": a.hr_notes,
            "match_readiness_percent": a.match_readiness_percent,
            "applied_at": a.applied_at.isoformat() if a.applied_at else None,
            "reviewed_at": a.reviewed_at.isoformat() if a.reviewed_at else None,
            "transfer_decision_id": a.transfer_decision_id,
            "transfer_status": a.transfer_decision.decision_status if a.transfer_decision else None,
        })

    return {"applications": results, "total": len(results), "posting_title": post.title}


@router.post("/applications/{application_id}/decision")
def record_application_decision(
    application_id: int,
    payload: ApplicationDecisionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """HR records candidate selection decision (Shortlisted, Selected, Rejected).
    Selecting an applicant confirms an approved internal movement (without auto-transferring records).
    """
    if current_user.role not in APPLICATION_REVIEW_ROLES:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="HR or Admin permission required to record decisions.")

    app_record = db.scalar(select(InternalJobApplication).where(
        InternalJobApplication.id == application_id
    ).with_for_update())
    if not app_record:
        raise HTTPException(status_code=404, detail=f"Application {application_id} not found.")

    post = app_record.posting
    company_id = get_scoped_company_id(current_user)
    if company_id and post.company_id != company_id:
        raise HTTPException(status_code=403, detail="Tenant isolation: application belongs to a different organisation.")

    valid_decisions = ("Under_Review", "Shortlisted", "Selected", "Rejected")
    if payload.decision not in valid_decisions:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid decision status '{payload.decision}'. Must be one of: {', '.join(valid_decisions)}.",
        )

    if app_record.transfer_decision_id and payload.decision != "Selected":
        raise HTTPException(409, "This application is linked to a career move. Review the linked decision.")

    previous_status = app_record.status
    if payload.decision == "Selected" and not app_record.transfer_decision_id:
        db.execute(select(InternalJobPosting.id).where(InternalJobPosting.id == post.id).with_for_update())
        if post.status != "Published":
            raise HTTPException(409, "The vacancy must be published before selecting an applicant")
        selected_count = db.scalar(select(func.count(InternalJobApplication.id)).where(
            InternalJobApplication.posting_id == post.id,
            InternalJobApplication.status == "Selected",
            InternalJobApplication.id != app_record.id,
        ))
        if selected_count >= post.headcount:
            raise HTTPException(409, "All approved positions for this vacancy already have selections")
        employee = app_record.employee
        if not employee or employee.company_id != post.company_id:
            raise HTTPException(404, "Applicant not found in the vacancy organisation")
        if post.role and post.role_id != employee.role_id:
            try:
                move = create_career_move_proposal(
                    db, employee, post.role, current_user.id,
                    notes=f"Selected for internal vacancy {post.posting_uid}",
                    reuse_active=True,
                )
            except ValueError as exc:
                raise HTTPException(409, str(exc)) from exc
            already_linked = db.scalar(select(InternalJobApplication.id).where(
                InternalJobApplication.transfer_decision_id == move.id,
                InternalJobApplication.id != app_record.id,
            ))
            if already_linked:
                raise HTTPException(409, "The applicant already has a pending transfer to this role")
            app_record.transfer_decision = move

    app_record.status = payload.decision
    app_record.hr_notes = payload.hr_notes
    app_record.reviewed_by_user_id = current_user.id
    app_record.reviewed_at = datetime.now(timezone.utc)
    app_record.updated_at = datetime.now(timezone.utc)
    if previous_status != payload.decision:
        db.add(DataChangeHistory(
            entity_table="internal_job_applications", entity_id=app_record.application_uid,
            change_type="decision", actor_user_id=current_user.id,
            before_json={"status": previous_status}, after_json={
                "status": payload.decision, "posting_id": post.id, "company_id": post.company_id,
            },
        ))
        if payload.decision in ("Selected", "Rejected"):
            for user_id in db.scalars(select(User.id).where(
                User.employee_id == app_record.employee_id, User.company_id == post.company_id,
                User.is_active.is_(True),
            )):
                db.add(UserNotification(
                    user_id=user_id, tenant_id=post.company_id, category="INTERNAL_JOB_APPLICATION",
                    title="Internal application updated",
                    message=f"Your application for {post.title} was {payload.decision.lower()}.",
                    action_url="/me/career",
                ))

    db.commit()

    return {
        "message": f"Application decision recorded: {payload.decision}",
        "application_id": app_record.id,
        "status": app_record.status,
        "employee_id": app_record.employee_id,
        "is_confirmed_internal_movement": payload.decision == "Selected",
        "transfer_decision_id": app_record.transfer_decision_id,
        "transfer_status": app_record.transfer_decision.decision_status if app_record.transfer_decision else None,
    }


