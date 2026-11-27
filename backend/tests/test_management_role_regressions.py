from pathlib import Path
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.importer import run_import
from app.services.canonical_role_engine import resolve_role_input
from app.services.kb_retrieval import search_roles_expanded
from app.services.framework_generator import generate_role_framework

@pytest.fixture(scope="module")
def catalog():
    engine=create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        run_import(db, Path(__file__).resolve().parents[1]/'data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx')
        yield db
    engine.dispose()

@pytest.mark.parametrize('query,expected',[
 ('CHRO','Chief Human Resources Officer'),('CFO','Chief Financial Officer'),('CEO','Chief Executive Officer'),('CTO','Chief Technology Officer'),
 ('CA','Chartered Accountant'),('Chartered Accountant','Chartered Accountant'),('Accountant','Accountant'),('HRBP','Human Resources Business Partner'),('SDE','Software Development Engineer'),
 ('Backend Developer','Backend Developer'),('Python Developer','Python Developer'),('Clinical Data Analyst','Clinical Data Analyst'),('Electrical Engineer','Electrical Engineer'),('Video Editor','Video Editor')])
def test_identity_is_exact_or_explicit_alias(catalog,query,expected):
    res=resolve_role_input(catalog,query)
    if res['status']=='ambiguous' and query=='Backend Developer':
        assert all(c['canonical_title']==expected for c in res['candidates'])
        return
    assert res['canonical_title']==expected
    assert res['status'] in ('exact','unambiguous')
    search=search_roles_expanded(catalog,query)
    assert search['results'][0]['role_name']==expected
    if query!='Video Editor': assert all(r['role_name']!='Video Editor' for r in search['results'])

@pytest.mark.parametrize(("title", "skill"), [
    ("plumber", "Pipe Pressure Testing"),
    ("Elevator Mechanic", "Elevator Brake Inspection"),
    ("xqzv739_unknown", None),
])
def test_unlisted_roles_use_provider_without_context(catalog, title, skill):
    from unittest.mock import Mock
    from fastapi import HTTPException
    from sqlalchemy import func, select
    from app.ai.provider import GeneratedSkillProposal, RoleGenerationOutput
    from app.models import GeneratedFramework

    provider = Mock()
    proposals = [GeneratedSkillProposal(
        skill, "Technical Methods", "Inspect and test equipment under safe procedures.", "Competent", 3,
    )] * 2 if skill else []
    provider.generate_role_framework.return_value = RoleGenerationOutput(
        "Separate Provider Title", "Skilled Trades", "Construction", "test", "test", [], proposals,
    )
    assert resolve_role_input(catalog, title)["status"] == "unknown"
    count = select(func.count()).select_from(GeneratedFramework)
    before = catalog.scalar(count)
    if not skill:
        with pytest.raises(HTTPException, match="No usable competencies") as error:
            generate_role_framework(catalog, job_role=title, llm_provider=provider)
        assert error.value.code == "unknown_role"
        assert catalog.scalar(count) == before
    else:
        result = generate_role_framework(catalog, job_role=title, llm_provider=provider)
        assert result["role_summary"]["role_name"] == title
        assert result["validation"]["codes"] == ["unknown_role", "insufficient_evidence"]
        assert result["framework"][0]["validation_status"] == "Needs Review"
        assert result["framework"][0]["approval_id"] is None
    assert provider.generate_role_framework.call_args.args[0].allow_unverified_proposals


def test_pm_requires_choice_and_invalid_id_is_rejected(catalog):
    assert resolve_role_input(catalog,'PM')['status']=='ambiguous'
    assert generate_role_framework(catalog,job_role='PM')['status']=='clarification_needed'
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc:
        generate_role_framework(catalog,job_role='CHRO',canonical_role_id='FAKE-ID')
    assert exc.value.status_code==422


def test_official_framework_keeps_levels_ids_and_has_no_injected_lsrw(catalog):
    from sqlalchemy import select
    from app.models import RoleSkillMapping
    source={m.pixel_id:m.required_level for m in catalog.scalars(select(RoleSkillMapping).where(RoleSkillMapping.role_id=='R001',RoleSkillMapping.lifecycle_status=='Active'))}
    result=generate_role_framework(catalog,job_role='Financial Data Analyst',experience_level='Fresher')
    assert result['status']=='ok'
    assert result['role_summary']['canonical_role_id']=='OFFICIAL-R001'
    assert len(result['framework'])==12
    assert not {'Listening','Speaking','Reading','Writing'} & {r['skill_name'] for r in result['framework']}
    assert {r['pixel_id']:r['required_proficiency'] for r in result['framework']}==source


def test_selected_official_id_disambiguates_and_is_preserved(catalog):
    res=generate_role_framework(catalog,job_role='Backend Developer',canonical_role_id='OFFICIAL-R004')
    assert res['status']=='ok'
    assert res['role_summary']['canonical_role_id']=='OFFICIAL-R004'
    assert all(r.get('source_role_id')=='R004' for r in res['framework'])


def test_unavailable_supported_evidence_does_not_become_related_occupation(catalog):
    from fastapi import HTTPException
    from app.ai.provider import StubLLMProvider,RoleGenerationInput
    with pytest.raises(HTTPException) as e:
        StubLLMProvider().generate_role_framework(RoleGenerationInput(job_role='Unconfigured Quantum Flux Engineer'))
    assert e.value.status_code==503


def test_synthetic_demo_postings_cannot_become_market_evidence(catalog):
    from app.services.market_research import seed_priority_market_jds,research_role_jd_evidence
    from app.services.market_analytics import analyze_market_trends
    from datetime import date
    seed_priority_market_jds(catalog)
    research=research_role_jd_evidence(catalog,role_name='SEO Analyst',industry='Cross-Industry',geography='Global',start_date=date(2025,11,1),end_date=date(2026,10,31))
    assert research['total_postings']==0
    assert research['discovered_skills']==[]
    metrics=analyze_market_trends(catalog,role_name='SEO Analyst',industry='Cross-Industry',geography='Global',start_date=date(2025,11,1),end_date=date(2026,10,31),skill_names=['On-Page SEO'],min_sample_size=30)
    assert metrics['evidence']['unique_postings']==0 if 'evidence' in metrics else metrics['unique_postings']==0


def test_concurrent_canonical_seed_is_atomic(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from sqlalchemy import create_engine, select, func
    from sqlalchemy.orm import Session
    from app.database import Base
    from app.models import RoleAbbreviationMapping
    from app.services.canonical_role_engine import ensure_canonical_abbreviations_seeded, STANDARD_ABBREVIATION_SEEDS
    engine=create_engine("sqlite:///"+str(tmp_path/"concurrent.sqlite"),connect_args={"check_same_thread":False})
    Base.metadata.create_all(engine)
    def seed(_):
        with Session(engine) as db:
            ensure_canonical_abbreviations_seeded(db);db.commit()
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(seed,range(8)))
    with Session(engine) as db:assert db.scalar(select(func.count()).select_from(RoleAbbreviationMapping))==len(__import__("json").loads(__import__("app.services.role_taxonomy_store",fromlist=["DATA_PATH"]).DATA_PATH.read_text())["roles"])
    engine.dispose()


@pytest.mark.parametrize(("query", "title", "seniority"), [
    ("SR Python Dev", "Senior Python Developer", "Senior"),
    ("Sr. Python Developer", "Senior Python Developer", "Senior"),
    ("JR Java Dev", "Junior Java Developer", "Junior"),
    ("SDE I", "Software Development Engineer I", "Junior"),
    ("SDE II", "Software Development Engineer II", "Mid-level"),
    ("SWE", "Software Engineer", "Mid-level"),
    ("Fullstack Dev", "Full Stack Developer", "Mid-level"),
])
def test_sprint_role_short_forms(catalog, query, title, seniority):
    resolved = resolve_role_input(catalog, query)
    assert resolved["canonical_title"] == title
    assert resolved["seniority"] == seniority
    assert search_roles_expanded(catalog, query)["resolution"]["canonical_role_id"] == resolved["canonical_role_id"]


def test_ai_ml_title_has_its_own_database_identity(catalog):
    from sqlalchemy import select
    from app.models import RoleAbbreviationMapping
    result=resolve_role_input(catalog,"AI/ML Engineer")
    assert result["canonical_title"]=="AI/ML Engineer"
    assert catalog.scalar(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id==result["canonical_role_id"])) is not None
    assert result["canonical_role_id"]!=resolve_role_input(catalog,"Machine Learning Engineer")["canonical_role_id"]


def test_confirmed_sde_grade_survives_generation(catalog):
    resolved = resolve_role_input(catalog, "SDE I")
    result = generate_role_framework(
        catalog,
        job_role=resolved["canonical_title"],
        original_query="SDE I",
        canonical_role_id=resolved["canonical_role_id"],
    )
    assert result["role_summary"]["canonical_role_id"] == resolved["canonical_role_id"]
    assert result["role_summary"]["seniority"] == "Junior"
