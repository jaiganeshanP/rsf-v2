from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from html.parser import HTMLParser
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    CrawlJob,
    DataSource,
    ExtractionRule,
    ReviewQueue,
    SourceHealth,
)
from app.services.collection.security import write_change_history, write_crawl_log


class _DOMStructureCollector(HTMLParser):
    """Lightweight DOM tree signature collector comparing tag/class/id element structures."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.elements: dict[str, dict[str, Any]] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        cls_tokens = [c.strip() for c in (attr_map.get("class") or "").split() if c.strip()]
        elem_id = (attr_map.get("id") or "").strip()
        for cls in cls_tokens:
            sig_key = f"{tag}.{cls}"
            entry = self.elements.setdefault(sig_key, {"tag": tag, "class": cls, "count": 0})
            entry["count"] += 1
        if elem_id:
            sig_key = f"{tag}#{elem_id}"
            entry = self.elements.setdefault(sig_key, {"tag": tag, "id": elem_id, "count": 0})
            entry["count"] += 1
        if not cls_tokens and not elem_id and tag in {"article", "li", "tr", "section", "h1", "h2", "h3", "time"}:
            entry = self.elements.setdefault(tag, {"tag": tag, "count": 0})
            entry["count"] += 1


def compute_dom_signature(html_body: str) -> tuple[dict[str, Any], str]:
    collector = _DOMStructureCollector()
    collector.feed(html_body or "")
    sorted_items = dict(sorted(collector.elements.items(), key=lambda kv: kv[0]))
    payload = {"selectors": sorted_items, "unique_selector_count": len(sorted_items)}
    digest = hashlib.sha256(str(sorted_items).encode("utf-8")).hexdigest()
    return payload, digest


def diff_dom_structures(
    previous_sig: dict[str, Any] | None,
    current_sig: dict[str, Any],
) -> list[dict[str, Any]]:
    prev_map = (previous_sig or {}).get("selectors", {})
    curr_map = current_sig.get("selectors", {})
    removed = sorted(set(prev_map.keys()) - set(curr_map.keys()))
    added = sorted(set(curr_map.keys()) - set(prev_map.keys()))
    changes: list[dict[str, Any]] = []
    for key in removed[:12]:
        changes.append({"change": "removed", "selector": key, "previous_count": prev_map[key].get("count", 0)})
    for key in added[:12]:
        changes.append({"change": "added", "selector": key, "current_count": curr_map[key].get("count", 0)})
    return changes


_EXCLUDED_CONTAINER_TOKENS = frozenset(
    {"placeholder", "loading", "spinner", "button", "action-", "filter", "dropdown", "nav-", "banner", "footer", "modal", "backdrop", "sign-up"}
)


def suggest_updated_extraction_rule(
    *,
    current_rule: ExtractionRule | None,
    current_sig: dict[str, Any],
) -> dict[str, Any]:
    """Propose candidate item/field CSS selectors from observed DOM class clusters."""
    curr_map = current_sig.get("selectors", {})
    repeated_containers = [
        sel
        for sel, meta in curr_map.items()
        if meta.get("count", 0) >= 1
        and any(k in sel.lower() for k in ("job", "role", "posting", "card", "listing", "article", "vacancy"))
        and not any(ex in sel.lower() for ex in _EXCLUDED_CONTAINER_TOKENS)
    ]
    # If tr.job was seen but placeholder also exists, explicitly exclude placeholder!
    if any("tr.job" in s for s in curr_map) or any("tr.placeholder" in s for s in curr_map):
        if not repeated_containers:
            repeated_containers = ["table#jobsboard tr.job:not(.placeholder)", "tr.job:not(.placeholder)"]

    item_selector = ", ".join(repeated_containers[:3]) if repeated_containers else (
        current_rule.item_selector if current_rule else "article, .job-card, .posting"
    )

    def _pick(hints: tuple[str, ...], fallback: str) -> str:
        matches = [
            sel
            for sel in curr_map
            if sel not in repeated_containers
            and any(h in sel.lower() for h in hints)
            and not any(ex in sel.lower() for ex in _EXCLUDED_CONTAINER_TOKENS)
        ]
        return ", ".join(matches[:2]) if matches else fallback

    fields = {
        "title": _pick(("position", "title", "heading", "h2", "h3", "h1"), "h2, h3, .title, [itemprop='title']"),
        "company": _pick(("company", "employer", "org"), "h3, .company, .employer, [itemprop='name']"),
        "location": _pick(("location", "city", "country", "region"), ".location, .region"),
        "posted_date": _pick(("date", "posted", "time"), "time, .date, .time"),
        "skills": _pick(("skill", "tag", "stack", "req", "desc"), ".tag h3, .tag, .tags a, .skills, p"),
        "url": "a.preventLink, a[itemprop='url'], a",
    }
    return {
        "rule_name": f"Self-Healed Candidate Rule v{(current_rule.version if current_rule else 0) + 1}",
        "target_type": current_rule.target_type if current_rule else "job_posting",
        "item_selector": item_selector,
        "field_selectors_json": fields,
    }


def trigger_change_detection_and_review(
    db: Session,
    *,
    source: DataSource,
    crawl_job: CrawlJob | None,
    html_body: str,
    current_sig: dict[str, Any],
    current_rule: ExtractionRule | None,
    sample_tester: Any,
) -> ReviewQueue:
    """Detect DOM structure drift, synthesize suggested rule, dry-run sample pages, and queue for approval."""
    health: SourceHealth | None = source.health
    previous_sig = health.last_dom_signature_json if health else None
    changed_elements = diff_dom_structures(previous_sig, current_sig)
    suggested_rule = suggest_updated_extraction_rule(
        current_rule=current_rule,
        current_sig=current_sig,
    )
    sample_result = sample_tester(html_body, suggested_rule)

    uid = f"REV-{hashlib.sha256(f'{source.id}:{datetime.now(timezone.utc).isoformat()}'.encode()).hexdigest()[:10].upper()}"
    review = ReviewQueue(
        review_uid=uid,
        source_id=source.id,
        crawl_job_id=crawl_job.id if crawl_job else None,
        review_type="STRUCTURE_CHANGE",
        status="PENDING",
        title=f"HTML structure change detected on {source.domain}",
        reason=(
            f"Active extraction rule '{current_rule.rule_name if current_rule else 'default'}' extracted 0 items "
            f"on reachable HTML. Synthesized candidate rule tested {sample_result.get('extracted_count', 0)} sample item(s)."
        ),
        previous_structure_json=previous_sig,
        current_structure_json=current_sig,
        changed_elements_json=changed_elements,
        suggested_rule_json=suggested_rule,
        sample_test_result_json=sample_result,
    )
    db.add(review)

    if current_rule is not None:
        current_rule.failure_count = int(current_rule.failure_count or 0) + 1

    write_crawl_log(
        db,
        level="WARNING",
        category="STRUCTURE_CHANGE",
        source_id=source.id,
        crawl_job_id=crawl_job.id if crawl_job else None,
        message=f"Website structure changed on {source.domain}; suggested rule queued ({uid}).",
        suggested_action="Inspect changed HTML selectors in Review Queue and approve suggested ExtractionRule to resume collection.",
        context={
            "review_uid": uid,
            "changed_elements": changed_elements[:6],
            "sample_extracted_count": sample_result.get("extracted_count", 0),
        },
    )
    db.flush()
    return review


def decide_review_queue_item(
    db: Session,
    *,
    review: ReviewQueue,
    approve: bool,
    reviewer_user_id: int,
    resolution_note: str | None = None,
) -> ReviewQueue:
    """Approve or reject a suggested rule update, deploy new ExtractionRule version, and audit."""
    now = datetime.now(timezone.utc)
    review.reviewed_by_user_id = reviewer_user_id
    review.reviewed_at = now
    review.resolution_note = resolution_note

    source = db.get(DataSource, review.source_id)
    if approve and review.suggested_rule_json and source is not None:
        review.status = "APPROVED"
        # Deactivate older rules
        old_rules = db.scalars(
            select(ExtractionRule).where(ExtractionRule.source_id == source.id)
        ).all()
        max_ver = 0
        for r in old_rules:
            r.is_active = False
            max_ver = max(max_ver, r.version)

        sug = review.suggested_rule_json
        new_rule = ExtractionRule(
            source_id=source.id,
            version=max_ver + 1,
            rule_name=str(sug.get("rule_name") or f"Approved Rule v{max_ver + 1}"),
            target_type=str(sug.get("target_type") or source.data_type),
            item_selector=str(sug["item_selector"]),
            field_selectors_json=dict(sug.get("field_selectors_json") or {}),
            is_active=True,
            created_by_system=True,
            approved_by_user_id=reviewer_user_id,
        )
        db.add(new_rule)

        # Resume collection ONLY if permission remains permitted
        perm_status = source.permission.permission_status if source.permission else source.status
        if perm_status in {"APPROVED_PUBLIC", "APPROVED_WITH_RESTRICTIONS"}:
            source.status = perm_status
            if source.crawler_config:
                source.crawler_config.is_enabled = True
            if source.health:
                source.health.health_status = "HEALTHY"
                source.health.consecutive_failures = 0
                source.health.corrective_action = None

        write_change_history(
            db,
            source_id=source.id,
            entity_table="extraction_rules",
            entity_id=f"v{max_ver + 1}",
            change_type="RULE_DEPLOYED_FROM_SELF_HEALING",
            actor_user_id=reviewer_user_id,
            before={"review_uid": review.review_uid},
            after={"item_selector": new_rule.item_selector, "version": new_rule.version},
            reason=resolution_note or "Approved self-healing extraction rule update",
        )
    else:
        review.status = "REJECTED"
        write_change_history(
            db,
            source_id=review.source_id,
            entity_table="review_queue",
            entity_id=review.review_uid,
            change_type="REVIEW_REJECTED",
            actor_user_id=reviewer_user_id,
            before={"status": "PENDING"},
            after={"status": "REJECTED"},
            reason=resolution_note or "Reviewer rejected suggested extraction rule",
        )

    db.commit()
    db.refresh(review)
    return review
