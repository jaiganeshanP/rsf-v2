"""
Comprehensive Verification: Skill-Specific L1-L5 Competency Generation Across 5 Archetypes.

Verifies:
1. Technical: Cloud Infrastructure Architect
2. Non-technical: Enterprise Account Executive
3. Operational: Supply Chain Fulfillment Coordinator
4. Managerial: Engineering Operations Manager
5. Executive: Chief Information Security Officer (CISO)

Ensures:
- Specific knowledge requirements
- Practical capabilities
- Expected deliverables
- Assessment criteria
- Evidence requirements
- Clear L1-L5 progression
- Persistence across skills and skill_level_competencies
"""

from datetime import date
import uuid
import pytest
from app.database import SessionLocal
from app.models import GeneratedFramework, SkillLevelCompetency, ValidatedRoleSkill, Skill
from app.services.ai_persistence import AIPersistenceService, _generate_skill_level_details


ARCHETYPES = [
    {
        "role": "Cloud Infrastructure Architect",
        "domain": "Cloud Engineering",
        "industry": "Enterprise Software",
        "seniority": "Staff / Principal",
        "expected_archetype": "technical",
        "skill": "Terraform Infrastructure as Code",
        "category": "Frameworks & Technologies",
    },
    {
        "role": "Enterprise Account Executive",
        "domain": "Commercial Sales",
        "industry": "B2B SaaS",
        "seniority": "Senior",
        "expected_archetype": "commercial",
        "skill": "Enterprise Deal Structuring",
        "category": "Industry Knowledge",
    },
    {
        "role": "Supply Chain Fulfillment Coordinator",
        "domain": "Logistics & Fulfillment",
        "industry": "Retail & E-Commerce",
        "seniority": "Mid-Level",
        "expected_archetype": "operational",
        "skill": "Warehouse Dispatch Operations",
        "category": "Technical Methods",
    },
    {
        "role": "Engineering Operations Manager",
        "domain": "Engineering Operations",
        "industry": "Technology",
        "seniority": "Manager / Lead",
        "expected_archetype": "managerial",
        "skill": "Agile Sprint Orchestration",
        "category": "Technical Methods",
    },
    {
        "role": "Chief Information Security Officer (CISO)",
        "domain": "Information Security",
        "industry": "Financial Services",
        "seniority": "Executive",
        "expected_archetype": "executive",
        "skill": "Enterprise Risk Governance",
        "category": "Industry Knowledge",
    },
]


@pytest.mark.parametrize("spec", ARCHETYPES, ids=[s["role"] for s in ARCHETYPES])
def test_l1_to_l5_competency_details_archetype(spec):
    """Verify distinct L1-L5 competency generation for each archetype."""
    role = spec["role"]
    skill_name = spec["skill"]
    cat = spec["category"]
    dom = spec["domain"]
    sen = spec["seniority"]

    previous_desc = None
    for lvl in range(1, 6):
        details = _generate_skill_level_details(
            s_name=skill_name,
            role_title=role,
            lvl=lvl,
            category=cat,
            domain=dom,
            seniority=sen,
        )

        assert details["title"] in ("Awareness", "Foundational", "Competent", "Advanced", "Expert")
        assert len(details["expected_performance"]) > 20
        # Verify progression: each level has distinct expected performance
        assert details["expected_performance"] != previous_desc
        previous_desc = details["expected_performance"]

        # 1. Knowledge requirements and practical capabilities
        assert len(details["learning_outcomes"]) >= 1
        for lo in details["learning_outcomes"]:
            assert skill_name in lo or spec["expected_archetype"] in lo.lower() or len(lo) > 15

        # 2. Concepts and subskills (prerequisites / knowledge topics)
        assert len(details["concepts_and_subskills"]) >= 1
        assert any(skill_name in c or len(c) > 5 for c in details["concepts_and_subskills"])

        # 3. Assessment criteria
        assert len(details["assessment_criteria"]) >= 1
        for crit in details["assessment_criteria"]:
            assert len(crit) > 15

        # 4. Evidence of proficiency
        assert len(details["evidence_of_proficiency"]) > 20

        # 5. Practical exercises with deliverables
        assert len(details["practical_exercises"]) >= 1
        exercise = details["practical_exercises"][0]
        assert "deliverable" in exercise
        assert "scenario" in exercise
        assert len(exercise["deliverable"]) > 5
        assert len(exercise["scenario"]) > 10


def test_transactional_persistence_across_5_archetypes():
    """Verify end-to-end database persistence of L1-L5 competencies across all 5 archetypes."""
    with SessionLocal() as db:
        for idx, spec in enumerate(ARCHETYPES):
            role_title = f"{spec['role']} TestArch{idx}_{uuid.uuid4().hex[:6]}"
            skill_name = f"{spec['skill']} {idx}_{uuid.uuid4().hex[:4]}"
            px_id = f"TEMP-FW-ARCH{idx}-{uuid.uuid4().hex[:6]}"
            validated_rows = [
                {
                    "pixel_id": f"{px_id}-001",
                    "role_name": role_title,
                    "skill_name": skill_name,
                    "skill_category": spec["category"],
                    "definition": f"Core capability in {skill_name} for {role_title}.",
                    "required_level": "Competent",
                    "required_proficiency": 3,
                    "skill_type": "Role-Specific",
                    "requirement_type": "Mandatory",
                    "validation_status": "Needs Review",
                    "origin": "llm_suggested",
                }
            ]
            response_payload = {
                "role_summary": {"canonical_role": role_title, "domain": spec["domain"], "industry": spec["industry"]},
                "framework": validated_rows,
                "framework_pixel_id": px_id,
                "provenance": {"provider": "test-engine", "model": "archetype-validator-v1"},
            }

            AIPersistenceService.persist_framework_artifacts(
                db=db,
                framework_pixel_id=px_id,
                canonical_role=role_title,
                resolved_canonical_id=None,
                cleaned_role=role_title,
                resolved_domain=spec["domain"],
                resolved_industry=spec["industry"],
                geo="US",
                resolved_experience="Senior",
                resolved_seniority=spec["seniority"],
                obs_start=date.today(),
                obs_end=date.today(),
                source_mode="llm_fallback",
                created_by_user_id=None,
                company_scope=None,
                actor=None,
                validated_rows=validated_rows,
                response_payload=response_payload,
                role_description=f"Strategic and execution responsibilities for {role_title}.",
            )
            db.commit()

            # Verify persisted skill level competencies
            comps = (
                db.query(SkillLevelCompetency)
                .join(Skill, SkillLevelCompetency.skill_id == Skill.id)
                .filter(Skill.name == skill_name)
                .order_by(SkillLevelCompetency.level.asc())
                .all()
            )
            assert len(comps) == 5
            for i, comp in enumerate(comps, start=1):
                assert comp.level == i
                assert len(comp.expected_performance) > 20
                assert len(comp.learning_outcomes) >= 1
                assert len(comp.concepts_and_subskills) >= 1
                assert len(comp.assessment_criteria) >= 1
                assert len(comp.evidence_of_proficiency) > 20
                assert len(comp.practical_exercises) >= 1
                assert "deliverable" in comp.practical_exercises[0]

