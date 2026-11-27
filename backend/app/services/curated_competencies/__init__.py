"""Curated skill-level competency breakdowns across all official skills (S001 - S065).

Provides granular, level-by-level competency descriptors (L1 to L5) for every active
and historical skill in the official library.
"""

from typing import Any

from app.services.curated_competencies.programming import PROGRAMMING_SKILLS
from app.services.curated_competencies.tools_applications import TOOLS_SKILLS
from app.services.curated_competencies.software_platforms import SOFTWARE_PLATFORMS_SKILLS
from app.services.curated_competencies.frameworks_technologies import FRAMEWORKS_SKILLS
from app.services.curated_competencies.technical_methods import TECHNICAL_METHODS_SKILLS
from app.services.curated_competencies.industry_knowledge import INDUSTRY_KNOWLEDGE_SKILLS
from app.services.curated_competencies.occupational_standards import OCCUPATIONAL_STANDARDS_SKILLS

CURATED_SKILL_COMPETENCIES: dict[str, dict[str, Any]] = {}

for module_skills in (
    PROGRAMMING_SKILLS,
    TOOLS_SKILLS,
    SOFTWARE_PLATFORMS_SKILLS,
    FRAMEWORKS_SKILLS,
    TECHNICAL_METHODS_SKILLS,
    INDUSTRY_KNOWLEDGE_SKILLS,
    OCCUPATIONAL_STANDARDS_SKILLS,
):
    for skill_id, skill_data in module_skills.items():
        levels = skill_data.get("levels", {})
        for lvl, ldata in levels.items():
            if "estimated_learning_hours" not in ldata and "hours" in ldata:
                ldata["estimated_learning_hours"] = float(ldata["hours"])
        CURATED_SKILL_COMPETENCIES[skill_id] = skill_data

__all__ = ["CURATED_SKILL_COMPETENCIES"]
