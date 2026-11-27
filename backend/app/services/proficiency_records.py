"""Select current verified proficiency without retaining obsolete high scores."""
from datetime import date, datetime, timezone
from typing import Any, Iterable


def latest_verified_by_skill(records: Iterable[Any], *, company_id: str) -> dict[str, Any]:
    selected: dict[str, Any] = {}

    def key(record: Any) -> tuple:
        recorded = record.recorded_at or datetime.min.replace(tzinfo=timezone.utc)
        if recorded.tzinfo is None:
            recorded = recorded.replace(tzinfo=timezone.utc)
        return (record.assessed_on, recorded,
                record.provenance == "Validated", record.id or 0)

    for record in records:
        if (record.company_id != company_id
                or record.provenance not in {"Validated", "Manager assessed"}
                or not 1 <= record.assessed_level <= 5
                or record.assessed_on > date.today()):
            continue
        previous = selected.get(record.skill_id)
        if previous is None or key(record) > key(previous):
            selected[record.skill_id] = record
    return selected
