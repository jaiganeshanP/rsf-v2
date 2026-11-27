"""Conservative identity matching. Related technologies are not interchangeable skills."""
from collections import defaultdict
from typing import Any, Iterable

from app.services.validator import normalize_skill_name


def resolve_skill(term: str, skills: Iterable[Any]) -> tuple[Any | None, str]:
    by_name: dict[str, list[Any]] = defaultdict(list)
    for skill in skills:
        by_name[skill.name.strip().casefold()].append(skill)
    exact = by_name.get(term.strip().casefold(), [])
    if len(exact) == 1:
        return exact[0], "exact"
    if len(exact) > 1:
        return None, "ambiguous"
    aliases = by_name.get(normalize_skill_name(term).casefold(), [])
    if len(aliases) == 1:
        return aliases[0], "alias"
    return None, "ambiguous" if aliases else "review_required"


def attach_canonical_identities(rows: list[dict], skills: Iterable[Any]) -> None:
    catalog = list(skills)
    for row in rows:
        skill, method = resolve_skill(row["skill_name"], catalog)
        row["canonical_skill_id"] = skill.id if skill else None
        row["identity_match_method"] = method
        if skill:
            row["skill_id"] = skill.id
            row["skill_name"] = skill.name
        else:
            row["validation_status"] = "Needs Review"
        row["requirement_status"] = (
            "source_mapping" if row.get("source_mapping_pixel_id") and skill
            else "recommendation_pending_review"
        )
