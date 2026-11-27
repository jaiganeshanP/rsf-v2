"""Historical Assessment Snapshot Service (Capability 7)

Preserves immutable assessment definitions, rubrics, questions, and weights
at attempt start, isolating historical grading from future taxonomy evolution.
"""
from __future__ import annotations

import uuid
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    Assessment,
    AssessmentAttempt,
    AssessmentQuestion,
    AssessmentSnapshot,
    User,
)


def freeze_assessment_snapshot(
    db: Session,
    attempt: AssessmentAttempt,
) -> AssessmentSnapshot:
    """Freeze assessment metadata, rubric, questions, and weights into an immutable snapshot."""
    if attempt.snapshot_id:
        existing = db.get(AssessmentSnapshot, attempt.snapshot_id)
        if existing:
            return existing

    assessment = db.get(Assessment, attempt.assessment_id)
    if not assessment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assessment {attempt.assessment_id} not found",
        )

    # Fetch questions and weights
    questions = db.execute(
        select(AssessmentQuestion)
        .where(AssessmentQuestion.assessment_id == assessment.id)
        .order_by(AssessmentQuestion.sequence_order)
    ).scalars().all()

    frozen_questions = [
        {
            "id": q.id,
            "question_text": q.question_text,
            "question_type": q.question_type,
            "sequence_order": q.sequence_order,
            "points": float(q.points) if q.points is not None else 1.0,
            "options": q.options_json if hasattr(q, "options_json") else None,
            "rubric_json": q.rubric_json if hasattr(q, "rubric_json") else None,
        }
        for q in questions
    ]

    snapshot_uid = f"SNAP-{uuid.uuid4().hex[:12].upper()}"
    snapshot = AssessmentSnapshot(
        snapshot_uid=snapshot_uid,
        assessment_id=assessment.id,
        title=assessment.title,
        passing_score_percent=float(assessment.passing_score_percent) if assessment.passing_score_percent else 70.0,
        rubric_json={
            "assessment_uid": assessment.assessment_uid,
            "skill_id": assessment.skill_id if hasattr(assessment, "skill_id") else None,
            "target_level": assessment.target_level if hasattr(assessment, "target_level") else None,
            "duration_minutes": assessment.duration_minutes if hasattr(assessment, "duration_minutes") else 60,
        },
        questions_json=frozen_questions,
    )
    db.add(snapshot)
    db.flush()

    attempt.snapshot_id = snapshot.id
    db.commit()
    db.refresh(snapshot)
    return snapshot


def get_attempt_snapshot(
    db: Session,
    attempt_uid: str,
    user: User | None = None,
) -> dict[str, Any]:
    """Retrieve frozen historical snapshot for an assessment attempt."""
    attempt = db.execute(
        select(AssessmentAttempt).where(AssessmentAttempt.attempt_uid == attempt_uid)
    ).scalar_one_or_none()

    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Attempt {attempt_uid} not found",
        )

    # If attempt lacks snapshot, freeze one now to preserve current state retroactively
    if not attempt.snapshot_id:
        snapshot = freeze_assessment_snapshot(db, attempt)
    else:
        snapshot = db.get(AssessmentSnapshot, attempt.snapshot_id)

    if not snapshot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Historical snapshot not found for this attempt",
        )

    return {
        "attempt_uid": attempt.attempt_uid,
        "snapshot_uid": snapshot.snapshot_uid,
        "assessment_id": snapshot.assessment_id,
        "title": snapshot.title,
        "passing_score_percent": snapshot.passing_score_percent,
        "rubric": snapshot.rubric_json,
        "questions": snapshot.questions_json,
        "score_percent": float(attempt.score_percent) if attempt.score_percent is not None else None,
        "passed": attempt.passed,
        "created_at": snapshot.created_at.isoformat(),
        "is_frozen": True,
    }
