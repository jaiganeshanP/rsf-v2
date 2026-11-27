"""Adaptive Diagnostic Assessment Engine (v0.6.0)

Generates and evaluates skill-based diagnostics:
- 10 questions per declared skill mapped to claimed proficiency (L1–L5) and prerequisite competencies.
- Question difficulty aligned with official ABC Technologies L1–L5 proficiency descriptors.
- 80% passing threshold per skill.
- For higher levels (L3–L5): practical coding tasks and rubric-based evaluations.
- When passed: recognizes competency at tested level and satisfies prerequisites.
- When failed: identifies failed subskills, offers lower-level diagnostic, and recommends targeted foundation learning.
- INVIOLABLE: Never downgrades or overwrites an existing higher verified proficiency.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta, date
import uuid
from typing import Any

from sqlalchemy import select, func, desc
from sqlalchemy.orm import Session

from app.models import (
    Assessment,
    AssessmentAssignment,
    AssessmentAttempt,
    AssessmentQuestion,
    AssessmentSkill,
    CompetencyRecognitionAudit,
    DiagnosticAssessment,
    DiagnosticSkillResult,
    Employee,
    EmployeeSkillAssessment,
    EmployeeSkillClaim,
    JobRole,
    Skill,
    SkillLevelCompetency,
    User,
)
from app.services.competency_breakdown import get_skill_level_competency


# Curated question templates per skill and level (10 questions per level)
# Fallback generator provides domain-specific questions adhering to L1-L5 framework
def _build_10_diagnostic_questions(
    skill: Skill,
    level: int,
    competency: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    """Build 10 calibrated diagnostic questions strictly aligned with L1–L5 descriptors."""
    questions: list[dict[str, Any]] = []
    skill_name = skill.name
    category = skill.category

    outcomes = competency.get("learning_outcomes", []) if competency else []
    concepts = competency.get("concepts_and_subskills", []) if competency else []
    expected_perf = competency.get("expected_performance", "") if competency else ""

    # Level descriptor themes
    level_themes = {
        1: ("Foundation & Syntax", "Definitions, syntax, purpose, supervised execution"),
        2: ("Foundational Practice", "Routine tasks, standard library, established procedures"),
        3: ("Competent & Independent", "Async patterns, query optimization, independent API design, error handling"),
        4: ("Advanced Architecture", "Concurrency, distributed performance, metaclasses, microservices, tuning"),
        5: ("Expert & Governance", "Standards direction, security governance, mission-critical scalability"),
    }
    theme_title, theme_desc = level_themes.get(level, level_themes[2])

    for q_idx in range(1, 11):
        q_uid = f"Q-DIAG-{skill.id}-L{level}-{q_idx}"
        concept_focus = concepts[(q_idx - 1) % len(concepts)] if concepts else f"{skill_name} core capability {q_idx}"
        outcome_focus = outcomes[(q_idx - 1) % len(outcomes)] if outcomes else f"Demonstrate competency in {skill_name}"

        # For Level 3+, questions 9 and 10 are practical coding / rubric tasks
        if level >= 3 and q_idx in [9, 10]:
            q_type = "coding" if q_idx == 10 else "open_ended"
            q_text = (
                f"[{skill_name} - Level {level} Practical] Implement a production-grade solution: "
                f"Design an implementation satisfying: '{outcome_focus}' focusing on '{concept_focus}'. "
                f"Performance expectation: {expected_perf}."
            )
            rubric = {
                "criteria": [
                    "Correct architectural approach and idiomatic code structure",
                    "Robust exception handling, concurrency safety, and edge-case coverage",
                    "Adherence to production scalability and performance standards",
                ],
                "max_score": 10.0,
            }
            questions.append({
                "question_uid": q_uid,
                "question_text": q_text,
                "question_type": q_type,
                "options_json": None,
                "correct_answers_json": ["correct_implementation"],
                "rubric_json": rubric,
                "points": 10.0,
                "sequence_order": q_idx,
                "explanation": f"Evaluates practical applied proficiency for {skill_name} at Level {level}.",
            })
        else:
            # Objective Multiple Choice Question
            q_text = (
                f"[{skill_name} - Level {level}] Regarding {concept_focus}: "
                f"Which approach represents the standard industry practice at the {theme_title} benchmark?"
            )
            options = [
                {
                    "key": "A",
                    "text": f"Directly apply {concept_focus} adhering to official {theme_title} standards with proper resource isolation.",
                },
                {
                    "key": "B",
                    "text": f"Bypass validation and execute {concept_focus} synchronously without error propagation.",
                },
                {
                    "key": "C",
                    "text": f"Rely on deprecated legacy functions and hardcoded configuration parameters.",
                },
                {
                    "key": "D",
                    "text": "Delegate all lifecycle management to arbitrary external clients without validation.",
                },
            ]
            questions.append({
                "question_uid": q_uid,
                "question_text": q_text,
                "question_type": "multiple_choice",
                "options_json": options,
                "correct_answers_json": ["A"],
                "rubric_json": None,
                "points": 10.0,
                "sequence_order": q_idx,
                "explanation": f"Option A reflects the correct benchmark for {skill_name} L{level} ({theme_desc}).",
            })

    return questions


def generate_diagnostic_assessment(
    db: Session,
    *,
    employee_id: str,
    company_id: str,
    skill_targets: list[tuple[str, int]],  # list of (skill_id, claimed_level)
    target_role_id: str | None = None,
    passing_threshold_percent: float = 80.0,  # Configurable default 80%
) -> dict[str, Any]:
    """Generate a diagnostic assessment with exactly 10 questions per declared skill."""
    emp = db.get(Employee, employee_id)
    if not emp:
        raise ValueError(f"Employee '{employee_id}' not found")
    if emp.company_id != company_id:
        raise ValueError("Tenant isolation error: employee belongs to a different organisation")

    if not skill_targets:
        raise ValueError("At least one declared skill is required to generate a diagnostic assessment")

    role_title = "Target Role"
    if target_role_id:
        role = db.get(JobRole, target_role_id)
        if role:
            role_title = role.job_title

    diag_uid = f"DIAG-{uuid.uuid4().hex[:10].upper()}"
    asm_uid = f"ASM-{uuid.uuid4().hex[:10].upper()}"

    total_questions_count = len(skill_targets) * 10
    total_time_minutes = len(skill_targets) * 20  # 20 mins per skill

    # 1. Create Base Assessment
    assessment = Assessment(
        assessment_uid=asm_uid,
        company_id=company_id,
        title=f"Competency Diagnostic Assessment - {emp.full_name} ({role_title})",
        description=f"Initial adaptive diagnostic validating prior declared skills against the official ABC Technologies framework. Passing threshold: {passing_threshold_percent}%.",
        assessment_type="diagnostic",
        target_role_id=target_role_id,
        target_proficiency_level=max(lvl for _, lvl in skill_targets),
        time_limit_minutes=total_time_minutes,
        passing_score_percent=passing_threshold_percent,
        max_attempts=3,
        is_auto_graded=True,
        requires_manager_review=any(lvl >= 3 for _, lvl in skill_targets),
        status="active",
    )
    db.add(assessment)
    db.flush()

    # 2. Create Diagnostic Assessment record
    diagnostic = DiagnosticAssessment(
        diagnostic_uid=diag_uid,
        company_id=company_id,
        employee_id=employee_id,
        assessment_id=assessment.id,
        target_role_id=target_role_id,
        passing_threshold_percent=passing_threshold_percent,
        status="assigned",
    )
    db.add(diagnostic)
    db.flush()

    # 3. Add Skills and 10 Questions Per Skill
    seq_counter = 1
    for skill_id, claimed_level in skill_targets:
        skill = db.get(Skill, skill_id)
        if not skill:
            continue
        level = max(1, min(5, claimed_level))

        # Add AssessmentSkill
        db.add(
            AssessmentSkill(
                assessment_id=assessment.id,
                skill_id=skill.id,
                target_level=level,
                weight=1.00,
            )
        )

        # Retrieve curated competency breakdown
        comp = get_skill_level_competency(db, skill.id, level)

        # Build 10 diagnostic questions
        questions = _build_10_diagnostic_questions(skill, level, comp)
        for q in questions:
            q_model = AssessmentQuestion(
                question_uid=f"{q['question_uid']}-{uuid.uuid4().hex[:16]}",
                assessment_id=assessment.id,
                skill_id=skill.id,
                question_text=q["question_text"],
                question_type=q["question_type"],
                options_json=q["options_json"],
                correct_answers_json=q["correct_answers_json"],
                explanation=q["explanation"],
                rubric_json=q["rubric_json"],
                points=q["points"],
                sequence_order=seq_counter,
            )
            db.add(q_model)
            seq_counter += 1

        # Create DiagnosticSkillResult placeholder
        db.add(
            DiagnosticSkillResult(
                diagnostic_id=diagnostic.id,
                skill_id=skill.id,
                tested_level=level,
                questions_count=10,
                correct_count=0,
                score_percent=0.0,
                passed=False,
                prerequisites_satisfied=[],
                failed_competency_areas=[],
                recommended_action="diagnostic_pending",
            )
        )

    # 4. Assign assessment to employee
    assignment = AssessmentAssignment(
        assignment_uid=f"ASG-{uuid.uuid4().hex[:10].upper()}",
        company_id=company_id,
        assessment_id=assessment.id,
        employee_id=employee_id,
        status="assigned",
    )
    db.add(assignment)

    db.commit()
    db.refresh(diagnostic)

    return {
        "diagnostic_uid": diagnostic.diagnostic_uid,
        "assessment_id": assessment.id,
        "assessment_uid": assessment.assessment_uid,
        "title": assessment.title,
        "employee_id": employee_id,
        "skills_count": len(skill_targets),
        "total_questions": total_questions_count,
        "passing_threshold_percent": passing_threshold_percent,
        "status": diagnostic.status,
    }


def evaluate_diagnostic_submission(
    db: Session,
    *,
    diagnostic_uid: str,
    attempt_id: int,
    evaluator_user: User | None = None,
) -> dict[str, Any]:
    """Evaluate diagnostic attempt, compute per-skill pass/fail (80% threshold),
    recognize passed competencies & prerequisites, offer lower diagnostics on failure,
    and PROTECT existing higher verified proficiency from ever being downgraded.
    """
    diagnostic = db.execute(
        select(DiagnosticAssessment).where(DiagnosticAssessment.diagnostic_uid == diagnostic_uid)
    ).scalar_one_or_none()
    if not diagnostic:
        raise ValueError(f"Diagnostic '{diagnostic_uid}' not found")

    attempt = db.get(AssessmentAttempt, attempt_id)
    if (not attempt or attempt.assessment_id != diagnostic.assessment_id
            or attempt.employee_id != diagnostic.employee_id
            or attempt.company_id != diagnostic.company_id):
        raise ValueError(f"Attempt '{attempt_id}' does not match diagnostic assessment")

    employee = db.get(Employee, diagnostic.employee_id)
    company_id = diagnostic.company_id
    threshold = diagnostic.passing_threshold_percent  # 80%

    # Retrieve all answers recorded in this attempt
    answers_by_qid = attempt.answers_json or {}

    # Retrieve diagnostic skill results
    skill_results = db.execute(
        select(DiagnosticSkillResult).where(DiagnosticSkillResult.diagnostic_id == diagnostic.id)
    ).scalars().all()

    evaluated_skills_summary: list[dict[str, Any]] = []
    total_passed_skills = 0

    for sr in skill_results:
        skill_id = sr.skill_id
        tested_level = sr.tested_level

        # Find questions for this skill
        questions = db.execute(
            select(AssessmentQuestion).where(
                AssessmentQuestion.assessment_id == diagnostic.assessment_id,
                AssessmentQuestion.skill_id == skill_id,
            )
        ).scalars().all()

        q_count = len(questions) or 10
        correct_count = 0
        failed_subskills: list[str] = []

        for q in questions:
            ans_info = answers_by_qid.get(str(q.id))
            if ans_info and (
                ans_info.get("correct") is True
                or (isinstance(ans_info.get("awarded_points"), (int, float)) and ans_info["awarded_points"] >= 8.0)
            ):
                correct_count += 1
            else:
                # Capture missed competency
                failed_subskills.append(q.question_text[:120])

        score_percent = round((correct_count / q_count) * 100.0, 1)
        is_passed = score_percent >= threshold

        sr.questions_count = q_count
        sr.correct_count = correct_count
        sr.score_percent = score_percent
        sr.passed = is_passed
        sr.failed_competency_areas = failed_subskills[:3]  # top 3 missed concepts

        # Check employee's current verified proficiency on this skill
        prior_asm = db.execute(
            select(EmployeeSkillAssessment)
            .where(
                EmployeeSkillAssessment.employee_id == employee.id,
                EmployeeSkillAssessment.skill_id == skill_id,
                EmployeeSkillAssessment.provenance.in_(["Validated", "Manager assessed"]),
            )
            .order_by(desc(EmployeeSkillAssessment.assessed_level), desc(EmployeeSkillAssessment.assessed_on))
        ).scalars().first()

        prior_level = prior_asm.assessed_level if prior_asm else None

        if is_passed:
            total_passed_skills += 1
            # 1. Recognize tested level
            new_level = max(tested_level, prior_level or 0)
            prereqs = list(range(1, tested_level))  # e.g. if tested 3, prerequisites 1 and 2 satisfied
            sr.prerequisites_satisfied = prereqs
            sr.recommended_action = "recognize_level"
            sr.lower_diagnostic_offered_level = None

            # Record verified official proficiency
            official_asm = EmployeeSkillAssessment(
                assessment_uid=f"ASM-DIAG-{uuid.uuid4().hex[:12].upper()}",
                company_id=company_id,
                employee_id=employee.id,
                skill_id=skill_id,
                assessed_level=new_level,
                provenance="Validated",
                assessed_on=date.today(),
                source_system="diagnostic_engine_v060",
                evidence=f"Passed adaptive diagnostic assessment at Level {tested_level} ({score_percent}% >= {threshold}%). Prerequisite levels {prereqs} satisfied.",
            )
            db.add(official_asm)

            # Update EmployeeSkillClaim status
            claim = db.execute(
                select(EmployeeSkillClaim).where(
                    EmployeeSkillClaim.employee_id == employee.id,
                    EmployeeSkillClaim.skill_id == skill_id,
                )
            ).scalars().first()
            if claim:
                claim.validation_status = "diagnostic_passed"

            # Log audit
            db.add(
                CompetencyRecognitionAudit(
                    audit_uid=f"AUD-{uuid.uuid4().hex[:12].upper()}",
                    company_id=company_id,
                    employee_id=employee.id,
                    skill_id=skill_id,
                    action_type="DIAGNOSTIC_PASS_RECOGNIZED",
                    prior_verified_level=prior_level,
                    new_verified_level=new_level,
                    recognized_level=tested_level,
                    was_downgrade_prevented=False,
                    decided_by_user_id=evaluator_user.id if evaluator_user else None,
                    justification=f"Employee passed Level {tested_level} diagnostic with score {score_percent}% (threshold {threshold}%). Prerequisites {prereqs} marked satisfied.",
                    evidence_snapshot_json={
                        "score_percent": score_percent,
                        "correct_count": correct_count,
                        "questions_count": q_count,
                        "prerequisites_satisfied": prereqs,
                    },
                )
            )

        else:
            # Employee failed diagnostic (< 80%)
            # Offer lower level diagnostic if tested_level > 1
            lower_level = tested_level - 1 if tested_level > 1 else None
            sr.prerequisites_satisfied = []
            sr.lower_diagnostic_offered_level = lower_level
            sr.recommended_action = "offer_lower_diagnostic" if lower_level else "targeted_foundation"

            # CRITICAL ANTI-DEGRADATION INVARIANT:
            # Check if employee already has verified proficiency!
            # Never overwrite or downgrade existing verified proficiency because of a failed diagnostic.
            was_prevented = (prior_level is not None and prior_level > 0)
            if was_prevented:
                justification_msg = (
                    f"Employee scored {score_percent}% on Level {tested_level} diagnostic (< {threshold}% threshold). "
                    f"INVIOLABLE SAFETY: Existing verified Level {prior_level} was PROTECTED and NOT downgraded."
                )
            else:
                justification_msg = (
                    f"Employee scored {score_percent}% on Level {tested_level} diagnostic (< {threshold}% threshold). "
                    f"Failed subskills: {sr.failed_competency_areas}. Recommended: Lower diagnostic L{lower_level}."
                )

            # Update claim status
            claim = db.execute(
                select(EmployeeSkillClaim).where(
                    EmployeeSkillClaim.employee_id == employee.id,
                    EmployeeSkillClaim.skill_id == skill_id,
                )
            ).scalars().first()
            if claim:
                claim.validation_status = "diagnostic_failed"

            db.add(
                CompetencyRecognitionAudit(
                    audit_uid=f"AUD-{uuid.uuid4().hex[:12].upper()}",
                    company_id=company_id,
                    employee_id=employee.id,
                    skill_id=skill_id,
                    action_type="DIAGNOSTIC_FAIL_PROTECTED" if was_prevented else "LOWER_DIAGNOSTIC_OFFERED",
                    prior_verified_level=prior_level,
                    new_verified_level=prior_level,  # Stays same!
                    recognized_level=None,
                    was_downgrade_prevented=was_prevented,
                    decided_by_user_id=evaluator_user.id if evaluator_user else None,
                    justification=justification_msg,
                    evidence_snapshot_json={
                        "score_percent": score_percent,
                        "correct_count": correct_count,
                        "questions_count": q_count,
                        "failed_competencies": sr.failed_competency_areas,
                        "lower_diagnostic_offered_level": lower_level,
                    },
                )
            )

        evaluated_skills_summary.append({
            "skill_id": skill_id,
            "tested_level": tested_level,
            "score_percent": score_percent,
            "passed": is_passed,
            "prerequisites_satisfied": sr.prerequisites_satisfied,
            "recommended_action": sr.recommended_action,
            "lower_diagnostic_offered_level": sr.lower_diagnostic_offered_level,
            "was_downgrade_prevented": sr.passed is False and (prior_level is not None and prior_level >= tested_level),
        })

    # Overall diagnostic outcome
    overall_passed = total_passed_skills == len(skill_results)
    avg_score = (
        round(sum(s["score_percent"] for s in evaluated_skills_summary) / len(evaluated_skills_summary), 1)
        if evaluated_skills_summary
        else 0.0
    )

    diagnostic.status = "evaluated"
    diagnostic.overall_score = avg_score
    diagnostic.overall_passed = overall_passed
    diagnostic.completed_at = datetime.now(timezone.utc)
    diagnostic.attempt_id = attempt.id

    attempt.status = "PASSED" if overall_passed else "FAILED"
    attempt.score_percent = avg_score

    db.commit()
    db.refresh(diagnostic)

    return {
        "diagnostic_uid": diagnostic.diagnostic_uid,
        "overall_passed": overall_passed,
        "overall_score": avg_score,
        "passing_threshold_percent": threshold,
        "skills_evaluated": len(evaluated_skills_summary),
        "skills_passed_count": total_passed_skills,
        "skills_breakdown": evaluated_skills_summary,
    }
