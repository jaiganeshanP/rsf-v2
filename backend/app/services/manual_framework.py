"""User-authored frameworks enter the existing approval workflow without AI."""
from datetime import date
from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.models import GeneratedFramework, ValidatedRoleSkill
from app.services.validator import resolve_proficiency


class ManualCompetency(BaseModel):
    skill_name: str = Field(min_length=2, max_length=200)
    definition: str = Field(min_length=10, max_length=1000)
    required_proficiency: int = Field(ge=1, le=5)
    evidence_reference: str = Field(min_length=5, max_length=2000)

    @field_validator("skill_name", "definition", "evidence_reference")
    @classmethod
    def strip_nonempty(cls, value):
        if not value.strip():
            raise ValueError("Value must not be blank")
        return value.strip()


class ManualFrameworkRequest(BaseModel):
    job_role: str = Field(min_length=2, max_length=255)
    domain: str = Field(min_length=2, max_length=255)
    industry: str = Field(min_length=2, max_length=255)
    skills: list[ManualCompetency] = Field(min_length=1, max_length=100)

    @field_validator("job_role", "domain", "industry")
    @classmethod
    def strip_nonempty(cls, value):
        if not value.strip():
            raise ValueError("Value must not be blank")
        return value.strip()


def submit_manual_framework(db: Session, payload: ManualFrameworkRequest, user=None):
    pixel_id = "TEMP-FW-" + uuid4().hex[:12].upper()
    if len({s.skill_name.casefold() for s in payload.skills}) != len(payload.skills):
        raise HTTPException(422, "Duplicate competency names in manual framework")
    rows = []
    for idx, skill in enumerate(payload.skills, 1):
        level, number = resolve_proficiency(skill.required_proficiency)
        rows.append(dict(
            pixel_id=f"{pixel_id}-{idx:03d}", role_name=payload.job_role,
            domain=payload.domain, industry=payload.industry, approval_id=None,
            skill_id=f"MANUAL-{uuid4().hex[:12].upper()}", skill_name=skill.skill_name,
            skill_category="Technical Methods", skill_type="Role-Specific",
            definition=skill.definition + " Submitted reference (unverified): " + skill.evidence_reference, required_level=level, skill_level=level,
            required_proficiency=number, skill_trend="Insufficient data", trend_ratio=None,
            market_frequency=None, confidence_score=None, market_evidence=[],
            source_type="Manual Submission", validation_status="Needs Review",
            origin="llm_suggested",
        ))
    response = dict(
        status="ok", framework_pixel_id=pixel_id, source_mode="llm_fallback",
        role_summary=dict(role_name=payload.job_role, canonical_role=payload.job_role,
                          domain=payload.domain, industry=payload.industry, geography="Global",
                          experience_level="Experienced", seniority="Mid-level",
                          observation_window={"start": date.today().isoformat(), "end": date.today().isoformat()}),
        framework=rows, evidence=None,
        validation=dict(assumptions=["User-authored framework; references require HR/Admin verification. No AI or market evidence was generated."],
                        requires_review=[r["skill_name"] for r in rows], warnings=[]),
        submission_evidence=[dict(skill_name=s.skill_name, reference=s.evidence_reference) for s in payload.skills],
    )
    db.add(GeneratedFramework(
        pixel_id=pixel_id, role_name=payload.job_role, domain=payload.domain,
        industry=payload.industry, geography="Global", observation_start=date.today(),
        observation_end=date.today(), source_mode="llm_fallback", approval_id=None,
        created_by_user_id=user.id if user else None, response_json=response,
    ))
    db.flush()
    for row in rows:
        db.add(ValidatedRoleSkill(
            framework_pixel_id=pixel_id, **{k: row[k] for k in (
                "skill_id", "pixel_id", "role_name", "skill_name", "skill_category", "skill_type",
                "skill_level", "required_proficiency", "source_type", "validation_status", "market_evidence",
            )}, experience_level="Experienced",
        ))
    db.commit()
    return dict(status="submitted", framework_pixel_id=pixel_id, approval_status="Pending Review")
