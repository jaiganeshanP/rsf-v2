"""Competency Recognition & Validation Engine Router (v0.6.0)

Endpoints:
- POST   /api/v1/validation/evidence                  Submit CV, portfolio, employment history, declared skills
- GET    /api/v1/validation/evidence/{submission_uid} Retrieve submission details
- GET    /api/v1/validation/employees/{employee_id}/claims List employee skill claims
- PATCH  /api/v1/validation/employment/{record_id}/verify HR verification of employment history
- POST   /api/v1/validation/diagnostics/generate      Generate 10-questions-per-skill diagnostic (80% pass threshold)
- GET    /api/v1/validation/diagnostics/{diagnostic_uid} Retrieve diagnostic test status and questions
- POST   /api/v1/validation/diagnostics/{diagnostic_uid}/evaluate Evaluate diagnostic attempt
- GET    /api/v1/validation/gaps/{employee_id}/{target_role_id} Experience-aware role gap analysis
- POST   /api/v1/validation/roadmaps/generate         Experience-aware personalized roadmap
"""
from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File, Form
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id, get_permissions_for_role
from app.database import get_db
from app.models import (
    DiagnosticAssessment,
    Employee,
    EmployeeEmploymentRecord,
    EmployeeEvidenceSubmission,
    EmployeeSkillClaim,
    JobRole,
    Skill,
    AssessmentAuditLog,
    User,
)
from app.schemas import (
    DiagnosticCreateRequest,
    DiagnosticEvaluateRequest,
    EmploymentRecordVerifyRequest,
    EvidenceSubmissionCreate,
)
from app.services.competency_recognition import (
    compute_experience_aware_role_gaps,
    generate_experience_aware_roadmap,
)
from app.services.diagnostic_engine import (
    evaluate_diagnostic_submission,
    generate_diagnostic_assessment,
)
from app.services.evidence_engine import (
    record_employee_evidence,
    extract_skills_from_cv,
    verify_employment_record,
)


router = APIRouter(prefix="/api/v1/validation", tags=["Competency Validation Engine v0.6.0"])


class ClaimDecision(BaseModel):
    assessed_level: int = Field(ge=1, le=5)
    evidence: str = Field(min_length=10, max_length=10000)


@router.post("/claims/{claim_uid}/request-review")
def api_request_claim_review(claim_uid: str, current_user: User = Depends(get_current_user),
                             db: Session = Depends(get_db)) -> dict[str, str]:
    claim = db.execute(select(EmployeeSkillClaim).where(EmployeeSkillClaim.claim_uid == claim_uid)).scalar_one_or_none()
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    _resolve_emp_id(current_user, claim.employee_id, db)
    if claim.validation_status != "verified":
        claim.validation_status = "validation_requested"
        db.add(AssessmentAuditLog(company_id=claim.company_id, actor_user_id=current_user.id,
            actor_email=current_user.email, actor_role=current_user.role, action="claim_review_requested",
            resource_type="employee_skill_claim", resource_uid=claim.claim_uid,
            details_json={"employee_id": claim.employee_id, "skill_id": claim.skill_id}))

        emp = db.get(Employee, claim.employee_id)
        if emp and emp.manager_id:
            mgr_user = db.execute(select(User).where(User.employee_id == emp.manager_id)).scalars().first()
            if mgr_user:
                from app.models import UserNotification
                db.add(UserNotification(
                    user_id=mgr_user.id,
                    tenant_id=claim.company_id,
                    category="CLAIM_VALIDATION",
                    title="Skill Validation Evidence Submitted",
                    message=f"{emp.full_name} submitted evidence for {claim.skill_id} L{claim.claimed_level}",
                    action_url=f"/learning/validation?claim_uid={claim.claim_uid}",
                ))
        db.commit()
    return {"claim_uid": claim.claim_uid, "status": claim.validation_status}


@router.get("/review-requests")
def api_claim_review_queue(current_user: User = Depends(get_current_user),
                           db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    if "assessment:validate" not in get_permissions_for_role(current_user.role):
        raise HTTPException(status_code=403, detail="Authorised assessor required")
    stmt = select(EmployeeSkillClaim).join(Employee).where(EmployeeSkillClaim.validation_status == "validation_requested")
    company_id = get_scoped_company_id(current_user)
    if company_id:
        stmt = stmt.where(EmployeeSkillClaim.company_id == company_id, Employee.company_id == company_id)
    if current_user.role == "manager":
        if not current_user.employee_id:
            raise HTTPException(status_code=403, detail="Manager account requires an employee profile")
        stmt = stmt.where(Employee.manager_id == current_user.employee_id)
    return [{"claim_uid": claim.claim_uid, "employee_id": claim.employee_id,
             "skill_id": claim.skill_id, "claimed_level": claim.claimed_level,
             "evidence": claim.evidence_summary}
            for claim in db.execute(stmt).scalars().all()]


@router.post("/claims/{claim_uid}/validate")
def api_validate_claim(claim_uid: str, payload: ClaimDecision,
                       current_user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)) -> dict[str, Any]:
    from app.services.org_portal import record_assessment
    from datetime import date
    if "assessment:validate" not in get_permissions_for_role(current_user.role):
        raise HTTPException(status_code=403, detail="Authorised assessor required")
    claim = db.scalar(
        select(EmployeeSkillClaim).where(EmployeeSkillClaim.claim_uid == claim_uid).with_for_update()
    )
    if not claim:
        raise HTTPException(status_code=404, detail="Claim not found")
    _resolve_emp_id(current_user, claim.employee_id, db, reviewing_claim=True)
    if current_user.employee_id == claim.employee_id:
        raise HTTPException(status_code=403, detail="An independent assessor must validate your claim")
    if claim.validation_status != "validation_requested":
        raise HTTPException(status_code=409, detail="Claim is not awaiting validation")
    record = record_assessment(db, employee_id=claim.employee_id, skill_id=claim.skill_id,
        assessed_level=payload.assessed_level, provenance="Validated", assessed_on=date.today(),
        assessor_name=current_user.full_name, evidence=payload.evidence, source_system="claim_review",
        source_key=f"claim-review:{claim.claim_uid}", actor_user_id=current_user.id,
        actor_role=current_user.role, actor_company_id=current_user.company_id,
        actor_employee_id=current_user.employee_id, from_claim_review=True)
    claim.validation_status = "verified"
    db.add(AssessmentAuditLog(company_id=claim.company_id, actor_user_id=current_user.id,
        actor_email=current_user.email, actor_role=current_user.role, action="claim_validated",
        resource_type="employee_skill_claim", resource_uid=claim.claim_uid,
        details_json={"assessment_uid": record.assessment_uid, "assessed_level": payload.assessed_level}))
    db.commit()
    return {"claim_uid": claim.claim_uid, "assessment_uid": record.assessment_uid,
            "assessed_level": record.assessed_level, "status": "verified"}


@router.post("/cv/preview")
def api_preview_cv(file: UploadFile = File(...), consent: bool = Form(...),
                         current_user: User = Depends(get_current_user),
                         db: Session = Depends(get_db)) -> dict[str, Any]:
    from app.services.cv_upload import extract_cv_text, MAX_CV_BYTES
    if not consent:
        raise HTTPException(status_code=400, detail="Consent to local CV processing is required")
    try:
        data = file.file.read(MAX_CV_BYTES + 1)
        text = extract_cv_text(file.filename or "", data)
        return {"filename": file.filename, "text": text,
                "claims": extract_skills_from_cv(text, db),
                "verified": False, "review_required": True}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        file.file.close()


@router.get("/roles")
def api_evidence_role_catalog(current_user: User = Depends(get_current_user),
                              db: Session = Depends(get_db)) -> list[dict[str, str]]:
    company_id = get_scoped_company_id(current_user)
    stmt = select(JobRole).order_by(JobRole.job_title)
    if company_id:
        stmt = stmt.where(JobRole.company_id == company_id)
    return [{"id": role.id, "name": role.job_title, "seniority": role.career_level}
            for role in db.execute(stmt).scalars().all()]


@router.get("/skills")
def api_evidence_skill_catalog(include_archived: bool = False, current_user: User = Depends(get_current_user),
                               db: Session = Depends(get_db)) -> list[dict[str, str]]:
    from app.models import RoleSkillMapping, SkillLibraryMetadata
    from app.auth import get_permissions_for_role
    if include_archived and "archive:read" not in get_permissions_for_role(current_user.role):raise HTTPException(403,"Archive access denied")
    query=select(Skill).outerjoin(SkillLibraryMetadata,SkillLibraryMetadata.skill_id==Skill.id)
    if current_user.role not in ("platform_admin","super_admin"):
        from sqlalchemy import or_
        query=query.where(or_(SkillLibraryMetadata.company_id.is_(None),SkillLibraryMetadata.company_id==current_user.company_id))
    if not include_archived:
        active=select(RoleSkillMapping.skill_id).where(RoleSkillMapping.lifecycle_status=="Active")
        query=query.where(Skill.id.in_(active))
    return [{"id":skill.id,"name":skill.name} for skill in db.scalars(query.order_by(Skill.name))]


def _resolve_emp_id(
    current_user: User, employee_id: str | None, db: Session, *, reviewing_claim: bool = False
) -> str:
    employee_id = employee_id or current_user.employee_id
    if not employee_id:
        raise HTTPException(status_code=400, detail="employee_id parameter is required")
    emp = db.get(Employee, employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    scoped = get_scoped_company_id(current_user)
    if scoped and emp.company_id != scoped:
        raise HTTPException(status_code=403, detail="Access denied: different organisation")
    if current_user.role == "employee" and employee_id != current_user.employee_id:
        raise HTTPException(status_code=403, detail="Access denied: employees may only access their own records")
    if current_user.role == "manager" and (not current_user.employee_id or (emp.id != current_user.employee_id and emp.manager_id != current_user.employee_id)):
        raise HTTPException(status_code=403, detail="Access denied: managers may only access their team")
    if reviewing_claim and current_user.role == "expert":
        return employee_id
    if current_user.role not in {"employee", "manager", "hr_admin", "org_admin", "platform_admin", "super_admin"}:
        raise HTTPException(status_code=403, detail="Access denied")
    return employee_id


# ==============================================================================
# PHASE 1: EVIDENCE SUBMISSION & CLAIM EXTRACTION
# ==============================================================================
@router.post("/evidence")
def api_submit_evidence(
    payload: EvidenceSubmissionCreate,
    employee_id: str | None = Query(default=None, description="Employee ID (defaults to current user if employee)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Submit CV text, portfolio, GitHub, employment history, and claimed skills.
    Normalizes skills against the official ABC Technologies taxonomy.
    """
    emp_id = _resolve_emp_id(current_user, employee_id, db)
    emp = db.get(Employee, emp_id)
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee '{emp_id}' not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and emp.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: employee belongs to a different organisation")

    history_dicts = [h.model_dump() for h in payload.employment_history]
    skills_dicts = [s.model_dump() for s in payload.declared_skills]

    try:
        result = record_employee_evidence(
            db,
            company_id=emp.company_id,
            employee_id=emp.id,
            submission_type=payload.submission_type,
            cv_filename=payload.cv_filename,
            cv_raw_text=payload.cv_raw_text,
            portfolio_url=payload.portfolio_url,
            github_url=payload.github_url,
            employment_history=history_dicts,
            declared_skills=skills_dicts,
            ai_consent_granted=payload.ai_consent_granted,
            processing_consent_granted=payload.processing_consent_granted,
            actor_user=current_user,
            onboarding_context={"current_role_id": payload.current_role_id,
                                "target_role_id": payload.target_role_id,
                                "certifications": payload.certifications,
                                "project_evidence": payload.project_evidence},
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/evidence/{submission_uid}")
def api_get_evidence_submission(
    submission_uid: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Retrieve full details of an evidence submission."""
    sub = db.execute(
        select(EmployeeEvidenceSubmission).where(EmployeeEvidenceSubmission.submission_uid == submission_uid)
    ).scalar_one_or_none()
    if not sub:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evidence submission not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and sub.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: submission belongs to a different organisation")

    if current_user.role == "employee" and sub.employee_id != current_user.employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: employees may only view their own submissions")

    _resolve_emp_id(current_user, sub.employee_id, db)

    return {
        "submission_uid": sub.submission_uid,
        "employee_id": sub.employee_id,
        "company_id": sub.company_id,
        "submission_type": sub.submission_type,
        "cv_filename": sub.cv_filename,
        "portfolio_url": sub.portfolio_url,
        "github_url": sub.github_url,
        "ai_consent_granted": sub.ai_consent_granted,
        "status": sub.status,
        "submitted_at": sub.submitted_at.isoformat(),
        "employment_records": [
            {
                "record_uid": r.record_uid,
                "company_name": r.company_name,
                "job_title": r.job_title,
                "start_date": r.start_date.isoformat(),
                "end_date": r.end_date.isoformat() if r.end_date else None,
                "is_current": r.is_current,
                "duration_months": r.duration_months,
                "technologies_used": r.technologies_used,
                "hr_verification_status": r.hr_verification_status,
            }
            for r in sub.employment_records
        ],
        "skill_claims": [
            {
                "claim_uid": c.claim_uid,
                "skill_id": c.skill_id,
                "claimed_level": c.claimed_level,
                "evidence_source": c.evidence_source,
                "extraction_confidence": c.extraction_confidence,
                "validation_status": c.validation_status,
                "raw_extracted_term": c.raw_extracted_term,
            }
            for c in sub.skill_claims
        ],
    }


@router.get("/employees/{employee_id}/claims")
def api_get_employee_claims(
    employee_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    """List an employee's normalized skill claims."""
    emp_id = _resolve_emp_id(current_user, employee_id, db)
    emp = db.get(Employee, emp_id)
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee '{emp_id}' not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and emp.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: employee belongs to a different organisation")

    claims = db.execute(
        select(EmployeeSkillClaim).where(EmployeeSkillClaim.employee_id == emp_id)
    ).scalars().all()

    return [
        {
            "claim_uid": c.claim_uid,
            "skill_id": c.skill_id,
            "claimed_level": c.claimed_level,
            "evidence_source": c.evidence_source,
            "evidence_summary": c.evidence_summary,
            "extraction_confidence": c.extraction_confidence,
            "raw_extracted_term": c.raw_extracted_term,
            "validation_status": c.validation_status,
            "created_at": c.created_at.isoformat(),
        }
        for c in claims
    ]


@router.patch("/employment/{record_id}/verify")
def api_verify_employment(
    record_id: int,
    payload: EmploymentRecordVerifyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """HR verification of past employment records.
    Enforces rule: Employment duration alone does NOT certify technical skill levels.
    """
    if current_user.role not in ["hr_admin", "org_admin", "super_admin", "platform_admin"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only HR or Organisation Administrators may verify employment records")

    rec = db.get(EmployeeEmploymentRecord, record_id)
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employment record not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and rec.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: record belongs to a different organisation")

    try:
        return verify_employment_record(
            db,
            record_id=record_id,
            company_id=rec.company_id,
            status=payload.status,
            hr_user=current_user,
            notes=payload.notes,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ==============================================================================
# PHASE 2 & 3: ADAPTIVE DIAGNOSTIC ASSESSMENT & RECOGNITION
# ==============================================================================
@router.post("/diagnostics/generate")
def api_generate_diagnostic(
    payload: DiagnosticCreateRequest,
    employee_id: str | None = Query(default=None, description="Employee ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Generate adaptive diagnostic with 10 questions per declared skill, mapped to claimed level (L1–L5),
    with practical tasks for higher levels and 80% passing threshold.
    """
    emp_id = _resolve_emp_id(current_user, employee_id, db)
    emp = db.get(Employee, emp_id)
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee '{emp_id}' not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and emp.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: employee belongs to a different organisation")

    targets = [(s.skill_id, s.claimed_level) for s in payload.skills]
    try:
        diag = generate_diagnostic_assessment(
            db,
            employee_id=emp_id,
            company_id=emp.company_id,
            skill_targets=targets,
            target_role_id=payload.target_role_id,
            passing_threshold_percent=payload.passing_threshold_percent,
        )
        return diag
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/diagnostics/{diagnostic_uid}")
def api_get_diagnostic(
    diagnostic_uid: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Retrieve diagnostic assessment status, per-skill results, and question details."""
    diag = db.execute(
        select(DiagnosticAssessment).where(DiagnosticAssessment.diagnostic_uid == diagnostic_uid)
    ).scalar_one_or_none()
    if not diag:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic assessment not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and diag.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: diagnostic belongs to a different organisation")

    if current_user.role == "employee" and diag.employee_id != current_user.employee_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: employees may only view their own diagnostics")

    _resolve_emp_id(current_user, diag.employee_id, db)

    return {
        "diagnostic_uid": diag.diagnostic_uid,
        "assessment_id": diag.assessment_id,
        "employee_id": diag.employee_id,
        "company_id": diag.company_id,
        "target_role_id": diag.target_role_id,
        "passing_threshold_percent": diag.passing_threshold_percent,
        "status": diag.status,
        "overall_score": diag.overall_score,
        "overall_passed": diag.overall_passed,
        "skills": [
            {
                "skill_id": sr.skill_id,
                "tested_level": sr.tested_level,
                "questions_count": sr.questions_count,
                "correct_count": sr.correct_count,
                "score_percent": sr.score_percent,
                "passed": sr.passed,
                "prerequisites_satisfied": sr.prerequisites_satisfied,
                "failed_competency_areas": sr.failed_competency_areas,
                "recommended_action": sr.recommended_action,
                "lower_diagnostic_offered_level": sr.lower_diagnostic_offered_level,
            }
            for sr in diag.skill_results
        ],
    }


@router.post("/diagnostics/{diagnostic_uid}/evaluate")
def api_evaluate_diagnostic(
    diagnostic_uid: str,
    payload: DiagnosticEvaluateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Evaluate diagnostic submission against 80% passing threshold.
    Recognizes tested competency and prerequisites if passed.
    Protects higher verified proficiency from ever being downgraded if failed.
    """
    diag = db.execute(
        select(DiagnosticAssessment).where(DiagnosticAssessment.diagnostic_uid == diagnostic_uid)
    ).scalar_one_or_none()
    if not diag:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Diagnostic assessment not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and diag.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: diagnostic belongs to a different organisation")

    _resolve_emp_id(current_user, diag.employee_id, db)
    if "assessment:validate" not in get_permissions_for_role(current_user.role):
        raise HTTPException(status_code=403, detail="Authorised assessor validation required")

    try:
        result = evaluate_diagnostic_submission(
            db,
            diagnostic_uid=diagnostic_uid,
            attempt_id=payload.attempt_id,
            evaluator_user=current_user,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ==============================================================================
# PHASE 4 & 6: EXPERIENCE-AWARE ROLE GAPS & PERSONALIZED ROADMAP
# ==============================================================================
@router.get("/gaps/{employee_id}/{target_role_id}")
def api_get_experience_aware_gaps(
    employee_id: str,
    target_role_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Calculate experience-aware role gaps distinguishing between claimed,
    demonstrated, missing, and verified skills.
    """
    emp_id = _resolve_emp_id(current_user, employee_id, db)
    scoped_cid = get_scoped_company_id(current_user)

    try:
        return compute_experience_aware_role_gaps(
            db,
            employee_id=emp_id,
            target_role_id=target_role_id,
            scoped_company_id=scoped_cid,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/roadmaps/generate")
def api_generate_experience_aware_roadmap(
    target_role_id: str,
    employee_id: str | None = Query(default=None),
    daily_commitment_minutes: int = Query(default=30),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    """Generate personalized roadmap skipping verified prior competencies and scheduling
    validation diagnostics for claimed skills.
    """
    emp_id = _resolve_emp_id(current_user, employee_id, db)
    emp = db.get(Employee, emp_id)
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    scoped_cid = get_scoped_company_id(current_user)
    if scoped_cid and emp.company_id != scoped_cid:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied: employee belongs to a different organisation")

    try:
        return generate_experience_aware_roadmap(
            db,
            employee_id=emp_id,
            target_role_id=target_role_id,
            daily_commitment_minutes=daily_commitment_minutes,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
