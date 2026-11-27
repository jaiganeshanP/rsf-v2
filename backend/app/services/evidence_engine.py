"""Evidence Collection & Skill Normalization Engine (v0.6.0)

Extracts and normalizes employee-submitted evidence (CV, portfolio, GitHub, employment history)
against the official ABC Technologies skill taxonomy (65 skills).

Hard Business Rules:
1. Employment duration alone must NOT certify technical skill levels.
2. Evidence extraction confidence and claimed levels are stored separately from official verified proficiency.
3. Private CV or portfolio data is never sent to external AI without explicit consent (ai_consent_granted=True).
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import re
import uuid
from typing import Any

from app.services.validator import SKILL_SYNONYMS
from app.services.skill_identity import resolve_skill
from app.services.evidence_urls import validate_evidence_url

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Company,
    AssessmentAuditLog,
    Employee,
    EmployeeEmploymentRecord,
    EmployeeEvidenceSubmission,
    EmployeeSkillClaim,
    JobRole,
    Skill,
    User,
)


# ==============================================================================
# TAXONOMY ALIAS MAPPING TO OFFICIAL SKILL IDs (ABC Technologies Official v3.1)
# ==============================================================================
TAXONOMY_SYNONYMS: dict[str, str] = {
    # Programming & Languages
    "sql": "S001",
    "postgresql": "S001",
    "postgres": "S001",
    "mysql": "S001",
    "sql server": "S001",
    "tsql": "S001",
    "plsql": "S001",
    "sqlite": "S001",
    "database queries": "S001",
    "python": "S002",
    "python 3": "S002",
    "python3": "S002",
    "fastapi": "S002",
    "django": "S002",
    "flask": "S002",
    "asyncio": "S002",
    "java": "S013",
    "spring boot": "S013",
    "spring": "S013",
    "hibernate": "S013",
    "jvm": "S013",
    "javascript": "S014",
    "js": "S014",
    "es6": "S014",
    "typescript": "S015",
    "ts": "S015",
    "react": "S016",
    "react.js": "S016",
    "reactjs": "S016",
    "next.js": "S016",
    "redux": "S016",
    "node.js": "S017",
    "nodejs": "S017",
    "node": "S017",
    "express": "S017",
    "express.js": "S017",
    "rest api": "S018",
    "restful": "S018",
    "rest api design": "S018",
    "api design": "S018",
    "automated testing": "S019",
    "test automation": "S019",
    "pytest": "S019",
    "playwright": "S019",
    "selenium": "S019",
    "jest": "S019",
    "cypress": "S019",
    "unit testing": "S019",
    "git": "S020",
    "github": "S020",
    "gitlab": "S020",
    "version control": "S020",
    "docker": "S021",
    "containerization": "S021",
    "containers": "S021",
    "kubernetes": "S022",
    "k8s": "S022",
    "aws": "S023",
    "aws cloud services": "S023",
    "amazon web services": "S023",
    "ec2": "S023",
    "s3": "S023",
    "lambda": "S023",
    "ci/cd": "S024",
    "continuous integration": "S024",
    "github actions": "S024",
    "jenkins": "S024",
    "linux": "S025",
    "linux administration": "S025",
    "bash": "S025",
    "shell scripting": "S025",
    "monitoring": "S026",
    "observability": "S026",
    "prometheus": "S026",
    "grafana": "S026",
    "datadog": "S026",
    # Data & Analytics
    "microsoft excel": "S003",
    "excel": "S003",
    "power bi": "S004",
    "powerbi": "S004",
    "tableau": "S005",
    "statistical analysis": "S006",
    "statistics": "S006",
    "data modelling": "S007",
    "data modeling": "S007",
    "dimensional modeling": "S007",
    "etl": "S008",
    "etl processes": "S008",
    "data pipeline": "S008",
    "airflow": "S008",
    "generative ai": "S009",
    "llm": "S009",
    "genai": "S009",
    "machine learning": "S035",
    "ml": "S035",
    "scikit-learn": "S035",
    "pytorch": "S035",
    "tensorflow": "S035",
    "spark": "S036",
    "apache spark": "S036",
    "pyspark": "S036",
    "cloud data warehousing": "S037",
    "snowflake": "S037",
    "bigquery": "S037",
    "redshift": "S037",
    "data governance": "S043",
    "dbt": "S058",
    "rag": "S059",
    "retrieval-augmented generation": "S059",
    "delta lake": "S060",
    "iceberg": "S060",
    # Industry & Banking
    "credit risk": "S010",
    "credit risk analysis": "S010",
    "aml": "S011",
    "anti-money laundering": "S011",
    "transaction monitoring": "S011",
    "regulatory reporting": "S012",
    "finops": "S062",
    "iso 20022": "S063",
    # Delivery & Management
    "agile": "S040",
    "scrum": "S040",
    "agile delivery": "S040",
    "requirements analysis": "S039",
    "project planning": "S041",
    "api integration": "S042",
    "information security": "S044",
}


def _infer_level_from_context(text: str, skill_term: str) -> int:
    """Infer claimed level 1–5 from contextual keywords surrounding the skill mention."""
    pattern = rf"(?:(?:senior|lead|principal|architect|expert|specialist|staff|advanced|(\d+)\+?\s*years?)\s+[^.\n]*?{re.escape(skill_term)}|{re.escape(skill_term)}[^.\n]*?(?:senior|lead|principal|architect|expert|specialist|staff|advanced|(\d+)\+?\s*years?))"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        years = match.group(1) or match.group(2)
        if years and int(years) >= 5:
            return 4
        elif years and int(years) >= 3:
            return 3
        return 4

    # Check for intermediate / production keywords
    intermediate_pattern = rf"(?:(?:intermediate|production|experienced|building|maintaining|3\s*years?)\s+[^.\n]*?{re.escape(skill_term)}|{re.escape(skill_term)}[^.\n]*?(?:intermediate|production|experienced|building|maintaining))"
    if re.search(intermediate_pattern, text, re.IGNORECASE):
        return 3

    # Check for beginner / foundational keywords
    beginner_pattern = rf"(?:(?:beginner|learning|coursework|academic|basic|junior|entry|intern)\s+[^.\n]*?{re.escape(skill_term)}|{re.escape(skill_term)}[^.\n]*?(?:beginner|learning|coursework|academic|basic|junior|entry|intern))"
    if re.search(beginner_pattern, text, re.IGNORECASE):
        return 1

    # Default to Foundational Level 2
    return 2


def extract_skills_from_cv(
    cv_text: str,
    db: Session,
    ai_consent_granted: bool = False,
) -> list[dict[str, Any]]:
    """Extract and normalize skills from CV text against official ABC Technologies taxonomy.
    
    If ai_consent_granted is False, strictly executes local deterministic rule-based NLP.
    Never transmits unconsented text outside the security boundary.
    """
    if not cv_text or not cv_text.strip():
        return []

    # Load official skills map from database
    official_skills = {
        s.id: s for s in db.execute(select(Skill)).scalars().all()
    }
    extracted: dict[str, dict[str, Any]] = {}

    # 1. Exact match against official skill names
    for skill_id, skill in official_skills.items():
        name_lower = skill.name.lower()
        # Word boundary match
        pattern = rf"\b{re.escape(name_lower)}\b"
        if re.search(pattern, cv_text, re.IGNORECASE):
            level = _infer_level_from_context(cv_text, name_lower)
            extracted[skill_id] = {
                "skill_id": skill.id,
                "skill_name": skill.name,
                "category": skill.category,
                "claimed_level": level,
                "evidence_source": "cv_extraction",
                "extraction_confidence": 0.95,
                "raw_extracted_term": skill.name,
                "evidence_summary": f"Detected in CV: '{skill.name}' (Inferred L{level} based on experience keywords)",
            }

    # 2. Match against taxonomy synonyms & technology aliases
    # Sort synonyms by length descending to match longest phrase first
    sorted_synonyms = sorted(SKILL_SYNONYMS.keys(), key=len, reverse=True)
    for syn in sorted_synonyms:
        matched_skill, _ = resolve_skill(syn, official_skills.values())
        if matched_skill is None:
            continue
        skill_id = matched_skill.id
        if skill_id in extracted:
            continue  # Already matched with higher confidence exact name

        skill = official_skills.get(skill_id)
        if not skill:
            continue

        pattern = rf"\b{re.escape(syn)}\b"
        if re.search(pattern, cv_text, re.IGNORECASE):
            level = _infer_level_from_context(cv_text, syn)
            extracted[skill_id] = {
                "skill_id": skill.id,
                "skill_name": skill.name,
                "category": skill.category,
                "claimed_level": level,
                "evidence_source": "cv_extraction",
                "extraction_confidence": 0.85,
                "raw_extracted_term": syn,
                "evidence_summary": f"Normalized alias '{syn}' → '{skill.name}' (Inferred L{level})",
            }

    return list(extracted.values())


def extract_skills_from_portfolio(
    portfolio_url: str | None,
    github_url: str | None,
    claimed_tech_list: list[str] | None,
    db: Session,
) -> list[dict[str, Any]]:
    """Normalize portfolio, GitHub, and claimed tech keywords into official taxonomy claims."""
    official_skills = {
        s.id: s for s in db.execute(select(Skill)).scalars().all()
    }
    claims: dict[str, dict[str, Any]] = {}

    tech_terms = list(claimed_tech_list or [])
    # A URL alone is evidence location, not evidence of any technical skill.

    for raw_term in tech_terms:
        term_clean = raw_term.strip().lower()
        if not term_clean:
            continue

        matched, _ = resolve_skill(term_clean, official_skills.values())
        matched_id = matched.id if matched else None

        if matched_id and matched_id in official_skills:
            skill = official_skills[matched_id]
            claims[matched_id] = {
                "skill_id": skill.id,
                "skill_name": skill.name,
                "category": skill.category,
                "claimed_level": 2,  # Default portfolio claim level
                "evidence_source": "github_portfolio",
                "extraction_confidence": 0.90,
                "raw_extracted_term": raw_term,
                "evidence_summary": f"Referenced in portfolio / GitHub: '{raw_term}'",
            }

    return list(claims.values())


def record_employee_evidence(
    db: Session,
    *,
    company_id: str,
    employee_id: str,
    submission_type: str = "combined",
    cv_filename: str | None = None,
    cv_raw_text: str | None = None,
    portfolio_url: str | None = None,
    github_url: str | None = None,
    employment_history: list[dict[str, Any]] | None = None,
    declared_skills: list[dict[str, Any]] | None = None,
    ai_consent_granted: bool = False,
    processing_consent_granted: bool = False,
    actor_user: User | None = None,
    onboarding_context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Store complete evidence submission, create unverified claims, and parse employment records."""
    emp = db.get(Employee, employee_id)
    if emp is None:
        raise ValueError(f"Employee '{employee_id}' not found")
    if emp.company_id != company_id:
        raise ValueError("Organisation isolation violation: employee belongs to a different company")

    portfolio_url = validate_evidence_url(portfolio_url)
    github_url = validate_evidence_url(github_url, github=True)

    context = onboarding_context or {}
    for field in ("current_role_id", "target_role_id"):
        if context.get(field):
            selected_role = db.get(JobRole, context[field])
            if selected_role is None or selected_role.company_id != company_id:
                raise ValueError("Selected role must belong to the employee organisation")

    submission_uid = f"SUB-{uuid.uuid4().hex[:12].upper()}"
    submission = EmployeeEvidenceSubmission(
        submission_uid=submission_uid,
        company_id=company_id,
        employee_id=employee_id,
        submission_type=submission_type,
        cv_filename=cv_filename,
        cv_raw_text=cv_raw_text,
        portfolio_url=portfolio_url,
        github_url=github_url,
        ai_consent_granted=ai_consent_granted,
        status="processed",
        submitted_at=datetime.now(timezone.utc),
    )
    db.add(submission)
    db.flush()

    db.add(AssessmentAuditLog(
        company_id=company_id, actor_user_id=actor_user.id if actor_user else None,
        actor_email=actor_user.email if actor_user else None,
        actor_role=actor_user.role if actor_user else "system",
        action="evidence_consent_recorded", resource_type="employee_evidence",
        resource_uid=submission_uid,
        details_json={"employee_id": employee_id, "local_processing_consent": processing_consent_granted,
                      "external_ai_consent": ai_consent_granted, "filename": cv_filename,
                      "onboarding_context": context},
    ))

    # 1. Process Employment History
    created_records: list[EmployeeEmploymentRecord] = []
    total_experience_months = 0
    if employment_history:
        for rec in employment_history:
            s_date = rec.get("start_date")
            e_date = rec.get("end_date")
            if isinstance(s_date, str):
                s_date = date.fromisoformat(s_date)
            if isinstance(e_date, str):
                e_date = date.fromisoformat(e_date)

            is_curr = rec.get("is_current", e_date is None)
            duration = rec.get("duration_months")
            if duration is None:
                end_calc = e_date or date.today()
                if s_date:
                    duration = max(1, (end_calc.year - s_date.year) * 12 + (end_calc.month - s_date.month))
                else:
                    duration = 0
            total_experience_months += duration

            emp_rec = EmployeeEmploymentRecord(
                record_uid=f"EMP-REC-{uuid.uuid4().hex[:8].upper()}",
                submission_id=submission.id,
                company_id=company_id,
                employee_id=employee_id,
                company_name=rec.get("company_name", "Previous Company"),
                job_title=rec.get("job_title", "Professional"),
                start_date=s_date or date.today(),
                end_date=e_date,
                is_current=is_curr,
                duration_months=duration,
                responsibilities_text=rec.get("responsibilities_text"),
                technologies_used=rec.get("technologies_used", []),
                hr_verification_status="pending",
            )
            db.add(emp_rec)
            created_records.append(emp_rec)

    # 2. Extract Skills from CV
    cv_skills = extract_skills_from_cv(cv_raw_text or "", db, ai_consent_granted=ai_consent_granted)

    # 3. Extract Skills from Portfolio / GitHub
    tech_from_records = []
    if employment_history:
        for r in employment_history:
            tech_from_records.extend(r.get("technologies_used", []))

    port_skills = extract_skills_from_portfolio(
        portfolio_url=portfolio_url,
        github_url=github_url,
        claimed_tech_list=tech_from_records,
        db=db,
    )

    # 4. Merge all extracted & declared skills
    # Precedence: manually declared > cv_extracted > portfolio
    merged_claims: dict[str, dict[str, Any]] = {}
    for ps in port_skills:
        merged_claims[ps["skill_id"]] = ps

    for cs in cv_skills:
        merged_claims[cs["skill_id"]] = cs

    if declared_skills:
        for ds in declared_skills:
            sid = ds.get("skill_id")
            if not sid:
                continue
            skill = db.get(Skill, sid)
            if not skill:
                continue
            lvl = int(ds.get("claimed_level", 2))
            merged_claims[sid] = {
                "skill_id": skill.id,
                "skill_name": skill.name,
                "category": skill.category,
                "claimed_level": max(1, min(5, lvl)),
                "evidence_source": "self_declaration",
                "extraction_confidence": 1.0,
                "raw_extracted_term": ds.get("raw_term") or skill.name,
                "evidence_summary": ds.get("notes") or f"Self-declared L{lvl}",
            }

    # Persist Skill Claims
    created_claims: list[EmployeeSkillClaim] = []
    for item in merged_claims.values():
        claim = EmployeeSkillClaim(
            claim_uid=f"CLM-{uuid.uuid4().hex[:10].upper()}",
            submission_id=submission.id,
            company_id=company_id,
            employee_id=employee_id,
            skill_id=item["skill_id"],
            claimed_level=item["claimed_level"],
            evidence_source=item["evidence_source"],
            evidence_summary=item.get("evidence_summary"),
            extraction_confidence=item.get("extraction_confidence", 1.0),
            raw_extracted_term=item.get("raw_extracted_term"),
            validation_status="unverified",
        )
        db.add(claim)
        created_claims.append(claim)

    db.commit()
    db.refresh(submission)

    return {
        "submission_uid": submission.submission_uid,
        "employee_id": employee_id,
        "company_id": company_id,
        "status": submission.status,
        "total_experience_months": total_experience_months,
        "employment_records_count": len(created_records),
        "claims_count": len(created_claims),
        "claims": [
            {
                "claim_uid": c.claim_uid,
                "skill_id": c.skill_id,
                "claimed_level": c.claimed_level,
                "evidence_source": c.evidence_source,
                "extraction_confidence": c.extraction_confidence,
                "validation_status": c.validation_status,
            }
            for c in created_claims
        ],
    }


def verify_employment_record(
    db: Session,
    *,
    record_id: int,
    company_id: str,
    status: str,  # "verified" | "unverified" | "disputed"
    hr_user: User,
    notes: str | None = None,
) -> dict[str, Any]:
    """HR verification of employment tenure.
    
    CRITICAL RULE:
    HR employment validation confirms employment authenticities,
    but employment duration alone must NEVER certify technical skill levels.
    """
    rec = db.get(EmployeeEmploymentRecord, record_id)
    if not rec:
        raise ValueError(f"Employment record {record_id} not found")
    if rec.company_id != company_id:
        raise ValueError("Organisation isolation violation: record belongs to a different organisation")

    if status not in ["verified", "unverified", "disputed"]:
        raise ValueError(f"Invalid status: {status}")

    rec.hr_verification_status = status
    rec.hr_verified_by_user_id = hr_user.id
    rec.hr_verified_at = datetime.now(timezone.utc)
    rec.hr_verification_notes = notes
    db.commit()
    db.refresh(rec)

    return {
        "record_uid": rec.record_uid,
        "company_name": rec.company_name,
        "job_title": rec.job_title,
        "duration_months": rec.duration_months,
        "hr_verification_status": rec.hr_verification_status,
        "hr_verified_at": rec.hr_verified_at.isoformat() if rec.hr_verified_at else None,
        "policy_notice": "Employment verified by HR. Note: Employment duration does not certify technical skill levels.",
    }
