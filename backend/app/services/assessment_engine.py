"""Assessment Management & Evaluation Engine (v0.5.0)

Handles:
- Structured assessment definitions and question management.
- Multi-skill weighting and passing criteria.
- Scheduling and session windows with timezone awareness.
- Attempt lifecycle: NOT_STARTED, IN_PROGRESS, SUBMITTED, EXPIRED, UNDER_REVIEW, PASSED, FAILED.
- Objective auto-grading and manager rubric-based evaluation.
- Verified competency progression (never downgrades or overwrites with unverified results).
- Strict multi-tenant isolation, answer key protection, and immutable audit logs.
"""
from datetime import datetime, timezone, timedelta
from typing import Any
import uuid

from fastapi import HTTPException, status
from math import isfinite
from sqlalchemy import func, select, desc
from sqlalchemy.orm import Session

from app.models import (
    Assessment,
    AssessmentSkill,
    AssessmentQuestion,
    AssessmentSchedule,
    AssessmentAssignment,
    AssessmentAttempt,
    AssessmentAuditLog,
    Employee,
    EmployeeSkillAssessment,
    JobRole,
    LearningActivity,
    Skill,
    SkillLibraryMetadata,
    User,
)
from app.services.streak_engine import record_learning_activity
from app.services.proficiency_records import latest_verified_by_skill


OFFICIAL_ROLES = frozenset({"manager", "admin", "org_admin", "hr_admin", "super_admin", "platform_admin"})


def _check_company_access(user: User, company_id: str) -> None:
    if user.role in ("super_admin", "platform_admin"):
        return
    if user.company_id != company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Resource belongs to a different organisation.",
        )


def _can_manage_assessments(user: User) -> bool:
    return user.role in OFFICIAL_ROLES


def log_assessment_audit(
    db: Session,
    *,
    company_id: str,
    actor_user: User | None,
    action: str,
    resource_type: str,
    resource_uid: str,
    details: dict[str, Any] | None = None,
) -> AssessmentAuditLog:
    entry = AssessmentAuditLog(
        company_id=company_id,
        actor_user_id=actor_user.id if actor_user else None,
        actor_email=actor_user.email if actor_user else None,
        actor_role=actor_user.role if actor_user else "system",
        action=action,
        resource_type=resource_type,
        resource_uid=resource_uid,
        details_json=details or {},
    )
    db.add(entry)
    db.flush()
    return entry


# ---------------------------------------------------------------------------
# Assessment Creation & Management
# ---------------------------------------------------------------------------


def create_assessment(
    db: Session,
    payload: Any,
    current_user: User,
) -> Assessment:
    if not _can_manage_assessments(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Only managers and administrators can create assessments.",
        )

    company_id = payload.company_id or current_user.company_id
    if not company_id:
        raise HTTPException(status_code=422, detail="Select an organisation for the assessment")
    _check_company_access(current_user, company_id)

    # Validate target role if provided
    if payload.target_role_id:
        role = db.get(JobRole, payload.target_role_id)
        if role is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Target role {payload.target_role_id!r} not found.",
            )

    if payload.target_role_id:
        _check_company_access(current_user, role.company_id)
        if role.company_id != company_id:
            raise HTTPException(status_code=403, detail="Target role belongs to another organisation")

    skill_ids = {item.skill_id for item in [*payload.skills, *payload.questions] if item.skill_id}
    for skill_id in skill_ids:
        metadata = db.get(SkillLibraryMetadata, skill_id)
        if not db.get(Skill, skill_id) or (metadata and metadata.company_id not in (None, company_id)):
            raise HTTPException(status_code=404, detail=f"Skill {skill_id!r} not found.")

    assessment_uid = f"ASM-DEF-{uuid.uuid4().hex[:10].upper()}"
    assessment = Assessment(
        assessment_uid=assessment_uid,
        company_id=company_id,
        title=payload.title.strip(),
        description=payload.description.strip() if payload.description else None,
        assessment_type=payload.assessment_type,
        target_role_id=payload.target_role_id,
        target_proficiency_level=payload.target_proficiency_level,
        time_limit_minutes=payload.time_limit_minutes,
        passing_score_percent=payload.passing_score_percent,
        max_attempts=payload.max_attempts,
        is_auto_graded=payload.is_auto_graded,
        requires_manager_review=payload.requires_manager_review,
        status="active",
        created_by_user_id=current_user.id,
    )
    db.add(assessment)
    db.flush()

    # Link skills
    for s in payload.skills:
        asm_skill = AssessmentSkill(
            assessment_id=assessment.id,
            skill_id=s.skill_id,
            target_level=s.target_level,
            weight=s.weight,
        )
        db.add(asm_skill)

    # Link questions
    seq = 0
    for q in payload.questions:
        seq += 1
        qst = AssessmentQuestion(
            question_uid=f"QST-{uuid.uuid4().hex[:10].upper()}",
            assessment_id=assessment.id,
            skill_id=q.skill_id,
            question_text=q.question_text.strip(),
            question_type=q.question_type,
            options_json=[opt.model_dump() for opt in q.options] if q.options else None,
            correct_answers_json=q.correct_answers,
            explanation=q.explanation,
            rubric_json=q.rubric,
            points=q.points,
            sequence_order=q.sequence_order or seq,
        )
        db.add(qst)

    log_assessment_audit(
        db,
        company_id=company_id,
        actor_user=current_user,
        action="assessment_created",
        resource_type="assessment",
        resource_uid=assessment_uid,
        details={"title": assessment.title, "skills_count": len(payload.skills), "questions_count": len(payload.questions)},
    )

    db.commit()
    db.refresh(assessment)
    return assessment


def list_assessments(
    db: Session,
    current_user: User,
    *,
    role_id: str | None = None,
    status_filter: str = "active",
    limit: int = 50,
    offset: int = 0,
) -> list[dict[str, Any]]:
    query = select(Assessment).where(
        ~Assessment.assessment_uid.startswith("GAP-ASSESSMENT-")
    ).order_by(desc(Assessment.created_at))
    if current_user.role not in ("super_admin", "platform_admin"):
        query = query.where(Assessment.company_id == current_user.company_id)
    if status_filter != "all":
        query = query.where(Assessment.status == status_filter)
    if role_id:
        query = query.where(Assessment.target_role_id == role_id)

    assessments = db.execute(query.limit(limit).offset(offset)).scalars().all()
    results = []
    for asm in assessments:
        total_pts = sum(q.points for q in asm.questions)
        role = db.get(JobRole, asm.target_role_id) if asm.target_role_id else None
        results.append({
            "id": asm.id,
            "assessment_uid": asm.assessment_uid,
            "company_id": asm.company_id,
            "title": asm.title,
            "description": asm.description,
            "assessment_type": asm.assessment_type,
            "target_role_id": asm.target_role_id,
            "target_role_title": role.job_title if role else None,
            "target_proficiency_level": asm.target_proficiency_level,
            "time_limit_minutes": asm.time_limit_minutes,
            "passing_score_percent": float(asm.passing_score_percent),
            "max_attempts": asm.max_attempts,
            "is_auto_graded": asm.is_auto_graded,
            "requires_manager_review": asm.requires_manager_review,
            "status": asm.status,
            "skills_count": len(asm.skills),
            "questions_count": len(asm.questions),
            "total_points": float(total_pts),
            "created_at": asm.created_at,
            "skills": [
                {
                    "id": sk.id,
                    "skill_id": sk.skill_id,
                    "skill_name": sk.skill.name if sk.skill else sk.skill_id,
                    "target_level": sk.target_level,
                    "weight": float(sk.weight),
                }
                for sk in asm.skills
            ],
        })
    return results


def get_assessment_detail(
    db: Session,
    assessment_id_or_uid: str | int,
    current_user: User,
    *,
    for_admin: bool = False,
) -> dict[str, Any]:
    if isinstance(assessment_id_or_uid, int) or str(assessment_id_or_uid).isdigit():
        asm = db.get(Assessment, int(assessment_id_or_uid))
    else:
        asm = db.execute(
            select(Assessment).where(Assessment.assessment_uid == str(assessment_id_or_uid))
        ).scalar_one_or_none()

    if asm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {assessment_id_or_uid!r} not found.",
        )
    _check_company_access(current_user, asm.company_id)

    role = db.get(JobRole, asm.target_role_id) if asm.target_role_id else None
    total_pts = sum(q.points for q in asm.questions)

    questions_out = []
    # If student, do not show correct answers or grading rubric!
    is_staff = _can_manage_assessments(current_user) and for_admin

    for q in asm.questions:
        skill = db.get(Skill, q.skill_id) if q.skill_id else None
        norm_opts = []
        for opt in (q.options_json or []):
            if isinstance(opt, dict):
                opt_id = str(opt.get("id") or opt.get("key") or opt.get("value") or "").strip()
                norm_opts.append({"id": opt_id, "text": opt.get("text", "")})
            else:
                norm_opts.append({"id": str(opt), "text": str(opt)})
        q_data: dict[str, Any] = {
            "id": q.id,
            "question_uid": q.question_uid,
            "skill_id": q.skill_id,
            "skill_name": skill.name if skill else None,
            "question_text": q.question_text,
            "question_type": q.question_type,
            "options": norm_opts,
            "points": float(q.points),
            "sequence_order": q.sequence_order,
        }
        if is_staff:
            q_data["correct_answers"] = q.correct_answers_json
            q_data["explanation"] = q.explanation
            q_data["rubric"] = q.rubric_json
        questions_out.append(q_data)

    return {
        "id": asm.id,
        "assessment_uid": asm.assessment_uid,
        "company_id": asm.company_id,
        "title": asm.title,
        "description": asm.description,
        "assessment_type": asm.assessment_type,
        "target_role_id": asm.target_role_id,
        "target_role_title": role.job_title if role else None,
        "target_proficiency_level": asm.target_proficiency_level,
        "time_limit_minutes": asm.time_limit_minutes,
        "passing_score_percent": float(asm.passing_score_percent),
        "max_attempts": asm.max_attempts,
        "is_auto_graded": asm.is_auto_graded,
        "requires_manager_review": asm.requires_manager_review,
        "status": asm.status,
        "skills_count": len(asm.skills),
        "questions_count": len(asm.questions),
        "total_points": float(total_pts),
        "created_at": asm.created_at,
        "skills": [
            {
                "id": sk.id,
                "skill_id": sk.skill_id,
                "skill_name": sk.skill.name if sk.skill else sk.skill_id,
                "target_level": sk.target_level,
                "weight": float(sk.weight),
            }
            for sk in asm.skills
        ],
        "questions": questions_out,
    }


# ---------------------------------------------------------------------------
# Scheduling & Timezone Management
# ---------------------------------------------------------------------------


def create_schedule(
    db: Session,
    payload: Any,
    current_user: User,
) -> AssessmentSchedule:
    if not _can_manage_assessments(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Only managers and administrators can schedule assessment sessions.",
        )

    asm = db.get(Assessment, payload.assessment_id)
    if asm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {payload.assessment_id} not found.",
        )
    _check_company_access(current_user, asm.company_id)

    if payload.end_time <= payload.start_time:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Schedule end_time must be strictly after start_time.",
        )

    schedule_uid = f"SCH-{uuid.uuid4().hex[:10].upper()}"
    sched = AssessmentSchedule(
        schedule_uid=schedule_uid,
        company_id=asm.company_id,
        assessment_id=asm.id,
        title=payload.title.strip(),
        start_time=payload.start_time,
        end_time=payload.end_time,
        timezone=payload.timezone,
        is_proctored=payload.is_proctored,
        instructions=payload.instructions.strip() if payload.instructions else None,
        created_by_user_id=current_user.id,
    )
    db.add(sched)
    db.flush()

    # Automatically assign to employee_ids if supplied
    for emp_id in payload.employee_ids:
        emp = db.get(Employee, emp_id)
        if emp and emp.company_id == asm.company_id:
            assign_uid = f"ASN-{uuid.uuid4().hex[:10].upper()}"
            assign = AssessmentAssignment(
                assignment_uid=assign_uid,
                company_id=asm.company_id,
                assessment_id=asm.id,
                schedule_id=sched.id,
                employee_id=emp.id,
                assigned_by_user_id=current_user.id,
                due_date=payload.end_time,
                status="assigned",
            )
            db.add(assign)

    log_assessment_audit(
        db,
        company_id=asm.company_id,
        actor_user=current_user,
        action="schedule_created",
        resource_type="schedule",
        resource_uid=schedule_uid,
        details={
            "assessment_id": asm.id,
            "title": sched.title,
            "start": sched.start_time.isoformat(),
            "end": sched.end_time.isoformat(),
            "assigned_count": len(payload.employee_ids),
        },
    )

    db.commit()
    db.refresh(sched)
    return sched


def list_schedules(
    db: Session,
    current_user: User,
    *,
    limit: int = 50,
    offset: int = 0,
) -> list[dict[str, Any]]:
    query = select(AssessmentSchedule).order_by(desc(AssessmentSchedule.start_time))
    if current_user.role not in ("super_admin", "platform_admin"):
        query = query.where(AssessmentSchedule.company_id == current_user.company_id)

    rows = db.execute(query.limit(limit).offset(offset)).scalars().all()
    results = []
    for s in rows:
        results.append({
            "id": s.id,
            "schedule_uid": s.schedule_uid,
            "company_id": s.company_id,
            "assessment_id": s.assessment_id,
            "assessment_title": s.assessment.title if s.assessment else None,
            "title": s.title,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "timezone": s.timezone,
            "is_proctored": s.is_proctored,
            "instructions": s.instructions,
            "assigned_count": len(s.assignments),
            "created_at": s.created_at,
        })
    return results


# ---------------------------------------------------------------------------
# Assignments & Learner Portfolio
# ---------------------------------------------------------------------------


def assign_assessment(
    db: Session,
    payload: Any,
    current_user: User,
) -> list[AssessmentAssignment]:
    if not _can_manage_assessments(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Only managers and administrators can assign assessments.",
        )

    asm = db.get(Assessment, payload.assessment_id)
    if asm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {payload.assessment_id} not found.",
        )
    _check_company_access(current_user, asm.company_id)

    created = []
    for emp_id in payload.employee_ids:
        emp = db.get(Employee, emp_id)
        if emp is None:
            continue
        if emp.company_id != asm.company_id:
            continue

        # Check existing
        existing = db.execute(
            select(AssessmentAssignment).where(
                AssessmentAssignment.assessment_id == asm.id,
                AssessmentAssignment.employee_id == emp.id,
                AssessmentAssignment.schedule_id == payload.schedule_id,
            )
        ).scalar_one_or_none()
        if existing:
            created.append(existing)
            continue

        assign_uid = f"ASN-{uuid.uuid4().hex[:10].upper()}"
        assign = AssessmentAssignment(
            assignment_uid=assign_uid,
            company_id=asm.company_id,
            assessment_id=asm.id,
            schedule_id=payload.schedule_id,
            employee_id=emp.id,
            assigned_by_user_id=current_user.id,
            due_date=payload.due_date,
            status="assigned",
        )
        db.add(assign)
        created.append(assign)

        log_assessment_audit(
            db,
            company_id=asm.company_id,
            actor_user=current_user,
            action="assessment_assigned",
            resource_type="assignment",
            resource_uid=assign_uid,
            details={"employee_id": emp.id, "assessment_id": asm.id},
        )

    db.commit()
    return created


def list_learner_assignments(
    db: Session,
    current_user: User,
) -> list[dict[str, Any]]:
    if not current_user.employee_id:
        # Fallback to demo employee if dev user without employee_id
        emp = db.execute(
            select(Employee).where(Employee.company_id == current_user.company_id)
        ).scalars().first()
        if not emp:
            return []
        emp_id = emp.id
    else:
        emp_id = current_user.employee_id

    assignments = db.execute(
        select(AssessmentAssignment)
        .where(AssessmentAssignment.employee_id == emp_id)
        .order_by(desc(AssessmentAssignment.created_at))
    ).scalars().all()

    results = []
    for a in assignments:
        asm = a.assessment
        attempts = a.attempts
        scores = [float(att.score_percent) for att in attempts if att.score_percent is not None]
        best_score = max(scores) if scores else None
        latest_attempt = attempts[-1] if attempts else None

        results.append({
            "id": a.id,
            "assignment_uid": a.assignment_uid,
            "company_id": a.company_id,
            "assessment_id": a.assessment_id,
            "assessment_title": asm.title,
            "assessment_uid": asm.assessment_uid,
            "assessment_type": asm.assessment_type,
            "time_limit_minutes": asm.time_limit_minutes,
            "passing_score_percent": float(asm.passing_score_percent),
            "schedule_id": a.schedule_id,
            "schedule_title": a.schedule.title if a.schedule else None,
            "employee_id": a.employee_id,
            "employee_name": a.employee.full_name if a.employee else None,
            "due_date": a.due_date,
            "status": a.status,
            "attempt_count": len(attempts),
            "attempts_used": len(attempts),
            "max_attempts": asm.max_attempts,
            "best_score": best_score,
            "highest_score": best_score,
            "is_mandatory": True,
            "latest_attempt_status": latest_attempt.status if latest_attempt else None,
            "created_at": a.created_at,
        })
    return results


# ---------------------------------------------------------------------------
# Assessment Attempt Lifecycle
# ---------------------------------------------------------------------------


def _as_utc(value: datetime | str | None) -> datetime | None:
    # SQLite returns timezone-naive values for DateTime(timezone=True).
    if value is None:
        return None
    if isinstance(value, str):
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        value = datetime.fromisoformat(value)
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def start_assessment_attempt(
    db: Session,
    assessment_id: int,
    current_user: User,
    *,
    assignment_id: int | None = None,
) -> AssessmentAttempt:
    asm = db.get(Assessment, assessment_id)
    if asm is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {assessment_id} not found.",
        )
    _check_company_access(current_user, asm.company_id)

    emp_id = current_user.employee_id
    if not emp_id:
        raise HTTPException(status_code=403, detail="An assigned employee record is required to take an assessment")
    employee = db.get(Employee, emp_id)
    if not employee or employee.company_id != asm.company_id:
        raise HTTPException(status_code=403, detail="Employee is not assigned to the assessment organisation")
    if asm.assessment_uid.startswith("GAP-ASSESSMENT-"):
        if assignment_id is None:
            raise HTTPException(403, "A learning-path assessment assignment is required")
        db.execute(select(Employee.id).where(Employee.id == emp_id).with_for_update())
    if assignment_id:
        assignment = db.get(AssessmentAssignment, assignment_id)
        if not assignment or assignment.assessment_id != asm.id or assignment.employee_id != emp_id:
            raise HTTPException(status_code=403, detail="Assessment assignment does not belong to this employee")

    # Check for active in-progress attempt (prevent duplicate runs)
    active = db.execute(
        select(AssessmentAttempt).where(
            AssessmentAttempt.assessment_id == asm.id,
            AssessmentAttempt.employee_id == emp_id,
            AssessmentAttempt.status.in_(
                ("IN_PROGRESS", "UNDER_REVIEW") if asm.assessment_uid.startswith("GAP-ASSESSMENT-")
                else ("IN_PROGRESS",)
            ),
        )
    ).scalar_one_or_none()
    if active:
        # Check if expired
        now_dt = datetime.now(timezone.utc)
        if active.status == "IN_PROGRESS" and active.expires_at and now_dt > _as_utc(active.expires_at):
            active.status = "EXPIRED"
            active.passed = False
            db.commit()
            db.refresh(active)
        else:
            return active

    # Check attempt limit
    if assignment_id:
        completed_attempts = db.execute(
            select(AssessmentAttempt).where(
                AssessmentAttempt.assignment_id == assignment_id,
                AssessmentAttempt.employee_id == emp_id,
            )
        ).scalars().all()
    else:
        completed_attempts = db.execute(
            select(AssessmentAttempt).where(
                AssessmentAttempt.assessment_id == asm.id,
                AssessmentAttempt.employee_id == emp_id,
            )
        ).scalars().all()
    if len(completed_attempts) >= asm.max_attempts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum attempts ({asm.max_attempts}) reached for this assessment.",
        )

    # If assignment is provided, verify
    if assignment_id:
        assign = db.get(AssessmentAssignment, assignment_id)
        if assign and assign.schedule:
            sched = assign.schedule
            now_dt = datetime.now(timezone.utc)
            if now_dt < _as_utc(sched.start_time):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Assessment session has not started yet (Starts at {sched.start_time.isoformat()}).",
                )
            if now_dt > _as_utc(sched.end_time):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Assessment session has ended (Ended at {sched.end_time.isoformat()}).",
                )

    attempt_uid = f"ATT-{uuid.uuid4().hex[:10].upper()}"
    start_dt = datetime.now(timezone.utc)
    expires_dt = None
    if asm.time_limit_minutes > 0:
        expires_dt = start_dt + timedelta(minutes=asm.time_limit_minutes)

    attempt = AssessmentAttempt(
        attempt_uid=attempt_uid,
        company_id=asm.company_id,
        assessment_id=asm.id,
        assignment_id=assignment_id,
        employee_id=emp_id,
        attempt_number=len(completed_attempts) + 1,
        status="IN_PROGRESS",
        started_at=start_dt,
        expires_at=expires_dt,
        points_possible=float(sum(q.points for q in asm.questions)),
    )
    db.add(attempt)
    db.flush()

    try:
        from app.services.assessment_snapshot_service import freeze_assessment_snapshot
        freeze_assessment_snapshot(db, attempt)
    except Exception as e:
        logger.warning(f"Could not freeze assessment snapshot: {e}")

    if assignment_id:
        assign = db.get(AssessmentAssignment, assignment_id)
        if assign and assign.status == "assigned":
            assign.status = "in_progress"

    log_assessment_audit(
        db,
        company_id=asm.company_id,
        actor_user=current_user,
        action="attempt_started",
        resource_type="attempt",
        resource_uid=attempt_uid,
        details={"assessment_id": asm.id, "attempt_number": attempt.attempt_number},
    )

    db.commit()
    db.refresh(attempt)
    return attempt


def get_attempt_detail(
    db: Session,
    attempt_uid: str,
    current_user: User,
) -> dict[str, Any]:
    att = db.execute(
        select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == attempt_uid)
    ).scalar_one_or_none()
    if att is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment attempt {attempt_uid!r} not found.",
        )
    _check_company_access(current_user, att.company_id)
    if (
        att.assessment.assessment_uid.startswith("GAP-ASSESSMENT-")
        and current_user.employee_id != att.employee_id
        and not (_can_manage_assessments(current_user) or current_user.role == "expert")
    ):
        raise HTTPException(403, "Access denied to this skill-gap assessment")
    if current_user.role == "manager":
        employee = db.get(Employee, att.employee_id)
        if not current_user.employee_id or not employee or (employee.id != current_user.employee_id and employee.manager_id != current_user.employee_id):
            raise HTTPException(status_code=403, detail="Managers may access assigned team assessment attempts only")

    # Authorization check
    if current_user.role == "employee":
        if not current_user.employee_id or att.employee_id != current_user.employee_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: Cannot inspect another employee's assessment attempt.",
            )

    # Auto-expire if in progress and expired
    now_dt = datetime.now(timezone.utc)
    if att.status == "IN_PROGRESS" and att.expires_at and now_dt > _as_utc(att.expires_at):
        att.status = "EXPIRED"
        att.passed = False
        db.commit()
        db.refresh(att)

    asm = att.assessment
    emp = att.employee

    # Hide correct answers from student view
    is_staff = _can_manage_assessments(current_user) and current_user.role != "employee"

    questions_out = []
    for q in asm.questions:
        skill = db.get(Skill, q.skill_id) if q.skill_id else None
        norm_opts = []
        for opt in (q.options_json or []):
            if isinstance(opt, dict):
                opt_id = str(opt.get("id") or opt.get("key") or opt.get("value") or "").strip()
                norm_opts.append({"id": opt_id, "text": opt.get("text", "")})
            else:
                norm_opts.append({"id": str(opt), "text": str(opt)})
        q_data: dict[str, Any] = {
            "id": q.id,
            "question_uid": q.question_uid,
            "skill_id": q.skill_id,
            "skill_name": skill.name if skill else None,
            "question_text": q.question_text,
            "question_type": q.question_type,
            "options": norm_opts,
            "points": float(q.points),
            "sequence_order": q.sequence_order,
        }
        if is_staff or att.status in ("PASSED", "FAILED", "UNDER_REVIEW"):
            # Expose explanation only after test is completed
            q_data["explanation"] = q.explanation
        if is_staff:
            q_data["correct_answers"] = q.correct_answers_json
            q_data["rubric"] = q.rubric_json
        questions_out.append(q_data)

    return {
        "id": att.id,
        "attempt_uid": att.attempt_uid,
        "company_id": att.company_id,
        "assessment_id": att.assessment_id,
        "assessment_title": asm.title,
        "assignment_id": att.assignment_id,
        "employee_id": att.employee_id,
        "employee_name": emp.full_name if emp else None,
        "attempt_number": att.attempt_number,
        "status": att.status,
        "started_at": att.started_at,
        "expires_at": att.expires_at,
        "submitted_at": att.submitted_at,
        "score_percent": float(att.score_percent) if att.score_percent is not None else None,
        "points_earned": float(att.points_earned) if att.points_earned is not None else None,
        "points_possible": float(att.points_possible) if att.points_possible is not None else None,
        "passed": att.passed,
        "evaluator_feedback": att.evaluator_feedback,
        "evaluated_at": att.evaluated_at,
        "verified_assessment_id": att.verified_assessment_id,
        "created_at": att.created_at,
        "answers": att.answers_json or {},
        "questions": questions_out,
        "learning_path": {
            "role_id": asm.target_role_id,
            "skill_id": asm.skills[0].skill_id,
        } if asm.assessment_uid.startswith("GAP-ASSESSMENT-") and asm.target_role_id and asm.skills else None,
    }


# ---------------------------------------------------------------------------
# Submission & Evaluation Engine
# ---------------------------------------------------------------------------


def submit_assessment_attempt(
    db: Session,
    attempt_uid: str,
    payload: Any,
    current_user: User,
) -> AssessmentAttempt:
    att = db.execute(
        select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == attempt_uid)
    ).scalar_one_or_none()
    if att is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment attempt {attempt_uid!r} not found.",
        )
    if not current_user.employee_id or att.employee_id != current_user.employee_id:
        raise HTTPException(status_code=403, detail="Only the assigned employee may submit their assessment attempt")
    _check_company_access(current_user, att.company_id)
    if current_user.role == "manager":
        employee = db.get(Employee, att.employee_id)
        if not current_user.employee_id or not employee or (employee.id != current_user.employee_id and employee.manager_id != current_user.employee_id):
            raise HTTPException(status_code=403, detail="Managers may access assigned team assessment attempts only")

    if current_user.role == "employee":
        if not current_user.employee_id or att.employee_id != current_user.employee_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: You can only submit your own assessment attempt.",
            )

    if att.status != "IN_PROGRESS":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Attempt cannot be submitted because status is {att.status!r}.",
        )

    now_dt = datetime.now(timezone.utc)
    if att.expires_at and now_dt > _as_utc(att.expires_at):
        att.status = "EXPIRED"
        att.passed = False
        db.commit()
        db.refresh(att)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Assessment attempt has expired and cannot be submitted.",
        )

    asm = att.assessment
    questions = {q.id: q for q in asm.questions}

    # Store formatted answers
    answers_dict = {}
    points_earned = 0.0
    points_possible = 0.0
    has_manual_questions = False

    for item in payload.answers:
        q = questions.get(item.question_id)
        if not q:
            continue
        q_pts = float(q.points)
        points_possible += q_pts

        ans = item.answer
        answers_dict[str(q.id)] = {"answer": ans, "awarded_points": 0.0}

        if q.question_type in ("multiple_choice", "single_choice", "true_false"):
            # Auto-grade objective questions
            correct = q.correct_answers_json or []
            is_correct = False
            if isinstance(ans, list):
                # Normalized set comparison
                s_ans = {str(x).strip().lower() for x in ans}
                s_cor = {str(x).strip().lower() for x in correct}
                is_correct = (s_ans == s_cor)
            else:
                s_ans = str(ans).strip().lower()
                s_cor = [str(x).strip().lower() for x in correct]
                is_correct = (s_ans in s_cor)

            if is_correct:
                points_earned += q_pts
                answers_dict[str(q.id)]["awarded_points"] = q_pts
                answers_dict[str(q.id)]["correct"] = True
            else:
                answers_dict[str(q.id)]["correct"] = False
        else:
            has_manual_questions = True

    # Account for questions left unanswered
    for q in asm.questions:
        if str(q.id) not in answers_dict:
            points_possible += float(q.points)
            answers_dict[str(q.id)] = {"answer": None, "awarded_points": 0.0, "correct": False}
            if q.question_type not in ("multiple_choice", "single_choice", "true_false"):
                has_manual_questions = True

    att.answers_json = answers_dict
    att.submitted_at = now_dt
    att.points_earned = points_earned
    att.points_possible = points_possible

    if points_possible > 0:
        att.score_percent = (points_earned / points_possible) * 100.0
    else:
        att.score_percent = 0.0

    # Decision on status
    if has_manual_questions or asm.requires_manager_review:
        att.status = "UNDER_REVIEW"
        att.passed = None
    else:
        is_pass = (float(att.score_percent) >= float(asm.passing_score_percent))
        att.passed = is_pass
        att.status = "PASSED" if is_pass else "FAILED"

        # If passed auto-grading, apply verified proficiency progression
        if is_pass and asm.is_auto_graded:
            _apply_verified_proficiency(
                db,
                att,
                assessor_user=current_user,
                provenance="Validated",
            )

    # Record learning activity to feed streaks
    duration_min = 15
    if att.started_at and att.submitted_at:
        st_utc = _as_utc(att.started_at)
        sub_utc = _as_utc(att.submitted_at)
        if st_utc and sub_utc:
            duration_min = max(15, int((sub_utc - st_utc).total_seconds() / 60))

    record_learning_activity(
        db,
        employee_id=att.employee_id,
        activity_type="assessment_completed",
        minutes_spent=duration_min,
        metadata_json={
            "assessment_id": asm.id,
            "attempt_uid": att.attempt_uid,
            "status": att.status,
            "score": float(att.score_percent) if att.score_percent is not None else 0.0,
        },
    )

    if att.assignment_id:
        assign = db.get(AssessmentAssignment, att.assignment_id)
        if assign:
            assign.status = "completed" if att.passed else "in_progress"

    log_assessment_audit(
        db,
        company_id=att.company_id,
        actor_user=current_user,
        action="attempt_submitted",
        resource_type="attempt",
        resource_uid=att.attempt_uid,
        details={
            "score": float(att.score_percent) if att.score_percent is not None else None,
            "status": att.status,
        },
    )

    db.commit()
    db.refresh(att)
    return att


def evaluate_assessment_attempt(
    db: Session,
    attempt_uid: str,
    payload: Any,
    current_user: User,
) -> AssessmentAttempt:
    if not _can_manage_assessments(current_user) and current_user.role != "expert":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: Only managers and administrators can evaluate assessments.",
        )

    att = db.execute(
        select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == attempt_uid).with_for_update()
    ).scalar_one_or_none()
    if att is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment attempt {attempt_uid!r} not found.",
        )
    _check_company_access(current_user, att.company_id)
    if current_user.role == "manager":
        employee = db.get(Employee, att.employee_id)
        if not current_user.employee_id or not employee or (employee.id != current_user.employee_id and employee.manager_id != current_user.employee_id):
            raise HTTPException(status_code=403, detail="Managers may access assigned team assessment attempts only")

    asm = att.assessment
    gap_assessment = asm.assessment_uid.startswith("GAP-ASSESSMENT-")
    if current_user.role == "expert" and not gap_assessment:
        raise HTTPException(403, "Skill Champions may review skill-gap assessments")
    if gap_assessment:
        if current_user.employee_id == att.employee_id:
            raise HTTPException(403, "An independent reviewer is required")
        if att.status != "UNDER_REVIEW":
            raise HTTPException(409, "This assessment is not awaiting review")
        for question in asm.questions:
            score = payload.question_scores.get(str(question.id), 0)
            if not isfinite(score) or not 0 <= score <= float(question.points):
                raise HTTPException(422, "Score must be within the question points")
    answers = att.answers_json or {}

    # Apply manual scores
    total_earned = 0.0
    for q in asm.questions:
        qid_str = str(q.id)
        if qid_str in payload.question_scores:
            awarded = float(payload.question_scores[qid_str])
            if qid_str in answers:
                answers[qid_str]["awarded_points"] = awarded
            else:
                answers[qid_str] = {"awarded_points": awarded}
            total_earned += awarded
        elif qid_str in answers and "awarded_points" in answers[qid_str]:
            total_earned += float(answers[qid_str]["awarded_points"])

    att.answers_json = answers
    att.points_earned = total_earned
    pts_possible = float(att.points_possible) if att.points_possible else sum(float(q.points) for q in asm.questions)
    att.points_possible = pts_possible

    if pts_possible > 0:
        att.score_percent = (total_earned / pts_possible) * 100.0
    else:
        att.score_percent = 0.0

    is_pass = (float(att.score_percent) >= float(asm.passing_score_percent))
    validation_declined = gap_assessment and not payload.mark_verified
    att.passed = is_pass and not validation_declined
    att.status = "PASSED" if att.passed else "FAILED"
    att.evaluator_user_id = current_user.id
    att.evaluator_feedback = payload.feedback.strip() if payload.feedback else None
    if validation_declined:
        att.evaluator_feedback = f"Validation declined. {att.evaluator_feedback or ''}".rstrip()
    att.evaluated_at = datetime.now(timezone.utc)

    # If passed and marked verified, record verified EmployeeSkillAssessment
    if is_pass and payload.mark_verified:
        _apply_verified_proficiency(
            db,
            att,
            assessor_user=current_user,
            provenance="Manager assessed",
        )

    if att.assignment_id:
        assign = db.get(AssessmentAssignment, att.assignment_id)
        if assign and att.status == "PASSED":
            assign.status = "completed"

    log_assessment_audit(
        db,
        company_id=att.company_id,
        actor_user=current_user,
        action="attempt_evaluated",
        resource_type="attempt",
        resource_uid=att.attempt_uid,
        details={
            "evaluator_id": current_user.id,
            "score": float(att.score_percent),
            "status": att.status,
            "passed": att.passed,
            "validation_declined": validation_declined,
        },
    )

    db.commit()
    db.refresh(att)
    return att


# ---------------------------------------------------------------------------
# Official Verified Competency Application
# ---------------------------------------------------------------------------


def _apply_verified_proficiency(
    db: Session,
    attempt: AssessmentAttempt,
    *,
    assessor_user: User | None = None,
    provenance: str = "Manager assessed",
) -> None:
    """Updates official verified EmployeeSkillAssessment records for skills linked to the assessment.
    Crucial Rule: NEVER degrades or overwrites verified proficiency using lower or unverified results!
    """
    asm = attempt.assessment
    emp = attempt.employee

    for sk_link in asm.skills:
        skill_id = sk_link.skill_id
        target_lvl = sk_link.target_level

        # Inspect current verified level
        records = db.scalars(
            select(EmployeeSkillAssessment).where(
                EmployeeSkillAssessment.employee_id == emp.id,
                EmployeeSkillAssessment.skill_id == skill_id,
                EmployeeSkillAssessment.company_id == emp.company_id,
                EmployeeSkillAssessment.provenance.in_(("Validated", "Manager assessed")),
            )
        )
        current_verified = latest_verified_by_skill(records, company_id=emp.company_id).get(skill_id)

        # If current verified level is already >= target_lvl, DO NOT overwrite!
        if current_verified and current_verified.assessed_level >= target_lvl:
            if not attempt.verified_assessment_id:
                attempt.verified_assessment_id = current_verified.id
            continue

        # Create new official assessment record
        evidence_str = (
            f"Formal Assessment '{asm.title}' passed with score {float(attempt.score_percent):.1f}%. "
            f"Attempt UID: {attempt.attempt_uid}."
        )
        if attempt.evaluator_feedback:
            evidence_str += f" Evaluator Feedback: {attempt.evaluator_feedback}"

        source_key = f"ATTEMPT-{attempt.attempt_uid}-{skill_id}"
        verified_record = EmployeeSkillAssessment(
            assessment_uid=f"ASM-{uuid.uuid4().hex[:12].upper()}",
            company_id=emp.company_id,
            employee_id=emp.id,
            skill_id=skill_id,
            assessed_level=target_lvl,
            provenance=provenance,
            assessed_on=datetime.now(timezone.utc).date(),
            assessor_id=str(assessor_user.id) if assessor_user else None,
            assessor_name=assessor_user.email if assessor_user else "Assessment Engine",
            evidence=evidence_str,
            source_system="assessment_management_engine",
            source_key=source_key,
            is_synthetic_demo=False,
        )
        db.add(verified_record)
        db.flush()

        attempt.verified_assessment_id = verified_record.id

        log_assessment_audit(
            db,
            company_id=emp.company_id,
            actor_user=assessor_user,
            action="verified_proficiency_updated",
            resource_type="skill",
            resource_uid=skill_id,
            details={
                "employee_id": emp.id,
                "assessed_level": target_lvl,
                "provenance": provenance,
                "assessment_id": asm.id,
            },
        )


def list_pending_evaluations(
    db: Session,
    current_user: User,
) -> list[dict[str, Any]]:
    """Returns assessment attempts in 'UNDER_REVIEW' for the manager's direct reports or company."""
    if not _can_manage_assessments(current_user) and current_user.role != "expert":
        raise HTTPException(status_code=403, detail="Assessment management permission required")
    query = select(AssessmentAttempt).where(AssessmentAttempt.status == "UNDER_REVIEW")
    if current_user.role == "expert":
        query = query.join(Assessment).where(Assessment.assessment_uid.startswith("GAP-ASSESSMENT-"))

    if current_user.role not in ("super_admin", "platform_admin"):
        query = query.where(AssessmentAttempt.company_id == current_user.company_id)

    if current_user.role == "manager":
        if not current_user.employee_id:
            raise HTTPException(status_code=403, detail="Assigned manager employee record required")
        # Filter to direct reports
        direct_emp_ids = db.execute(
            select(Employee.id).where(Employee.manager_id == current_user.employee_id)
        ).scalars().all()
        query = query.where(AssessmentAttempt.employee_id.in_(direct_emp_ids))

    attempts = db.execute(query.order_by(desc(AssessmentAttempt.submitted_at))).scalars().all()
    results = []
    for att in attempts:
        results.append({
            "id": att.id,
            "attempt_uid": att.attempt_uid,
            "company_id": att.company_id,
            "assessment_id": att.assessment_id,
            "assessment_title": att.assessment.title,
            "employee_id": att.employee_id,
            "employee_name": att.employee.full_name if att.employee else None,
            "attempt_number": att.attempt_number,
            "status": att.status,
            "submitted_at": att.submitted_at,
            "points_earned": float(att.points_earned) if att.points_earned else 0.0,
            "points_possible": float(att.points_possible) if att.points_possible else 0.0,
            "score_percent": float(att.score_percent) if att.score_percent else 0.0,
        })
    return results
