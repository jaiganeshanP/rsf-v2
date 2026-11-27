"""Comprehensive Test Suite for AI Generation, Taxonomy Conformance, Validation, and Vertical Mapping.

Validates:
1. AI Generation -> Taxonomy: AI-generated skills follow the structured canonical taxonomy.
2. Validation: Strict validation ensures generated information (names, definitions, proficiencies) is correct and safe.
3. Vertical Mapping: Maps proficiency levels from L1 (Junior / Awareness) to Senior / Executive levels (L4/L5).
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.ai.provider import LLMSkillItemSchema, RoleGenerationInput, StubLLMProvider
from app.services.validator import (
    STRUCTURED_TAXONOMY_CATEGORIES,
    FOUNDATIONAL_TAXONOMY_CATEGORIES,
    normalize_category_to_taxonomy,
    validate_skill_category,
    validate_skill_name,
    validate_skill_definition,
    validate_seniority_proficiency_alignment,
    validate_generated_skill_item,
    validate_generated_framework_output,
    resolve_proficiency,
)
from app.services.vertical_mapping import (
    SENIORITY_LADDER,
    VERTICAL_PROFICIENCY_MATRIX,
    calibrate_vertical_proficiency,
    get_vertical_proficiency_ladder,
    build_role_vertical_progression,
    build_skill_vertical_progression,
)
from app.services.framework_generator import generate_role_framework


@pytest.fixture
def client():
    return TestClient(app)


# ===========================================================================
# 1. AI GENERATION -> TAXONOMY CONFORMANCE TESTS
# ===========================================================================

def test_structured_taxonomy_categories_defined():
    """Verify official structured taxonomy categories are registered and complete."""
    expected_categories = {
        "Programming & Query Languages",
        "Frameworks & Technologies",
        "Software & Platforms",
        "Tools & Applications",
        "Technical Methods",
        "Industry Knowledge",
    }
    assert expected_categories.issubset(set(STRUCTURED_TAXONOMY_CATEGORIES))


def test_normalize_category_to_taxonomy():
    """Verify raw or synonymous AI categories map cleanly into structured taxonomy."""
    test_cases = [
        ("programming", "Programming & Query Languages"),
        ("coding", "Programming & Query Languages"),
        ("query language", "Programming & Query Languages"),
        ("database", "Programming & Query Languages"),
        ("framework", "Frameworks & Technologies"),
        ("technologies", "Frameworks & Technologies"),
        ("software", "Software & Platforms"),
        ("platform", "Software & Platforms"),
        ("cloud infrastructure", "Software & Platforms"),
        ("operating systems", "Software & Platforms"),
        ("tools", "Tools & Applications"),
        ("analytics", "Tools & Applications"),
        ("observability", "Tools & Applications"),
        ("technical methods", "Technical Methods"),
        ("quality & testing", "Technical Methods"),
        ("core domain", "Industry Knowledge"),
        ("domain & functional", "Industry Knowledge"),
        ("business analysis", "Industry Knowledge"),
        ("communication", "Communication"),
        ("workplace skills", "Workplace Skills"),
    ]
    for raw_input, expected in test_cases:
        actual = normalize_category_to_taxonomy(raw_input)
        assert actual == expected, f"Failed for '{raw_input}': got '{actual}', expected '{expected}'"


def test_llm_skill_schema_enforces_structured_taxonomy():
    """Verify LLMSkillItemSchema normalizes categories to the structured taxonomy."""
    item = LLMSkillItemSchema(
        skill_name="Docker Containerization",
        skill_category="tools",
        definition="Package and containerize microservices for deployment.",
        required_proficiency=3,
    )
    assert item.skill_category == "Tools & Applications"

    item2 = LLMSkillItemSchema(
        skill_name="React",
        skill_category="framework",
        definition="Build reactive web applications using functional components.",
        required_proficiency=3,
    )
    assert item2.skill_category == "Frameworks & Technologies"


def test_validate_skill_category_conformance():
    """Verify validate_skill_category enforces canonical taxonomy categories."""
    assert validate_skill_category("Python", "programming") == "Programming & Query Languages"
    assert validate_skill_category("Kubernetes", "tools") == "Tools & Applications"
    assert validate_skill_category("FastAPI", "framework") == "Frameworks & Technologies"


# ===========================================================================
# 2. VALIDATION ENGINE TESTS
# ===========================================================================

def test_validate_skill_name_accuracy():
    """Verify skill name validation rejects generic placeholders and role repetitions."""
    # Valid names
    ok, err = validate_skill_name("REST API Design", "Backend Developer")
    assert ok is True and err is None

    # Trivial repetitions of role
    ok, err = validate_skill_name("Backend Developer", "Backend Developer")
    assert ok is False
    assert "repeats the searched job title" in err

    # Generic placeholders
    ok, err = validate_skill_name("Core Domain Execution", "Data Analyst")
    assert ok is False
    assert "generic placeholder" in err.lower()

    ok, err = validate_skill_name("Problem Solving & Root-Cause Analysis", "Data Analyst")
    assert ok is False
    assert "generic placeholder" in err.lower()


def test_validate_skill_definition_safety():
    """Verify skill definition validation rejects fake links, approvals, or stats."""
    # Valid definition
    ok, err = validate_skill_definition(
        "Design, deploy, and maintain containerized workloads across Kubernetes clusters.",
        "Kubernetes",
    )
    assert ok is True and err is None

    # Too short
    ok, err = validate_skill_definition("Short def", "Kubernetes")
    assert ok is False
    assert "too short" in err.lower()

    # Rejection of hallucinated URLs
    ok, err = validate_skill_definition(
        "Learn more at https://example.com/k8s documentation and guidelines.",
        "Kubernetes",
    )
    assert ok is False
    assert "unsupported external citations" in err.lower()

    # Rejection of fabricated approvals
    ok, err = validate_skill_definition(
        "Verified requirement under APR-998127 for enterprise cloud operations.",
        "Kubernetes",
    )
    assert ok is False
    assert "fabricated approval codes" in err.lower()

    # Rejection of fake percentage claims
    ok, err = validate_skill_definition(
        "Used by 92% of Fortune 500 companies in production cloud setups.",
        "Kubernetes",
    )
    assert ok is False
    assert "unsupported external citations" in err.lower()


def test_validate_generated_skill_item_filters_non_skills():
    """Verify validate_generated_skill_item blocks job requirements masquerading as skills."""
    # Hiring requirements (not skills)
    is_valid, errors = validate_generated_skill_item(
        {
            "skill_name": "5+ Years Python Experience",
            "skill_category": "Programming & Query Languages",
            "definition": "Mandatory prior professional programming experience in Python.",
            "required_proficiency": 3,
        },
        role_name="Python Developer",
    )
    assert is_valid is False
    assert any("hiring requirement" in e.lower() for e in errors)


def test_validate_generated_framework_output():
    """Verify validate_generated_framework_output validates complete framework coherence."""
    valid_framework = {
        "role_summary": {
            "role_name": "Cloud DevOps Engineer",
            "seniority": "Senior",
            "experience_level": "Experienced",
        },
        "framework": [
            {
                "skill_name": "Kubernetes",
                "skill_category": "Software & Platforms",
                "definition": "Deploy and manage containerized applications with Helm charts.",
                "required_proficiency": 4,
            },
            {
                "skill_name": "Terraform",
                "skill_category": "Tools & Applications",
                "definition": "Provision immutable multi-cloud infrastructure with state locking.",
                "required_proficiency": 4,
            },
            {
                "skill_name": "CI/CD Pipeline Design",
                "skill_category": "Technical Methods",
                "definition": "Build automated test and deployment pipelines in GitHub Actions.",
                "required_proficiency": 4,
            },
            {
                "skill_name": "Python Scripting",
                "skill_category": "Programming & Query Languages",
                "definition": "Automate operational workflows and cloud infrastructure hooks.",
                "required_proficiency": 3,
            },
        ],
    }
    result = validate_generated_framework_output(valid_framework)
    assert result["is_valid"] is True
    assert result["valid_skills_count"] == 4
    assert result["taxonomy_conformance"] is True
    assert len(result["errors"]) == 0


# ===========================================================================
# 3. VERTICAL PROFICIENCY MAPPING (L1 Junior to Senior Levels)
# ===========================================================================

def test_vertical_seniority_ladder():
    """Verify the seniority ladder orders levels from Fresher/Junior to Executive."""
    ladder = SENIORITY_LADDER
    assert len(ladder) == 8
    assert ladder[0]["code"] == "FRESHER"
    assert ladder[1]["code"] == "JUNIOR"
    assert ladder[2]["code"] == "MID"
    assert ladder[3]["code"] == "SENIOR"
    assert ladder[4]["code"] == "LEAD"
    assert ladder[7]["code"] == "EXECUTIVE"


def test_vertical_proficiency_matrix():
    """Verify all 5 vertical proficiency levels contain distinct autonomy and descriptors."""
    matrix = VERTICAL_PROFICIENCY_MATRIX
    assert len(matrix) == 5

    # L1: Junior Entry
    assert matrix[1]["name"] == "Awareness"
    assert "Guided" in matrix[1]["autonomy_scope"]
    assert "Junior" in matrix[1]["seniority_tier"]

    # L2: Junior / Developing
    assert matrix[2]["name"] == "Foundational"
    assert "Routine" in matrix[2]["autonomy_scope"]

    # L3: Mid-Level
    assert matrix[3]["name"] == "Competent"
    assert "Autonomous" in matrix[3]["autonomy_scope"]

    # L4: Senior
    assert matrix[4]["name"] == "Advanced"
    assert "Technical Leadership" in matrix[4]["autonomy_scope"]

    # L5: Principal / Executive
    assert matrix[5]["name"] == "Expert"
    assert "Enterprise Strategy" in matrix[5]["autonomy_scope"]


def test_calibrate_vertical_proficiency():
    """Verify proficiency calibration vertically maps levels from Junior to Senior."""
    # Junior / Fresher: mapped to L1/L2
    _, lvl_fresher = calibrate_vertical_proficiency(4, experience_level="Fresher", skill_category="Programming")
    assert lvl_fresher == 2

    _, lvl_tool_fresher = calibrate_vertical_proficiency(3, experience_level="Fresher", skill_category="Tools & Applications")
    assert lvl_tool_fresher == 1

    _, lvl_junior = calibrate_vertical_proficiency(3, seniority="Junior", skill_category="Programming")
    assert lvl_junior in (1, 2)

    # Mid-Level: mapped to L3
    _, lvl_mid = calibrate_vertical_proficiency(2, seniority="Mid-level")
    assert lvl_mid == 3

    # Senior: mapped to L4
    _, lvl_senior = calibrate_vertical_proficiency(3, seniority="Senior")
    assert lvl_senior == 4

    # Lead / Principal: mapped to L4 or L5
    _, lvl_lead = calibrate_vertical_proficiency(4, seniority="Lead")
    assert lvl_lead >= 4

    _, lvl_principal = calibrate_vertical_proficiency(4, seniority="Principal")
    assert lvl_principal == 5


def test_build_role_vertical_progression():
    """Verify build_role_vertical_progression generates full progression ladder across seniority tiers."""
    sample_skills = [
        {"skill_name": "Python", "skill_category": "Programming & Query Languages", "base_proficiency": 3},
        {"skill_name": "SQL", "skill_category": "Programming & Query Languages", "base_proficiency": 3},
        {"skill_name": "Git", "skill_category": "Tools & Applications", "base_proficiency": 2},
    ]
    progression = build_role_vertical_progression("Python Developer", sample_skills)
    assert progression["role_name"] == "Python Developer"
    tiers = progression["vertical_progression_ladder"]
    assert len(tiers) == 4

    junior_tier = next(t for t in tiers if t["seniority"] == "Junior")
    senior_tier = next(t for t in tiers if t["seniority"] == "Senior")

    # Python proficiency for Junior vs Senior
    junior_py = next(s for s in junior_tier["skills"] if s["skill_name"] == "Python")
    senior_py = next(s for s in senior_tier["skills"] if s["skill_name"] == "Python")

    assert junior_py["required_proficiency"] <= 2
    assert senior_py["required_proficiency"] >= 4
    assert "Guided" in junior_py["autonomy_scope"] or "Supervised" in junior_py["autonomy_scope"] or "Routine" in junior_py["autonomy_scope"]
    assert "Leadership" in senior_py["autonomy_scope"] or "Design" in senior_py["autonomy_scope"]


def test_build_skill_vertical_progression_sql():
    """Verify build_skill_vertical_progression returns L1 through L5 for SQL."""
    prog = build_skill_vertical_progression("SQL")
    assert prog["skill_name"] == "SQL"
    assert len(prog["vertical_levels"]) == 5
    assert prog["vertical_levels"][0]["level"] == 1
    assert prog["vertical_levels"][4]["level"] == 5
    assert len(prog["vertical_levels"][0]["skill_specific_outcomes"]) > 0


# ===========================================================================
# 4. API ENDPOINT VERIFICATION TESTS
# ===========================================================================

def test_api_vertical_mapping_specification(client: TestClient):
    """GET /api/v1/taxonomy/vertical-mapping returns complete specification."""
    resp = client.get("/api/v1/taxonomy/vertical-mapping")
    assert resp.status_code == 200
    data = resp.json()
    assert "seniority_ladder" in data
    assert "vertical_levels" in data
    assert len(data["vertical_levels"]) == 5


def test_api_vertical_mapping_ladder(client: TestClient):
    """GET /api/v1/taxonomy/vertical-mapping/ladder returns the 5 levels."""
    resp = client.get("/api/v1/taxonomy/vertical-mapping/ladder")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["levels"]) == 5
    assert data["levels"][0]["level"] == 1
    assert data["levels"][0]["name"] == "Awareness"


def test_api_vertical_mapping_role(client: TestClient):
    """GET /api/v1/taxonomy/vertical-mapping/role returns progression ladder for requested role."""
    resp = client.get("/api/v1/taxonomy/vertical-mapping/role?role=Software+Development+Engineer")
    assert resp.status_code == 200
    data = resp.json()
    assert data["role_name"] == "Software Development Engineer"
    assert "vertical_progression_ladder" in data
    assert len(data["vertical_progression_ladder"]) == 4


def test_api_vertical_mapping_skill(client: TestClient):
    """GET /api/v1/taxonomy/vertical-mapping/skill/{skill_id} returns L1-L5 breakdown."""
    resp = client.get("/api/v1/taxonomy/vertical-mapping/skill/S001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["skill_id"] == "S001"
    assert len(data["vertical_levels"]) == 5


def test_api_vertical_mapping_calibrate(client: TestClient):
    """POST /api/v1/taxonomy/vertical-mapping/calibrate calibrates skills for Junior vs Senior."""
    payload_junior = {
        "seniority": "Junior",
        "experience_level": "Experienced",
        "skills": [
            {"skill_name": "Python", "base_proficiency": 3, "skill_category": "Programming & Query Languages"},
            {"skill_name": "Git", "base_proficiency": 2, "skill_category": "Tools & Applications"},
        ],
    }
    resp_jr = client.post("/api/v1/taxonomy/vertical-mapping/calibrate", json=payload_junior)
    assert resp_jr.status_code == 200
    data_jr = resp_jr.json()
    assert data_jr["calibrated_skills"][0]["calibrated_proficiency"] in (1, 2)

    payload_senior = {
        "seniority": "Senior",
        "experience_level": "Experienced",
        "skills": [
            {"skill_name": "Python", "base_proficiency": 3, "skill_category": "Programming & Query Languages"},
            {"skill_name": "Git", "base_proficiency": 2, "skill_category": "Tools & Applications"},
        ],
    }
    resp_sr = client.post("/api/v1/taxonomy/vertical-mapping/calibrate", json=payload_senior)
    assert resp_sr.status_code == 200
    data_sr = resp_sr.json()
    assert data_sr["calibrated_skills"][0]["calibrated_proficiency"] >= 4


def test_api_validate_skills(client: TestClient):
    """POST /api/v1/taxonomy/validate-skills validates complete framework structure."""
    payload = {
        "canonical_role": "Backend Developer",
        "role_summary": {"role_name": "Backend Developer", "seniority": "Mid-level"},
        "framework": [
            {
                "skill_name": "Python",
                "skill_category": "Programming & Query Languages",
                "definition": "Write clean, idiomatic asynchronous Python code for APIs.",
                "required_proficiency": 3,
            },
            {
                "skill_name": "FastAPI",
                "skill_category": "Frameworks & Technologies",
                "definition": "Implement typed REST endpoints with automatic OpenAPI validation.",
                "required_proficiency": 3,
            },
            {
                "skill_name": "PostgreSQL",
                "skill_category": "Programming & Query Languages",
                "definition": "Design relational database schemas and optimize query indexes.",
                "required_proficiency": 3,
            },
            {
                "skill_name": "Docker",
                "skill_category": "Tools & Applications",
                "definition": "Build reproducible multi-stage container images for deployment.",
                "required_proficiency": 3,
            },
        ],
    }
    resp = client.post("/api/v1/taxonomy/validate-skills", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_valid"] is True
    assert data["taxonomy_conformance"] is True
    assert data["valid_skills_count"] == 4


# ===========================================================================
# 5. END-TO-END FRAMEWORK GENERATION INTEGRATION
# ===========================================================================

def test_e2e_framework_generation_vertical_mapping_and_taxonomy(client: TestClient):
    """Verify framework generation includes structured taxonomy and vertical progression."""
    resp = client.post(
        "/api/v1/frameworks/generate",
        json={"job_role": "Software Engineer", "seniority": "Senior"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"

    # 1. Structured Taxonomy Conformance
    framework_rows = body["framework"]
    for row in framework_rows:
        cat = row["skill_category"]
        assert cat in STRUCTURED_TAXONOMY_CATEGORIES or cat in FOUNDATIONAL_TAXONOMY_CATEGORIES, (
            f"Skill '{row['skill_name']}' has category '{cat}' which does not conform to structured taxonomy."
        )

    # 2. Validation Metadata
    assert "validation" in body
    assert body["validation"]["taxonomy_conformance"] is True
    assert body["validation"]["vertical_mapping_applied"] is True

    # 3. Vertical Progression Ladder Included
    assert "vertical_progression" in body
    ladder = body["vertical_progression"]["vertical_progression_ladder"]
    assert len(ladder) == 4
    senior_tier = next(t for t in ladder if t["seniority"] == "Senior")
    assert len(senior_tier["skills"]) > 0

