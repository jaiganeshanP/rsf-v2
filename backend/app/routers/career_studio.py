"""Career Intelligence, Role Recommendation, Resume Studio, and Onboarding Router."""

from __future__ import annotations

import uuid
from typing import Any
from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_scoped_company_id
from app.database import get_db
from app.models import (
    Employee,
    EmployeeCareerAspiration,
    EmployeeSkillAssessment,
    JobRole,
    RoleSkillMapping,
    Skill,
    User,
)
from app.models_career_studio import CandidateCVExtraction, ResumeDocument, UserOnboardingState
from app.services.cv_intelligence import compute_file_hash, extract_structured_cv
from app.services.cv_upload import MAX_CV_BYTES, extract_cv_text
from app.services.resume_studio_service import (
    build_resume_template,
    export_resume_docx,
    export_resume_pdf,
    rewrite_resume_section,
    score_resume_against_target,
)
from app.services.role_recommendation_engine import recommend_roles_for_candidate
from app.services.skill_normalizer import resolve_canonical_skill

router = APIRouter(prefix="/api/career-studio", tags=["career-studio"])


class CVExtractionUpdateRequest(BaseModel):
    extracted_json: dict[str, Any]
    status: str = Field(default="confirmed", pattern="^(pending_review|confirmed|archived)$")


class RoleRecommendRequest(BaseModel):
    candidate_skills: list[str] = Field(default_factory=list)
    years_of_experience: float = 0.0
    previous_titles: list[str] = Field(default_factory=list)
    career_preferences: list[str] = Field(default_factory=list)
    is_fresher: bool | None = None
    limit: int = Field(default=8, ge=1, le=20)


class ConfirmRoleTargetRequest(BaseModel):
    role_id: str
    confirm_switch: bool = False


class CreateResumeRequest(BaseModel):
    title: str = Field(default="Untitled Resume", min_length=1, max_length=255)
    track: str = Field(default="fresher", pattern="^(fresher|experienced)$")
    creation_method: str = Field(default="scratch", pattern="^(cv_upload|profile_autofill|scratch)$")
    extraction_id: str | None = None
    target_role_id: str | None = None
    target_role_name: str | None = None
    template_id: str = Field(default="ats_classic", pattern="^(ats_classic|ats_modern)$")
    parent_version_id: str | None = None
    content_json: dict[str, Any] | None = None


class UpdateResumeRequest(BaseModel):
    title: str | None = None
    target_role_id: str | None = None
    target_role_name: str | None = None
    template_id: str | None = None
    content_json: dict[str, Any] | None = None
    is_finalized: bool | None = None
    confirm_finalized_update: bool = False


class ATSScoreRequest(BaseModel):
    target_role_id: str | None = None
    job_description: str = ""


class RewriteSectionRequest(BaseModel):
    section_name: str
    original_text: str = ""
    target_role: str = ""
    factual_context: str = ""


class OnboardingUpdateRequest(BaseModel):
    status: str = Field(..., pattern="^(not_started|in_progress|completed|skipped)$")
    completed_steps: list[str] = Field(default_factory=list)
    tour_version: str = "3.0.0"


def _aggregate_user_cv_skills(db: Session, user_id: int) -> list[dict[str, Any]]:
    """Deduplicate canonical skills across all CV versions while preserving all evidence records."""
    rows = db.execute(
        select(CandidateCVExtraction)
        .where(
            CandidateCVExtraction.user_id == user_id,
            CandidateCVExtraction.status != "archived",
        )
        .order_by(CandidateCVExtraction.created_at.asc())
    ).scalars().all()

    merged: dict[str, dict[str, Any]] = {}
    for row in rows:
        skills = (row.extracted_json or {}).get("skills", [])
        for s in skills:
            raw_name = s.get("name", "") if isinstance(s, dict) else str(s)
            if not raw_name:
                continue
            canonical = resolve_canonical_skill(raw_name)
            cid = canonical.lower().replace(" ", "_").replace(".", "_")
            ev_text = s.get("evidence", f"Mentioned in {row.filename}") if isinstance(s, dict) else f"Mentioned in {row.filename}"
            raw_mentions = s.get("raw_mentions", [raw_name]) if isinstance(s, dict) else [raw_name]
            ev_record = {
                "extraction_id": row.id,
                "filename": row.filename,
                "snippet": ev_text,
                "raw_mentions": list(raw_mentions),
                "extracted_at": row.created_at.isoformat() if row.created_at else None,
            }
            if cid not in merged:
                merged[cid] = {
                    "canonical_id": cid,
                    "name": canonical,
                    "raw_mentions": list(dict.fromkeys(raw_mentions)),
                    "evidence_records": [ev_record],
                    "verified": False,
                    "review_required": True,
                }
            else:
                for m in raw_mentions:
                    if m not in merged[cid]["raw_mentions"]:
                        merged[cid]["raw_mentions"].append(m)
                if not any(e["extraction_id"] == row.id and e["snippet"] == ev_text for e in merged[cid]["evidence_records"]):
                    merged[cid]["evidence_records"].append(ev_record)
    return list(merged.values())


# ---------------------------------------------------------------------------
# Phase 1: Intelligent CV Processing
# ---------------------------------------------------------------------------

@router.post("/cv/extract")
def api_extract_cv(
    file: UploadFile = File(...),
    consent: bool = Form(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if not consent:
        raise HTTPException(status_code=400, detail="Consent to local CV processing is required")
    try:
        data = file.file.read(MAX_CV_BYTES + 1)
        file_hash = compute_file_hash(data)
        existing = db.execute(
            select(CandidateCVExtraction).where(
                CandidateCVExtraction.user_id == current_user.id,
                CandidateCVExtraction.file_hash == file_hash,
            )
        ).scalars().first()
        if existing:
            return {
                "id": existing.id,
                "filename": existing.filename,
                "deduplicated": True,
                "status": existing.status,
                "extracted_json": existing.extracted_json,
                "canonical_skills": _aggregate_user_cv_skills(db, current_user.id),
                "verified": False,
                "review_required": True,
            }

        text = extract_cv_text(file.filename or "", data)
        structured = extract_structured_cv(text, db)
        record = CandidateCVExtraction(
            user_id=current_user.id,
            company_id=get_scoped_company_id(current_user),
            filename=file.filename or "cv.pdf",
            file_hash=file_hash,
            raw_text=text,
            extracted_json=structured,
            status="pending_review",
        )
        db.add(record)
        try:
            db.commit()
            db.refresh(record)
            dedup = False
        except IntegrityError:
            db.rollback()
            record = db.execute(
                select(CandidateCVExtraction).where(
                    CandidateCVExtraction.user_id == current_user.id,
                    CandidateCVExtraction.file_hash == file_hash,
                )
            ).scalars().first()
            dedup = True

        return {
            "id": record.id,
            "filename": record.filename,
            "deduplicated": dedup,
            "status": record.status,
            "extracted_json": record.extracted_json,
            "canonical_skills": _aggregate_user_cv_skills(db, current_user.id),
            "verified": False,
            "review_required": True,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        file.file.close()


@router.get("/cv/extractions")
def api_list_cv_extractions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    rows = db.execute(
        select(CandidateCVExtraction)
        .where(CandidateCVExtraction.user_id == current_user.id)
        .order_by(CandidateCVExtraction.created_at.desc())
    ).scalars().all()
    return [
        {
            "id": r.id,
            "filename": r.filename,
            "status": r.status,
            "extracted_json": r.extracted_json,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.get("/cv/skills")
def api_list_deduplicated_cv_skills(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    skills = _aggregate_user_cv_skills(db, current_user.id)
    return {"skills": skills, "count": len(skills)}


@router.put("/cv/extractions/{extraction_id}")
def api_update_cv_extraction(
    extraction_id: str,
    payload: CVExtractionUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    record = db.get(CandidateCVExtraction, extraction_id)
    if not record or record.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="CV extraction not found")
    record.extracted_json = payload.extracted_json
    record.status = payload.status
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "status": record.status,
        "extracted_json": record.extracted_json,
        "canonical_skills": _aggregate_user_cv_skills(db, current_user.id),
    }


@router.delete("/cv/extractions/{extraction_id}", status_code=status.HTTP_204_NO_CONTENT)
def api_delete_cv_extraction(
    extraction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    record = db.get(CandidateCVExtraction, extraction_id)
    if not record or record.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="CV extraction not found")
    db.delete(record)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------------------------------------------------------------------------
# Phase 2 & 3: Intelligent Role Recommendation & Market Trends
# ---------------------------------------------------------------------------

def _get_current_target_role(db: Session, employee_id: str | None) -> tuple[str | None, str | None]:
    if not employee_id:
        return None, None
    asp = db.execute(
        select(EmployeeCareerAspiration, JobRole)
        .join(JobRole, JobRole.id == EmployeeCareerAspiration.target_role_id)
        .where(
            EmployeeCareerAspiration.employee_id == employee_id,
            EmployeeCareerAspiration.aspiration_type == "PRIMARY",
        )
    ).first()
    if asp:
        return asp[1].id, asp[1].job_title
    emp = db.get(Employee, employee_id)
    if emp and emp.role_id:
        jr = db.get(JobRole, emp.role_id)
        if jr:
            return jr.id, jr.job_title
    return None, None


@router.post("/roles/recommend")
def api_recommend_roles(
    payload: RoleRecommendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    validated_skills: list[str] = []
    if current_user.employee_id:
        recs = db.execute(
            select(EmployeeSkillAssessment, Skill)
            .join(Skill, Skill.id == EmployeeSkillAssessment.skill_id)
            .where(EmployeeSkillAssessment.employee_id == current_user.employee_id)
        ).all()
        validated_skills = [s.name for _, s in recs]

    target_id, target_name = _get_current_target_role(db, current_user.employee_id)

    return recommend_roles_for_candidate(
        db,
        candidate_skills=payload.candidate_skills,
        years_of_experience=payload.years_of_experience,
        previous_titles=payload.previous_titles,
        career_preferences=payload.career_preferences,
        validated_skills=validated_skills,
        is_fresher=payload.is_fresher,
        company_id=get_scoped_company_id(current_user),
        employee_id=current_user.employee_id,
        current_target_role_id=target_id,
        current_target_role_name=target_name,
        limit=payload.limit,
    )


@router.post("/roles/confirm-target")
def api_confirm_role_target(
    payload: ConfirmRoleTargetRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    role = db.get(JobRole, payload.role_id)
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    scoped = get_scoped_company_id(current_user)
    if scoped and role.company_id != scoped:
        raise HTTPException(status_code=403, detail="Access denied")
    if not payload.confirm_switch:
        return {"switched": False, "message": "Existing career target retained."}
    if current_user.employee_id:
        existing_asp = db.execute(
            select(EmployeeCareerAspiration).where(
                EmployeeCareerAspiration.employee_id == current_user.employee_id,
                EmployeeCareerAspiration.aspiration_type == "PRIMARY",
            )
        ).scalars().first()
        if existing_asp:
            existing_asp.target_role_id = role.id
        else:
            db.add(
                EmployeeCareerAspiration(
                    id=f"ASP-{uuid.uuid4().hex[:12].upper()}",
                    employee_id=current_user.employee_id,
                    target_role_id=role.id,
                    aspiration_type="PRIMARY",
                    shared_with_manager=False,
                )
            )
        db.commit()
    return {"switched": True, "target_role_id": role.id, "target_role_name": role.job_title}


@router.get("/profile-sync")
def api_profile_sync(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    validated_skills: list[dict[str, Any]] = []
    current_role_id: str | None = None
    current_role_name: str | None = None
    if current_user.employee_id:
        emp = db.get(Employee, current_user.employee_id)
        if emp and emp.role_id:
            jr = db.get(JobRole, emp.role_id)
            if jr:
                current_role_id = jr.id
                current_role_name = jr.job_title
        recs = db.execute(
            select(EmployeeSkillAssessment, Skill)
            .join(Skill, Skill.id == EmployeeSkillAssessment.skill_id)
            .where(EmployeeSkillAssessment.employee_id == current_user.employee_id)
        ).all()
        seen_names: set[str] = set()
        for rec, s in recs:
            if s.name not in seen_names:
                seen_names.add(s.name)
                validated_skills.append({
                    "skill_id": s.id,
                    "name": s.name,
                    "level": rec.assessed_level,
                    "provenance": rec.provenance,
                })
    target_role_id, target_role_name = _get_current_target_role(db, current_user.employee_id)
    resumes = db.execute(
        select(ResumeDocument).where(ResumeDocument.user_id == current_user.id)
    ).scalars().all()
    return {
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "employee_id": current_user.employee_id,
        "current_role_id": current_role_id,
        "current_role_name": current_role_name,
        "target_role_id": target_role_id,
        "target_role_name": target_role_name,
        "validated_skills": validated_skills,
        "has_finalized_resumes": any(r.is_finalized for r in resumes),
        "resume_count": len(resumes),
    }


# ---------------------------------------------------------------------------
# Phase 5, 6, 7, 8: Resume Studio, ATS Scoring, AI Rewrite, PDF/DOCX Export
# ---------------------------------------------------------------------------

def _get_owned_resume(db: Session, resume_id: str, user: User) -> ResumeDocument:
    doc = db.get(ResumeDocument, resume_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")
    if doc.user_id != user.id:
        raise HTTPException(status_code=403, detail="Access denied: you do not own this resume")
    return doc


@router.get("/resumes")
def api_list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    docs = db.execute(
        select(ResumeDocument)
        .where(ResumeDocument.user_id == current_user.id)
        .order_by(ResumeDocument.updated_at.desc())
    ).scalars().all()
    return [
        {
            "id": d.id,
            "title": d.title,
            "track": d.track,
            "creation_method": d.creation_method,
            "target_role_id": d.target_role_id,
            "target_role_name": d.target_role_name,
            "template_id": d.template_id,
            "version_number": d.version_number,
            "parent_version_id": d.parent_version_id,
            "is_finalized": d.is_finalized,
            "ats_score_json": d.ats_score_json,
            "content_json": d.content_json,
            "updated_at": d.updated_at.isoformat(),
        }
        for d in docs
    ]


@router.post("/resumes", status_code=status.HTTP_201_CREATED)
def api_create_resume(
    payload: CreateResumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    extraction_data = None
    if payload.creation_method == "cv_upload":
        if payload.extraction_id:
            ext = db.get(CandidateCVExtraction, payload.extraction_id)
            if not ext or ext.user_id != current_user.id:
                raise HTTPException(status_code=404, detail="CV extraction not found")
            extraction_data = ext.extracted_json
        else:
            latest = db.execute(
                select(CandidateCVExtraction)
                .where(CandidateCVExtraction.user_id == current_user.id)
                .order_by(CandidateCVExtraction.created_at.desc())
            ).scalars().first()
            if latest:
                extraction_data = latest.extracted_json

    profile_data = None
    if payload.creation_method == "profile_autofill":
        validated_skills: list[str] = []
        current_role = payload.target_role_name or ""
        if current_user.employee_id:
            emp = db.get(Employee, current_user.employee_id)
            if emp and emp.role_id and not current_role:
                jr = db.get(JobRole, emp.role_id)
                current_role = jr.job_title if jr else ""
            recs = db.execute(
                select(EmployeeSkillAssessment, Skill)
                .join(Skill, Skill.id == EmployeeSkillAssessment.skill_id)
                .where(EmployeeSkillAssessment.employee_id == current_user.employee_id)
            ).all()
            validated_skills = list(dict.fromkeys(s.name for _, s in recs))
        profile_data = {
            "name": current_user.full_name or current_user.email,
            "email": current_user.email,
            "validated_skills": validated_skills,
            "current_role": current_role,
        }

    version_number = 1
    if payload.parent_version_id:
        parent = _get_owned_resume(db, payload.parent_version_id, current_user)
        version_number = parent.version_number + 1

    content = payload.content_json or build_resume_template(
        track=payload.track,
        creation_method=payload.creation_method,
        extraction_data=extraction_data,
        profile_data=profile_data,
    )

    doc = ResumeDocument(
        user_id=current_user.id,
        company_id=get_scoped_company_id(current_user),
        title=payload.title,
        track=payload.track,
        creation_method=payload.creation_method,
        target_role_id=payload.target_role_id,
        target_role_name=payload.target_role_name,
        template_id=payload.template_id,
        content_json=content,
        version_number=version_number,
        parent_version_id=payload.parent_version_id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {
        "id": doc.id,
        "title": doc.title,
        "track": doc.track,
        "creation_method": doc.creation_method,
        "target_role_id": doc.target_role_id,
        "target_role_name": doc.target_role_name,
        "template_id": doc.template_id,
        "version_number": doc.version_number,
        "parent_version_id": doc.parent_version_id,
        "content_json": doc.content_json,
        "is_finalized": doc.is_finalized,
    }


@router.get("/resumes/{resume_id}")
def api_get_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    doc = _get_owned_resume(db, resume_id, current_user)
    return {
        "id": doc.id,
        "title": doc.title,
        "track": doc.track,
        "creation_method": doc.creation_method,
        "target_role_id": doc.target_role_id,
        "target_role_name": doc.target_role_name,
        "template_id": doc.template_id,
        "content_json": doc.content_json,
        "ats_score_json": doc.ats_score_json,
        "version_number": doc.version_number,
        "parent_version_id": doc.parent_version_id,
        "is_finalized": doc.is_finalized,
    }


@router.put("/resumes/{resume_id}")
def api_update_resume(
    resume_id: str,
    payload: UpdateResumeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    doc = _get_owned_resume(db, resume_id, current_user)
    if doc.is_finalized and not payload.confirm_finalized_update:
        raise HTTPException(
            status_code=409,
            detail="Resume is finalized. Confirm update or create a new version before modifying a finalized resume.",
        )
    if payload.title is not None:
        doc.title = payload.title
    if payload.target_role_id is not None:
        doc.target_role_id = payload.target_role_id
    if payload.target_role_name is not None:
        doc.target_role_name = payload.target_role_name
    if payload.template_id is not None:
        doc.template_id = payload.template_id
    if payload.content_json is not None:
        doc.content_json = payload.content_json
    if payload.is_finalized is not None:
        doc.is_finalized = payload.is_finalized
    db.commit()
    db.refresh(doc)
    return {
        "id": doc.id,
        "title": doc.title,
        "is_finalized": doc.is_finalized,
        "version_number": doc.version_number,
        "content_json": doc.content_json,
    }


@router.delete("/resumes/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def api_delete_resume(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    doc = _get_owned_resume(db, resume_id, current_user)
    db.delete(doc)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/resumes/{resume_id}/ats-score")
def api_score_resume(
    resume_id: str,
    payload: ATSScoreRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    doc = _get_owned_resume(db, resume_id, current_user)
    role_id = payload.target_role_id or doc.target_role_id
    target_skills: list[str] = []
    if role_id:
        rows = db.execute(
            select(Skill)
            .join(RoleSkillMapping, RoleSkillMapping.skill_id == Skill.id)
            .where(RoleSkillMapping.role_id == role_id)
        ).scalars().all()
        target_skills = [s.name for s in rows]

    score = score_resume_against_target(
        doc.content_json,
        track=doc.track,
        target_skills=target_skills,
        job_description=payload.job_description,
    )
    doc.ats_score_json = score
    db.commit()
    return score


@router.post("/resumes/{resume_id}/rewrite")
def api_rewrite_resume_section(
    resume_id: str,
    payload: RewriteSectionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    _get_owned_resume(db, resume_id, current_user)
    return rewrite_resume_section(
        section_name=payload.section_name,
        original_text=payload.original_text,
        target_role=payload.target_role,
        factual_context=payload.factual_context,
    )


@router.get("/resumes/{resume_id}/export/pdf")
def api_export_resume_pdf(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    doc = _get_owned_resume(db, resume_id, current_user)
    pdf_bytes = export_resume_pdf(doc.content_json)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{doc.title}.pdf"'},
    )


@router.get("/resumes/{resume_id}/export/docx")
def api_export_resume_docx(
    resume_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    doc = _get_owned_resume(db, resume_id, current_user)
    docx_bytes = export_resume_docx(doc.content_json)
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{doc.title}.docx"'},
    )


# ---------------------------------------------------------------------------
# Phase 10: Automatic First-Login Onboarding
# ---------------------------------------------------------------------------

@router.get("/onboarding")
def api_get_onboarding_state(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    state = db.execute(
        select(UserOnboardingState).where(UserOnboardingState.user_id == current_user.id)
    ).scalars().first()
    if not state:
        return {
            "persona": current_user.role,
            "tour_version": "3.0.0",
            "status": "not_started",
            "completed_steps": [],
            "should_auto_launch": True,
        }
    return {
        "persona": state.persona,
        "tour_version": state.tour_version,
        "status": state.status,
        "completed_steps": state.completed_steps_json,
        "should_auto_launch": state.status in ("not_started", "in_progress"),
    }


@router.put("/onboarding")
def api_update_onboarding_state(
    payload: OnboardingUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    state = db.execute(
        select(UserOnboardingState).where(UserOnboardingState.user_id == current_user.id)
    ).scalars().first()
    if not state:
        state = UserOnboardingState(
            user_id=current_user.id,
            persona=current_user.role,
            tour_version=payload.tour_version,
            status=payload.status,
            completed_steps_json=payload.completed_steps,
        )
        db.add(state)
    else:
        state.status = payload.status
        state.completed_steps_json = payload.completed_steps
        state.tour_version = payload.tour_version
    db.commit()
    return {
        "persona": state.persona,
        "tour_version": state.tour_version,
        "status": state.status,
        "completed_steps": state.completed_steps_json,
        "should_auto_launch": state.status in ("not_started", "in_progress"),
    }
