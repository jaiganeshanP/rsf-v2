"""Comprehensive test suite for Universal Role Intelligence, Specializations, and Role-Specific Fallbacks."""

import pytest
from app.ai.provider import StubLLMProvider, RoleGenerationInput
from app.services.role_specialization import get_role_specializations, is_broad_role
from app.services.kb_retrieval import search_roles_expanded
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

TARGET_16_ROLES = [
    "Full Stack Developer",
    "Python Full Stack Developer",
    "Java Full Stack Developer",
    "Laravel Full Stack Developer",
    "MERN Stack Developer",
    "2D Animator",
    "3D Animator",
    "SEO Analyst",
    "Data Analyst",
    "AI Engineer",
    "Machine Learning Engineer",
    "Medical Coder",
    "Production Engineer",
    "Quality Analyst",
    "UI/UX Designer",
    "Freelance Video Editor",
]

NON_DATA_ROLES = [
    "2D Animator",
    "3D Animator",
    "Medical Coder",
    "Freelance Video Editor",
    "Production Engineer",
    "UI/UX Designer",
]


def test_all_16_target_roles_generate_role_specific_skills():
    provider = StubLLMProvider()
    for role in TARGET_16_ROLES:
        out = provider.generate_role_framework(RoleGenerationInput(job_role=role))
        assert out.canonical_role
        assert len(out.skills) >= 8, f"Role {role} should have at least 8 specific skills."
        skill_names = {s.skill_name for s in out.skills}
        if role in NON_DATA_ROLES:
            assert "SQL" not in skill_names, f"{role} should NEVER include SQL!"
            assert "Microsoft Excel" not in skill_names, f"{role} should NEVER include Excel!"


def test_full_stack_specialization_decomposition():
    assert is_broad_role("Full Stack Developer")
    assert is_broad_role("fullstack")
    specs = get_role_specializations("Full Stack Developer")
    assert specs is not None
    spec_roles = [s["role_name"] for s in specs["specializations"]]
    assert "Python Full Stack Developer" in spec_roles
    assert "Java Full Stack Developer" in spec_roles
    assert "MERN Stack Developer" in spec_roles
    assert "Laravel Full Stack Developer" in spec_roles


def test_animator_specialization_decomposition():
    assert is_broad_role("Animator")
    specs = get_role_specializations("Animator")
    assert specs is not None
    spec_roles = [s["role_name"] for s in specs["specializations"]]
    assert "2D Animator" in spec_roles
    assert "3D Animator" in spec_roles


def test_unlisted_offline_roles_fail_clearly_without_inventing_competencies():
    from fastapi import HTTPException
    import pytest
    provider=StubLLMProvider()
    for title in ("Traditional Landscape Painter","Pediatric Phlebotomist"):
        with pytest.raises(HTTPException) as exc:provider.generate_role_framework(RoleGenerationInput(job_role=title))
        assert exc.value.status_code==503
        assert "approved role template" in exc.value.detail
