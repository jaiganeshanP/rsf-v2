"""Resolve role gaps against persisted learning and formal assessment records."""
import re

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

from app.config import get_settings
from app.models import (
    Assessment, AssessmentAssignment, AssessmentAttempt, AssessmentQuestion,
    AssessmentSkill, Employee, LearningPlan, LearningResource, PixelEducationalReel, SkillLevelCompetency,
    SkillRelationship,
)
from app.services.learning_engine import generate_learning_roadmap
from app.services.org_portal import get_employee_role_gaps
from app.services.progression import build_milestones

ACTIONABLE = {"below_requirement", "not_assessed", "upgrade_needed"}
COURSE_LEVEL = {"beginner": 1, "intermediate": 3, "advanced": 4, "expert": 4}
CURATED_RESOURCES = {
    "S045": (
        (1, "L1 · SAS Programming 1: Essentials", "https://learn.sas.com/course/view.php?id=118"),
        (1, "L1 · Watch Get Started Using SAS Enterprise Guide", "https://video.sas.com/detail/video/4414780854001/get-started-using-sas-enterprise-guide"),
        (2, "L2 · SAS Programming 2: Data Manipulation Techniques", "https://learn.sas.com/course/view.php?id=235"),
        (2, "L2 · Watch Use the Query Builder", "https://video.sas.com/detail/video/6301114393001/use-the-query-builder"),
    ),
}


def _match_reel(skill_name, reels):
    name = skill_name.casefold().strip()
    short_name = re.sub(r"\s*\([^)]*\)\s*$", "", skill_name).strip().casefold()
    aliases = {name}
    if len(short_name) >= 3 and short_name != skill_name.casefold():
        aliases.add(short_name)
    description_pattern = re.compile(
        r"(?<!\w)(?:" + "|".join(re.escape(alias) for alias in sorted(aliases) if len(alias) >= 3) + r")(?!\w)"
    )
    for reel in reels:
        category = reel.category.casefold().strip()
        if category == name:
            return reel
    return next((reel for reel in reels if len(name) >= 3 and description_pattern.search(
        (reel.description or "").casefold()
    )), None)


def _mandatory(gap):
    return (
        (gap["importance"] or "").lower() in {"mandatory", "high"}
        or (gap["requirement_type"] or "").lower() in {"mandatory", "foundational"}
    )


def gap_path(db, employee_id, role_id, *, create=False, **scope):
    # Serialize creation across requests and workers without holding a lock on reads.
    if create:
        db.execute(select(Employee.id).where(Employee.id == employee_id).with_for_update())
    gaps = get_employee_role_gaps(db, employee_id, role_id, **scope)
    employee = db.get(Employee, employee_id)
    if gaps["role"]["company_id"] != employee.company_id:
        raise HTTPException(403, "Target role belongs to a different organisation")
    actionable = [gap for gap in gaps["items"] if gap["status"] in ACTIONABLE]
    required = {(gap["skill_id"], gap["required_level"]) for gap in actionable}
    plans = db.scalars(select(LearningPlan).where(
        LearningPlan.employee_id == employee_id,
        LearningPlan.company_id == employee.company_id,
        LearningPlan.target_role_id == role_id,
    ).options(selectinload(LearningPlan.items)).order_by(
        LearningPlan.is_active_primary.desc(), LearningPlan.id.desc(),
    )).all()
    plan = next((candidate for candidate in plans if required <= {
        (item.skill_id, item.target_level) for item in candidate.items
        if item.status != "skipped"
    }), None) if required else None
    if create and required and plan is None:
        generated = generate_learning_roadmap(
            db, employee_id, role_id, gap_data=gaps, preserve_primary=True, **scope,
        )
        plan = db.get(LearningPlan, generated["id"])

    items = {item.skill_id: item for item in plan.items} if plan else {}
    assessment_attempts = {}
    if items:
        for uid, attempt in db.execute(
            select(Assessment.assessment_uid, AssessmentAttempt)
            .join(AssessmentAttempt, AssessmentAttempt.assessment_id == Assessment.id)
            .where(
                Assessment.assessment_uid.in_(f"GAP-ASSESSMENT-{item.id}" for item in items.values()),
                AssessmentAttempt.employee_id == employee_id,
            ).order_by(AssessmentAttempt.id.desc())
        ):
            assessment_attempts.setdefault(uid, attempt)
    skills = {gap["skill_id"] for gap in actionable}
    dependencies = {}
    if skills:
        for edge in db.scalars(select(SkillRelationship).where(
            SkillRelationship.approval_status == "approved",
            SkillRelationship.relationship_type.in_(("prerequisite", "builds_on")),
            SkillRelationship.source_skill_id.in_(skills),
            SkillRelationship.target_skill_id.in_(skills),
        )):
            before, after = (edge.source_skill_id, edge.target_skill_id)
            if edge.relationship_type == "builds_on":
                before, after = after, before
            dependencies.setdefault(after, set()).add(before)

    descriptors = {}
    for descriptor in db.scalars(select(SkillLevelCompetency).where(SkillLevelCompetency.skill_id.in_(skills))):
        descriptors.setdefault(descriptor.skill_id, []).append(descriptor)
    resources = {}
    for resource in db.scalars(select(LearningResource).where(
        LearningResource.skill_id.in_(skills),
        LearningResource.url.is_not(None),
        ~LearningResource.url.startswith("https://learn.roleskillframework.internal/unverified/"),
    ).order_by(LearningResource.is_official.desc(), LearningResource.id)):
        resources.setdefault(resource.skill_id, []).append(resource)
    reels = db.scalars(select(PixelEducationalReel).where(
        PixelEducationalReel.is_active.is_(True),
    ).order_by(PixelEducationalReel.view_count.desc().nullslast(), PixelEducationalReel.id)).all() if actionable else []
    result = []
    staged = {}
    while actionable:
        available = [gap for gap in actionable if dependencies.get(gap["skill_id"], set()) <= staged.keys()]
        # A cyclic imported relationship must not cause an infinite loop.
        gap = min(available or actionable, key=lambda row: (not _mandatory(row), row["skill_name"]))
        actionable.remove(gap)
        skill_id = gap["skill_id"]
        current = gap["actual_level"] or 0
        target = gap["required_level"]
        item = items.get(skill_id)
        attempt = assessment_attempts.get(f"GAP-ASSESSMENT-{item.id}") if item else None
        stage = min(3, max(
            1 if _mandatory(gap) and (target - current > 1 or not current)
            else 2 if _mandatory(gap) else 3,
            max((staged.get(dep, 0) + 1 for dep in dependencies.get(skill_id, ())), default=1),
        ))
        staged[skill_id] = stage
        courses = [
            {"title": resource.title, "url": resource.url}
            for resource in resources.get(skill_id, ())
            if current < resource.target_level <= target
        ]
        courses.extend(
            {"title": course["course_title"], "url": course["course_url"]}
            for course in gap.get("recommended_courses", ())
            if current < COURSE_LEVEL.get((course["difficulty_level"] or "").lower(), 3) <= target
        )
        courses.extend(
            {"title": title, "url": url}
            for level, title, url in CURATED_RESOURCES.get(skill_id, ())
            if current < level <= target
        )
        courses = list({course["url"]: course for course in courses}.values())
        if item and item.resource_title and not item.resource_url:
            courses.append({"title": item.resource_title, "url": None})
        reel = _match_reel(gap["skill_name"], reels)
        result.append({
            "skill_id": skill_id, "pixel_id": gap["pixel_id"], "skill_name": gap["skill_name"],
            "current_level": current, "required_level": target, "stage": stage,
            "importance": gap["importance"], "item_id": item.id if item else None,
            "alternative_group": gap.get("alternative_group"),
            "alternative_recommended": gap.get("alternative_recommended", True),
            "learning_complete": bool(item and item.status == "completed"),
            "assessment": {"attempt_uid": attempt.attempt_uid, "status": attempt.status} if attempt else None,
            "milestones": build_milestones(required_level=target, verified_level=current,
                                           descriptors=descriptors.get(skill_id, []))["milestones"],
            "resources": courses,
            "reel": {
                "id": reel.id, "reel_id": reel.reel_id, "reel_url": reel.reel_url,
                "category": reel.category, "description": reel.description,
                "view_count": reel.view_count, "base_language": reel.base_language,
            } if reel else None,
            "prerequisites": sorted(dependencies.get(skill_id, set()) & staged.keys()),
        })
    return {
        "employee_id": employee_id, "company_id": employee.company_id,
        "current_role_id": employee.role_id, "target_role_id": role_id,
        "target_role_title": gaps["role"]["job_title"], "plan_id": plan.id if plan else None,
        "role_progress": {
            "verified": gaps["summary"]["met_skills_count"],
            "required": gaps["summary"]["total_required_skills"],
        },
        "items": result,
    }


def prepare_gap_assessment(db, item, employee, *, actor):
    """Assign a practical assessment using the role's required level and stored criteria."""
    if actor.employee_id != employee.id:
        raise HTTPException(403, "Only the learner can start this assessment")
    if item.status != "completed":
        raise HTTPException(409, "Complete the learning item before starting its assessment")
    uid = f"GAP-ASSESSMENT-{item.id}"
    assessment = db.scalar(select(Assessment).where(Assessment.assessment_uid == uid))
    if assessment is None:
        descriptor = db.scalar(select(SkillLevelCompetency).where(
            SkillLevelCompetency.skill_id == item.skill_id,
            SkillLevelCompetency.level == item.target_level,
        ))
        exercise = "\n".join(map(str, descriptor.practical_exercises or [])) if descriptor else ""
        evidence = descriptor.evidence_of_proficiency if descriptor else None
        criteria = descriptor.assessment_criteria if descriptor else []
        assessment = Assessment(
            assessment_uid=uid, company_id=employee.company_id,
            title=f"{item.skill_name} Level {item.target_level} practical assessment",
            assessment_type="practical", target_role_id=item.plan.target_role_id,
            target_proficiency_level=item.target_level, time_limit_minutes=60,
            passing_score_percent=get_settings().gap_assessment_passing_score,
            max_attempts=3, is_auto_graded=False, requires_manager_review=True, status="active",
        )
        db.add(assessment)
        db.flush()
        db.add_all([
            AssessmentSkill(assessment_id=assessment.id, skill_id=item.skill_id,
                            target_level=item.target_level, weight=1),
            AssessmentQuestion(
                question_uid=uid, assessment_id=assessment.id, skill_id=item.skill_id,
                question_type="short_answer", points=100, sequence_order=1,
                question_text="\n\n".join(filter(None, [
                    exercise or f"Describe and document a practical demonstration of {item.skill_name} at Level {item.target_level}.",
                    evidence, "Explain your approach, show the result, and include links to supporting evidence.",
                    "\n".join(map(str, criteria or [])),
                ])),
            ),
            AssessmentAssignment(assignment_uid=uid, company_id=employee.company_id,
                                 assessment_id=assessment.id, employee_id=employee.id, status="assigned"),
        ])
        db.flush()
    assignment = db.scalar(select(AssessmentAssignment).where(
        AssessmentAssignment.assessment_id == assessment.id,
        AssessmentAssignment.employee_id == employee.id,
    ))
    latest = db.scalar(select(AssessmentAttempt).where(
        AssessmentAttempt.assignment_id == assignment.id,
    ).order_by(AssessmentAttempt.id.desc()).limit(1))
    return assessment, assignment, latest
