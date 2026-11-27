"""Build milestones only from verified levels and stored competency descriptors."""
from typing import Any

from app.services.adaptive_proficiency import evaluate_adaptive_proficiency


def build_milestones(*, required_level: int, verified_level: int | None,
                     descriptors: list[Any]) -> dict[str, Any]:
    evaluation = evaluate_adaptive_proficiency(
        required_level=required_level, verified_level=verified_level)
    by_level = {descriptor.level: descriptor for descriptor in descriptors}
    milestones = []
    levels = evaluation.recommended_levels if evaluation.status == "below_requirement" else []
    for level in levels:
        descriptor = by_level.get(level)
        milestones.append({
            "level": level,
            "prerequisite_level": level - 1,
            "learning_outcomes": descriptor.learning_outcomes if descriptor else [],
            "projects": descriptor.practical_exercises if descriptor else [],
            "assessment_criteria": descriptor.assessment_criteria if descriptor else [],
            "expected_performance": descriptor.expected_performance if descriptor else None,
            "evidence_required": descriptor.evidence_of_proficiency if descriptor else None,
            "review_required": descriptor is None,
            "completion_policy": "Authorised assessment required to verify proficiency",
        })
    return {"status": evaluation.status, "verified_level": verified_level,
            "placement_required": evaluation.placement_assessment_offered,
            "milestones": milestones}
