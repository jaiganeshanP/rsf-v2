"""Acceptance coverage for scoped skill identity resolution and reservation."""
import pytest
from sqlalchemy import select

from app.models import DataChangeHistory, Skill, SkillIdentityTerm, User
from app.routers.skills import SkillInput, save
from tests.test_org_and_admin_portals import _login, portal_client as _portal_client


@pytest.fixture()
def portal_client():
    yield from _portal_client.__wrapped__()


def _payload(name: str, **extra):
    return {
        "name": name,
        "definition": "Test-only skill definition.",
        "category": "Technical",
        "skill_type": "Technical",
        **extra,
    }


def test_resolution_covers_normalized_alias_archived_scope_and_review(portal_client):
    client, _ = portal_client
    hr = _login(client, "hr.finedge@rsf.local")
    platform = _login(client, "platform@rsf.local")

    # Capitalisation, spacing and punctuation resolve to the same canonical skill.
    exact = client.post("/api/v1/skills/validate-duplicate", headers=hr, json={"name": "  pY-thon  "})
    assert exact.status_code == 200
    assert any(row["name"] == "Python" and row["match_type"] == "canonical" for row in exact.json()["matches"])

    # An approved alias identifies SQL and exposes its stored mapping evidence.
    alias = client.post("/api/v1/skills/validate-duplicate", headers=hr, json={"name": "Structured Query Language"})
    sql = next(row for row in alias.json()["matches"] if row["name"] == "SQL")
    assert sql["match_type"] == "alias"
    assert sql["id"] == "S001"
    assert sql["mappings"]

    # The archive is still part of the identity namespace.
    archived = client.post("/api/v1/skills/validate-duplicate", headers=hr, json={"name": "python 2"})
    assert archived.json()["matches"][0]["status"] == "Archived (all roles)"
    assert client.post("/api/v1/skills", headers=hr, json=_payload("PYTHON 2")).status_code == 409

    # A global identity blocks a company-specific copy; no new ID is allocated.
    assert client.post("/api/v1/skills", headers=platform, json=_payload("Shared Identity Guard")).status_code == 200
    blocked = client.post("/api/v1/skills", headers=hr, json=_payload(" shared-identity guard "))
    assert blocked.status_code == 409

    # Similar is intentionally a governed review, rather than a justification bypass.
    request = client.post("/api/v1/skills/distinct-requests", headers=hr, json=_payload(
        "Python Programming", distinct_reason="A regulated internal curriculum has separate evidence rules."
    ))
    assert request.status_code == 200, request.text
    assert request.json()["skill_id"] is None
    reviewed = client.post(
        f"/api/v1/skills/distinct-requests/{request.json()['request_id']}/review",
        headers=platform,
        json={"decision": "Approve", "reason": "Approved as a separately assessed curriculum."},
    )
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["skill_id"].startswith("CS")


def test_backend_reservation_blocks_second_equivalent_creation_and_preserves_history(portal_client):
    client, Session = portal_client
    hr_headers = _login(client, "hr.finedge@rsf.local")
    with Session() as db:
        hr = db.scalar(select(User).where(User.email == "hr.finedge@rsf.local"))
        first = save(SkillInput(**_payload("Concurrent Identity Guard", aliases=["CIG"])), db, hr)
        first_id = first["id"]
        assert db.scalars(select(SkillIdentityTerm).where(SkillIdentityTerm.skill_id == first_id)).all()
        try:
            save(SkillInput(**_payload("c.i.g.")), db, hr)
            assert False, "alias-equivalent creation must be rejected"
        except Exception as exc:
            assert getattr(exc, "status_code", None) == 409
        assert db.get(Skill, first_id).name == "Concurrent Identity Guard"
        assert db.scalars(select(DataChangeHistory).where(DataChangeHistory.entity_id == first_id)).first()
    # Existing API data remains usable after the conflict.
    assert client.get(f"/api/v1/skills/{first_id}", headers=hr_headers).status_code == 200


def test_form_options_relationships_and_structured_validation_are_server_enforced(portal_client):
    client, _ = portal_client
    hr = _login(client, "hr.finedge@rsf.local")
    options = client.get("/api/v1/skills/form-options?include_archived=true", headers=hr)
    assert options.status_code == 200
    body = options.json()
    assert "Programming & Query Languages" in body["categories"]
    assert {"L1", "L2", "L3", "L4", "L5"}
    assert any(item["name"] == "Python 2" and item["status"] == "Archived (all roles)" for item in body["skills"])

    invalid_category = client.post("/api/v1/skills", headers=hr, json=_payload("Configuration guard", category="Unapproved category"))
    assert invalid_category.status_code == 422
    invalid_relationship = client.post("/api/v1/skills", headers=hr, json=_payload("Relationship guard", parent_skill_id="NOT-A-SKILL"))
    assert invalid_relationship.status_code == 400
    invalid_proficiency = client.post("/api/v1/skills", headers=hr, json=_payload(
        "Proficiency guard", proficiency_levels={"L1": "Can identify the task"}
    ))
    assert invalid_proficiency.status_code == 422
    invalid_source = client.post("/api/v1/skills", headers=hr, json=_payload(
        "Source guard", source_type="Job Analysis", source_reference="not-a-reference"
    ))
    assert invalid_source.status_code == 422

    created = client.post("/api/v1/skills", headers=hr, json=_payload(
        "Structured evidence guard",
        parent_skill_id="S001",
        related_skills=["S002"],
        proficiency_levels={f"L{level}": f"L{level} performs a measurable work activity." for level in range(1, 6)},
        assessment_methods=["Work sample"],
        assessment_evidence=["Reviewed deliverable"],
        assessment_outcomes=["No material defects in acceptance review"],
        source_type="Job Analysis",
        source_reference="document:structured-evidence-guard",
        source_evidence="Approved internal job-analysis evidence",
        review_date="2027-01-15",
    ))
    assert created.status_code == 200, created.text
    detail = created.json()
    assert detail["parent_skill_id"] == "S001"
    assert detail["related_skills"] == ["S002"]
    assert detail["proficiency_levels"]["L5"].startswith("L5 performs")
    assert detail["assessment_methods"] == ["Work sample"]
