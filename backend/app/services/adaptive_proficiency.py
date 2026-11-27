"""Adaptive Role-Skill Proficiency Progression Engine.

Encodes core business rules for adaptive learning:
1. Verified current L1, required L3: recommend L2 -> L3 (skip L1).
2. Verified current L2, required L4: recommend L3 -> L4 (skip L1, L2).
3. Verified current L3, required L3: mark Requirement Met and skip compulsory beginner training.
4. Verified current L4, required L2: mark Requirement Exceeded; optionally recommend advanced development.
5. NOT ASSESSED: offer placement assessment before deciding which levels to skip (never assume L0).
6. Self-assessed without verification: show Self-assessed L{x}, pending verification; do not treat as verified.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AdaptiveProficiencyEvaluation:
    required_level: int
    verified_level: int | None
    self_assessed_level: int | None
    status: str  # "meets_requirement" | "exceeds_requirement" | "below_requirement" | "not_assessed"
    status_label: str  # "Requirement Met" | "Requirement Exceeded (+X)" | "Upgrade Needed" | "Not Assessed"
    gap_levels: int | None
    recommended_levels: list[int]
    progression_label: str
    next_recommended_level: int | None
    skip_levels: list[int]
    skip_message: str | None
    placement_assessment_offered: bool
    placement_message: str | None
    self_assessed_status: str | None
    self_assessed_label: str | None
    is_verified: bool
    rule_code: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "required_level": self.required_level,
            "verified_level": self.verified_level,
            "self_assessed_level": self.self_assessed_level,
            "status": self.status,
            "status_label": self.status_label,
            "gap_levels": self.gap_levels,
            "recommended_levels": self.recommended_levels,
            "progression_label": self.progression_label,
            "next_recommended_level": self.next_recommended_level,
            "skip_levels": self.skip_levels,
            "skip_message": self.skip_message,
            "placement_assessment_offered": self.placement_assessment_offered,
            "placement_message": self.placement_message,
            "self_assessed_status": self.self_assessed_status,
            "self_assessed_label": self.self_assessed_label,
            "is_verified": self.is_verified,
            "rule_code": self.rule_code,
        }


def evaluate_adaptive_proficiency(
    *,
    required_level: int,
    verified_level: int | None,
    self_assessed_level: int | None = None,
) -> AdaptiveProficiencyEvaluation:
    """Evaluate adaptive proficiency progression between verified current level and required level.
    
    Strictly adheres to:
    - Never assume missing assessment data means L0.
    - Only assign unmet competencies.
    - Keep self-assessed unverified data explicitly labeled as pending verification.
    """
    # 1. Self-assessed metadata
    self_status: str | None = None
    self_label: str | None = None
    is_verified: bool = False

    if self_assessed_level is not None:
        self_status = "pending_verification"
        self_label = f"Self-assessed L{self_assessed_level}, pending verification"
        if verified_level is not None and verified_level >= self_assessed_level:
            self_status = "verified_at_or_above"
            is_verified = True

    # 2. Missing Assessment (NOT ASSESSED)
    if verified_level is None:
        return AdaptiveProficiencyEvaluation(
            required_level=required_level,
            verified_level=None,
            self_assessed_level=self_assessed_level,
            status="not_assessed",
            status_label="Not Assessed",
            gap_levels=None,  # Not 0, not negative; unknown gap
            recommended_levels=[],  # Cannot assign levels before placement
            progression_label="Placement Assessment Needed",
            next_recommended_level=None,
            skip_levels=[],
            skip_message=None,
            placement_assessment_offered=True,
            placement_message="Placement assessment recommended before deciding which levels to skip.",
            self_assessed_status=self_status,
            self_assessed_label=self_label,
            is_verified=False,
            rule_code="PLACEMENT_NEEDED",
        )

    # 3. Verified Current L == Required L (Requirement Met)
    if verified_level == required_level:
        skip_levels = list(range(1, required_level + 1))
        return AdaptiveProficiencyEvaluation(
            required_level=required_level,
            verified_level=verified_level,
            self_assessed_level=self_assessed_level,
            status="meets_requirement",
            status_label="Requirement Met",
            gap_levels=0,
            recommended_levels=[],
            progression_label="Requirement Met",
            next_recommended_level=None,
            skip_levels=skip_levels,
            skip_message=f"Requirement Met: Compulsory beginner and intermediate training (L1–L{required_level}) skipped.",
            placement_assessment_offered=False,
            placement_message=None,
            self_assessed_status=self_status,
            self_assessed_label=self_label,
            is_verified=True,
            rule_code="REQUIREMENT_MET_SKIPPED",
        )

    # 4. Verified Current L > Required L (Requirement Exceeded)
    if verified_level > required_level:
        delta = verified_level - required_level
        skip_levels = list(range(1, verified_level + 1))
        # Optional advanced recommendation if level < 5
        optional_advanced = [verified_level + 1] if verified_level < 5 else []
        return AdaptiveProficiencyEvaluation(
            required_level=required_level,
            verified_level=verified_level,
            self_assessed_level=self_assessed_level,
            status="exceeds_requirement",
            status_label=f"Requirement Exceeded (+{delta})",
            gap_levels=-delta,
            recommended_levels=optional_advanced,
            progression_label="Requirement Exceeded",
            next_recommended_level=optional_advanced[0] if optional_advanced else None,
            skip_levels=skip_levels,
            skip_message=f"Requirement Exceeded: Advanced capabilities (L1–L{verified_level}) already demonstrated. Compulsory training skipped.",
            placement_assessment_offered=False,
            placement_message=None,
            self_assessed_status=self_status,
            self_assessed_label=self_label,
            is_verified=True,
            rule_code="REQUIREMENT_EXCEEDED",
        )

    # 5. Verified Current L < Required L (Upgrade Needed)
    # E.g. L1 -> L3: recommended is [2, 3] (L2 -> L3, next is 2)
    # E.g. L2 -> L4: recommended is [3, 4] (L3 -> L4, next is 3)
    deficit = required_level - verified_level
    start_lvl = verified_level + 1
    recommended_levels = list(range(start_lvl, required_level + 1))
    skip_levels = list(range(1, verified_level + 1))

    if len(recommended_levels) == 1:
        prog_label = f"L{recommended_levels[0]}"
    else:
        prog_label = f"L{recommended_levels[0]} → L{recommended_levels[-1]}"

    if verified_level == 1 and required_level == 3:
        rule_code = "PROGRESSION_L1_L3"
        skip_msg = "Level 1 Foundation already demonstrated and skipped."
    elif verified_level == 2 and required_level == 4:
        rule_code = "PROGRESSION_L2_L4"
        skip_msg = "Levels 1 & 2 already demonstrated and skipped."
    else:
        rule_code = f"PROGRESSION_L{verified_level}_L{required_level}"
        skip_msg = f"Levels 1 through {verified_level} already demonstrated and skipped."

    return AdaptiveProficiencyEvaluation(
        required_level=required_level,
        verified_level=verified_level,
        self_assessed_level=self_assessed_level,
        status="below_requirement",
        status_label="Upgrade Needed",
        gap_levels=deficit,
        recommended_levels=recommended_levels,
        progression_label=prog_label,
        next_recommended_level=recommended_levels[0],
        skip_levels=skip_levels,
        skip_message=skip_msg,
        placement_assessment_offered=False,
        placement_message=None,
        self_assessed_status=self_status,
        self_assessed_label=self_label,
        is_verified=True,
        rule_code=rule_code,
    )

