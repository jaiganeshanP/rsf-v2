from app.services.skill_normalizer import (
    compute_resume_hash,
    deduplicate_skills,
    resolve_canonical_skill,
)


def test_deduplicate_skills_aliases_and_case():
    raw = ["python", "Python3", "py", "reactjs", "React.js", "k8s", "Kubernetes"]
    assert deduplicate_skills(raw) == ["Python", "React", "Kubernetes"]


def test_distinct_skills_are_never_merged():
    raw = ["Java", "JavaScript", "SQL", "PostgreSQL", "React", "React Native"]
    assert deduplicate_skills(raw) == [
        "Java",
        "JavaScript",
        "SQL",
        "PostgreSQL",
        "React",
        "React Native",
    ]


def test_compound_skill_decomposition():
    raw = ["Python / FastAPI", "HTML, CSS & JS"]
    assert deduplicate_skills(raw) == ["Python", "FastAPI", "HTML", "CSS", "JavaScript"]


def test_resume_hash_is_deterministic():
    assert compute_resume_hash(b"sample-cv") == compute_resume_hash(b"sample-cv")
    assert compute_resume_hash(b"sample-cv-1") != compute_resume_hash(b"sample-cv-2")
    assert resolve_canonical_skill("  postgres  ") == "PostgreSQL"
