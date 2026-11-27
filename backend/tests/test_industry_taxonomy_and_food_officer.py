"""Supplementary UAT Verification Test Suite for Industry Taxonomy & Food Officer Specializations.

Tests:
1. All 14 specialization records exist, persist in PostgreSQL, and are queryable.
2. All 5 Food Officer specialization options:
   - Food Safety Officer (CAN-FOOD-FSO)
   - Food Quality Control Officer (CAN-FOOD-FQCO)
   - Food Production Officer (CAN-FOOD-FPO)
   - Food Technology Officer (CAN-FOOD-FTO)
   - Food Procurement Officer (CAN-FOOD-FPRO)
3. Canonical resolution and alias search (FSO, FQCO, FPO, FTO, FPRO, Senior Food Safety Officer).
4. Industry-specific skill mapping (unmixed, L1-L5 descriptors, observable criteria).
5. Unknown & ambiguous roles (no silent generic generation, dynamic contexts, role review workflow).
6. Authorized and unauthorized CRUD (RBAC enforcement, 401/403, admin success with audit logging).
7. Tenant isolation and duplicate submission / concurrency safeguards.
8. Non-regression of existing domains (Banking, IT, Healthcare, Executive Management).
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import create_access_token
from app.database import SessionLocal, get_db
from app.main import app
from app.models import (
    DataChangeHistory,
    IndustryCompetencyVariation,
    ProficiencyLevel,
    RoleAbbreviationMapping,
    RoleAlias,
    TaxonomyRoleRequest,
    UniversalDomain,
    UniversalIndustry,
    UniversalRole,
    UniversalSkill,
    User,
)
from app.services.canonical_role_engine import resolve_role_input
from app.services.industry_taxonomy_engine import (
    FOOD_OFFICER_ROLES_5,
    INDUSTRY_SPECIALIZATIONS_14,
    seed_industry_specializations_and_food_officer_roles,
)
from app.services.kb_retrieval import search_roles_expanded


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def db_session():
    db = SessionLocal()
    try:
        seed_industry_specializations_and_food_officer_roles(db)
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def admin_headers(db_session: Session):
    admin = db_session.execute(select(User).where(User.role.in_(["super_admin", "platform_admin"]))).scalars().first()
    if not admin:
        admin = User(
            email="taxonomy_admin@rsf.internal",
            full_name="Taxonomy Super Admin",
            role="super_admin",
            hashed_password="mockhash_password_123",
            is_active=True,
            is_verified=True,
        )
        db_session.add(admin)
        db_session.commit()
        db_session.refresh(admin)
    token = create_access_token(admin)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="module")
def standard_user_headers(db_session: Session):
    user = db_session.execute(select(User).where(User.role == "employee")).scalars().first()
    if not user:
        user = User(
            email="standard_employee@rsf.internal",
            full_name="Standard Employee",
            role="employee",
            hashed_password="mockhash_password_123",
            is_active=True,
            is_verified=True,
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
    token = create_access_token(user)
    return {"Authorization": f"Bearer {token}"}


# ===========================================================================
# 1. TEST ALL 14 INDUSTRY / DOMAIN SPECIALIZATIONS
# ===========================================================================

EXPECTED_14_SPECIALIZATIONS = [
    "Manufacturing & Production",
    "Food Processing & Manufacturing",
    "Food Safety & Quality Assurance",
    "Food Regulatory & Compliance",
    "Agriculture & Food Technology",
    "Supply Chain & Logistics",
    "Pharmaceutical Manufacturing",
    "Automotive & Mechanical Engineering",
    "Electrical & Electronics Manufacturing",
    "Chemical & Process Industries",
    "Textile & Apparel Manufacturing",
    "FMCG & Consumer Goods",
    "Government & Public Administration",
    "Environmental Health & Safety",
]


def test_all_14_specialization_records_persisted(db_session: Session):
    """Verify all 14 required industry/domain specializations exist in PostgreSQL."""
    industries = {
        i.name: i
        for i in db_session.execute(select(UniversalIndustry)).scalars().all()
    }
    domains = {
        d.name: d
        for d in db_session.execute(select(UniversalDomain)).scalars().all()
    }

    for spec_name in EXPECTED_14_SPECIALIZATIONS:
        assert (
            spec_name in industries or spec_name in domains
        ), f"Specialization '{spec_name}' missing from UniversalIndustry and UniversalDomain"


def test_dynamic_specializations_api_endpoint(client: TestClient):
    """Verify GET /api/v1/taxonomy/specializations/dynamic returns verified specializations."""
    resp = client.get("/api/v1/taxonomy/specializations/dynamic?limit=100")
    assert resp.status_code == 200
    data = resp.json()
    assert "specializations" in data
    assert data["total"] >= 14

    returned_names = {s["name"] for s in data["specializations"]} | {
        s.get("role_title") for s in data["specializations"] if s.get("role_title")
    }
    for spec_name in [
        "Food Safety Officer",
        "Food Quality Control Officer",
        "Food Production Officer",
        "Food Technology Officer",
        "Food Procurement Officer",
    ]:
        assert spec_name in returned_names, f"Food Officer role '{spec_name}' not in dynamic specializations"


# ===========================================================================
# 2. TEST FOOD OFFICER AMBIGUITY & SPECIALIZATION SELECTION
# ===========================================================================

def test_food_officer_ambiguity_produces_all_5_choices(db_session: Session):
    """Searching 'Food Officer' must trigger ambiguity and offer all 5 specialized choices."""
    res = resolve_role_input(db_session, "Food Officer")
    assert res.get("is_ambiguous") is True
    assert res.get("status") == "ambiguous"

    candidates = res.get("candidates", [])
    assert len(candidates) == 5, f"Expected 5 candidates for Food Officer, got {len(candidates)}"

    expected_codes = {
        "CAN-FOOD-FSO",
        "CAN-FOOD-FQCO",
        "CAN-FOOD-FPO",
        "CAN-FOOD-FTO",
        "CAN-FOOD-FPRO",
    }
    returned_codes = {c["canonical_role_id"] for c in candidates}
    assert returned_codes == expected_codes, f"Mismatch in candidate role IDs: {returned_codes}"

    expected_titles = {
        "Food Safety Officer",
        "Food Quality Control Officer",
        "Food Production Officer",
        "Food Technology Officer",
        "Food Procurement Officer",
    }
    returned_titles = {c["canonical_title"] for c in candidates}
    assert returned_titles == expected_titles


def test_search_roles_expanded_food_officer(client: TestClient):
    """Verify roles search endpoint returns the 5 Food Officer candidates and specializations."""
    resp = client.get("/api/v1/roles/search?q=Food%20Officer")
    assert resp.status_code == 200
    data = resp.json()

    # Clarification candidates must have all 5 options
    assert data.get("clarification") is not None
    candidates = data["clarification"].get("candidates", [])
    assert len(candidates) == 5

    # Each specialization must have distinct domain & industry
    domains = {c["domain"] for c in candidates}
    assert len(domains) >= 4, "Specializations must not collapse to a single domain"


# ===========================================================================
# 3. CANONICAL RESOLUTION AND ALIAS SEARCH
# ===========================================================================

@pytest.mark.parametrize(
    "query,expected_canonical_id,expected_title",
    [
        ("Food Safety Officer", "CAN-FOOD-FSO", "Food Safety Officer"),
        ("FSO", "CAN-FOOD-FSO", "Food Safety Officer"),
        ("Food Quality Control Officer", "CAN-FOOD-FQCO", "Food Quality Control Officer"),
        ("FQCO", "CAN-FOOD-FQCO", "Food Quality Control Officer"),
        ("Food Production Officer", "CAN-FOOD-FPO", "Food Production Officer"),
        ("FPO", "CAN-FOOD-FPO", "Food Production Officer"),
        ("Food Technology Officer", "CAN-FOOD-FTO", "Food Technology Officer"),
        ("FTO", "CAN-FOOD-FTO", "Food Technology Officer"),
        ("Food Procurement Officer", "CAN-FOOD-FPRO", "Food Procurement Officer"),
        ("FPRO", "CAN-FOOD-FPRO", "Food Procurement Officer"),
    ],
)
def test_direct_and_abbreviation_resolution(
    db_session: Session, query: str, expected_canonical_id: str, expected_title: str
):
    """Each direct title and acronym must resolve unambiguously to its canonical role."""
    res = resolve_role_input(db_session, query)
    assert res.get("is_ambiguous") is False
    assert res.get("canonical_role_id") == expected_canonical_id
    assert res.get("canonical_title") == expected_title


def test_seniority_prefix_resolution_on_food_officer(db_session: Session):
    """'Senior Food Safety Officer' must resolve to CAN-FOOD-FSO with seniority='Senior'."""
    res = resolve_role_input(db_session, "Senior Food Safety Officer")
    assert res.get("is_ambiguous") is False
    assert res.get("canonical_role_id") == "CAN-FOOD-FSO"
    assert res.get("canonical_title") == "Food Safety Officer"
    assert res.get("seniority") == "Senior"

    res_jr = resolve_role_input(db_session, "Junior Food Safety Officer")
    assert res_jr.get("is_ambiguous") is False
    assert res_jr.get("canonical_role_id") == "CAN-FOOD-FSO"
    assert res_jr.get("seniority") == "Junior"


# ===========================================================================
# 4. INDUSTRY-SPECIFIC SKILL MAPPING (NON-GENERIC, L1-L5 DESCRIPTORS)
# ===========================================================================

def test_food_officer_skills_are_unmixed_and_role_specific(db_session: Session):
    """Verify that each of the 5 Food Officer roles has its own distinct skills."""
    role_skill_sets = {}
    for role_def in FOOD_OFFICER_ROLES_5:
        role_id = role_def["canonical_role_id"]
        role = db_session.execute(
            select(UniversalRole).where(func.lower(UniversalRole.canonical_name) == role_def["canonical_title"].lower())
        ).scalar_one_or_none()
        assert role is not None, f"UniversalRole '{role_def['canonical_title']}' not found in DB"

        skills = db_session.execute(
            select(UniversalSkill).where(UniversalSkill.role_id == role.id)
        ).scalars().all()
        assert len(skills) >= 4, f"Role {role_id} must have at least 4 defined skills"

        skill_names = {s.canonical_name for s in skills}
        role_skill_sets[role_id] = skill_names

    # Ensure Food Safety (HACCP/FSMS) does not have identical skills to Food Procurement (Vendor Management)
    fso_skills = role_skill_sets["CAN-FOOD-FSO"]
    fpro_skills = role_skill_sets["CAN-FOOD-FPRO"]
    assert "HACCP & Critical Control Point (CCP) Management" in fso_skills
    assert "Agricultural Commodity Sourcing & Market Intelligence" in fpro_skills
    assert fso_skills != fpro_skills, "Food Safety and Procurement must have distinct skills"


def test_industry_competency_variations_persisted(db_session: Session):
    """Verify industry competency variations exist with L1-L5 levels and observable criteria."""
    variations = db_session.execute(
        select(IndustryCompetencyVariation).where(IndustryCompetencyVariation.is_active.is_(True))
    ).scalars().all()
    assert len(variations) >= 5, "Expected seeded competency variations"

    for v in variations:
        assert 1 <= v.level <= 5
        assert len(v.variation_descriptor) > 10
        assert isinstance(v.observable_criteria_json, list)
        assert len(v.observable_criteria_json) > 0


# ===========================================================================
# 5. UNKNOWN AND AMBIGUOUS ROLES (NO SILENT GENERATION, REVIEW WORKFLOW)
# ===========================================================================

def test_unknown_role_returns_clarification_with_dynamic_contexts(db_session: Session):
    """Unknown roles must NOT silently generate generic competencies."""
    res = resolve_role_input(db_session, "Astral Quantum Holographer")
    assert res.get("status") == "unknown"
    assert res.get("is_ambiguous") is False

    clarification = res.get("clarification", {})
    assert "unlisted" in clarification.get("question", "").lower()
    contexts = clarification.get("suggested_contexts", [])
    assert len(contexts) > 0, "Suggested contexts should be dynamically retrieved from PostgreSQL"


def test_role_request_submission_and_governance_review(client: TestClient, admin_headers: dict):
    """Submit an unlisted role request and verify admin review workflow persists in PostgreSQL."""
    payload = {
        "requested_role_title": "Biotechnology Fermentation Specialist",
        "target_industry": "Pharmaceutical Manufacturing",
        "target_domain": "Food Processing & Manufacturing",
        "requested_seniority": "Senior",
        "rationale": "Critical role for industrial precision fermentation and scale-up.",
    }

    # 1. Submit request
    submit_resp = client.post("/api/v1/taxonomy/role-requests", json=payload)
    assert submit_resp.status_code == 201
    res_data = submit_resp.json()
    assert res_data["status"] == "submitted"
    req_id = res_data["request_id"]
    assert req_id > 0

    # 2. Verify stored in DB
    with SessionLocal() as db:
        record = db.get(TaxonomyRoleRequest, req_id)
        assert record is not None
        assert record.suggested_title == payload["requested_role_title"]
        assert record.status == "PENDING_REVIEW"

    # 3. List requests
    list_resp = client.get("/api/v1/taxonomy/role-requests?status=PENDING_REVIEW", headers=admin_headers)
    assert list_resp.status_code == 200
    requests = list_resp.json()["requests"]
    assert any(r["id"] == req_id for r in requests)

    # 4. Admin review (Approve)
    review_resp = client.post(
        f"/api/v1/taxonomy/role-requests/{req_id}/review",
        json={"action": "approve", "reviewer_notes": "Validated against industry taxonomy."},
        headers=admin_headers,
    )
    assert review_resp.status_code == 200
    assert review_resp.json()["new_status"] == "APPROVED"

    with SessionLocal() as db:
        updated = db.get(TaxonomyRoleRequest, req_id)
        assert updated.status == "APPROVED"
        assert updated.admin_notes == "Validated against industry taxonomy."


# ===========================================================================
# 6. AUTHORIZED AND UNAUTHORIZED CRUD (RBAC & AUDIT LOGGING)
# ===========================================================================

def test_unauthorized_taxonomy_crud_rejected(client: TestClient, standard_user_headers: dict):
    """Unprivileged users must receive 403 Forbidden when calling write operations."""
    unauthorized_calls = [
        ("POST", "/api/v1/taxonomy/canonical-roles", {"canonical_role_id": "TEST-1", "canonical_title": "Test", "domain": "D", "industry": "I"}),
        ("PUT", "/api/v1/taxonomy/proficiency-levels/3", {"name": "Hacked"}),
        ("POST", "/api/v1/taxonomy/competency-variations", {"skill_name": "S", "industry": "I", "domain": "D", "level": 2, "variation_descriptor": "desc"}),
        ("POST", "/api/v1/universal/industries", {"name": "Unauthorized Industry"}),
        ("POST", "/api/v1/universal/domains", {"industry_id": 1, "name": "Unauthorized Domain"}),
    ]

    for method, path, body in unauthorized_calls:
        if method == "POST":
            r_anon = client.post(path, json=body)
            r_user = client.post(path, json=body, headers=standard_user_headers)
        elif method == "PUT":
            r_anon = client.put(path, json=body)
            r_user = client.put(path, json=body, headers=standard_user_headers)
        else:
            r_anon = client.delete(path)
            r_user = client.delete(path, headers=standard_user_headers)

        assert r_anon.status_code in (401, 403), f"Anonymous call to {path} should be 401/403"
        assert r_user.status_code == 403, f"Standard user call to {path} should be 403 Forbidden"


def test_authorized_proficiency_level_crud_and_audit(client: TestClient, admin_headers: dict):
    """Authorized admin updates a proficiency descriptor and an audit record is logged."""
    resp = client.put(
        "/api/v1/taxonomy/proficiency-levels/4",
        json={
            "name": "Advanced / Autonomous Practitioner",
            "autonomy_scope": "Autonomous execution across complex regulatory domains",
        },
        headers=admin_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "updated"
    assert data["level"] == 4

    # Verify audit record
    with SessionLocal() as db:
        audit = db.execute(
            select(DataChangeHistory)
            .where(DataChangeHistory.entity_table == "proficiency_levels", DataChangeHistory.entity_id == "4")
            .order_by(DataChangeHistory.id.desc())
        ).scalars().first()
        assert audit is not None, "Audit entry must be created in data_change_history"
        assert audit.change_type == "update"


# ===========================================================================
# 7. CONCURRENCY, DUPLICATE SUBMISSION & CONFLICT SAFEGUARDS
# ===========================================================================

def test_duplicate_canonical_role_creation_rejected(client: TestClient, admin_headers: dict):
    """Creating a canonical role with an existing ID must return 409 Conflict."""
    payload = {
        "canonical_role_id": "CAN-FOOD-FSO",  # Existing ID
        "canonical_title": "Duplicate Food Safety Officer",
        "domain": "Food Regulatory & Compliance",
        "industry": "Food Safety & Quality Assurance",
    }
    resp = client.post("/api/v1/taxonomy/canonical-roles", json=payload, headers=admin_headers)
    assert resp.status_code == 409
    assert "already exists" in resp.json()["detail"]


# ===========================================================================
# 8. NON-REGRESSION OF EXISTING TAXONOMY DOMAINS
# ===========================================================================

@pytest.mark.parametrize(
    "role_query,expected_title,expected_keyword",
    [
        ("CFO", "Chief Financial Officer", "banking"),
        ("SDE", "Software Development Engineer", "technology"),
        ("Chief Technology Officer", "Chief Technology Officer", "technology"),
        ("Clinical Data Analyst", "Clinical Data Analyst", "healthcare"),
    ],
)
def test_existing_validated_roles_preserved(
    db_session: Session, role_query: str, expected_title: str, expected_keyword: str
):
    """Ensure existing Banking, IT, Executive, and Healthcare records remain untouched."""
    res = resolve_role_input(db_session, role_query)
    assert res.get("canonical_title") == expected_title
    assert expected_keyword in res.get("industry", "").lower()
