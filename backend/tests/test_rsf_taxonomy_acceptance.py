"""New brief acceptance: identity must come from records, not generated strings."""
from pathlib import Path
import pytest
from sqlalchemy import create_engine,select,func
from sqlalchemy.orm import Session
from app.database import Base
from app.importer import run_import
from app.models import RoleAbbreviationMapping,RoleAlias,SeniorityLevel
from app.services.canonical_role_engine import resolve_role_input

@pytest.fixture(scope="module")
def taxonomy():
    engine=create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        run_import(db,Path(__file__).resolve().parents[1]/"data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx")
        yield db
    engine.dispose()

MATCHES=[
("SR Python Dev","Senior Python Developer"),("Sr. Python Dev","Senior Python Developer"),("Senior Python Developer","Senior Python Developer"),("sr python developer","Senior Python Developer"),
("JR Java Dev","Junior Java Developer"),("Jr. Java Developer","Junior Java Developer"),("Jr. SDE","Junior Software Development Engineer"),("junior sde","Junior Software Development Engineer"),
("SDE 1","Software Development Engineer I"),("SDE I","Software Development Engineer I"),("SDE II","Software Development Engineer II"),("sde 2","Software Development Engineer II"),("sde1","Software Development Engineer I"),("sde-2","Software Development Engineer II"),
("Fullstack Dev","Full Stack Developer"),("Full Stack Engineer","Full Stack Developer"),("full stack dev","Full Stack Developer"),("FULLSTACK DEVELOPER","Full Stack Developer"),
("SWE","Software Engineer"),("software eng","Software Engineer"),("QA Automation","QA Automation Engineer"),("qa automation eng","QA Automation Engineer"),
("AI/ML Engineer","AI/ML Engineer"),("ai / ml engineer","AI/ML Engineer"),("HRBP","Human Resources Business Partner"),("hr business partner","Human Resources Business Partner"),
("CFO","Chief Financial Officer"),("c.f.o.","Chief Financial Officer"),("cf0","Chief Financial Officer"),("chief finacial officer","Chief Financial Officer"),
("CTO","Chief Technology Officer"),("c.t.o.","Chief Technology Officer"),("CEO","Chief Executive Officer"),("c.e.o.","Chief Executive Officer"),
("CHRO","Chief Human Resources Officer"),("CA","Chartered Accountant"),("chartered accountant","Chartered Accountant"),
("Python Developer","Python Developer"),("python developer","Python Developer"),("PYTHON DEVELOPER","Python Developer"),
("Junior Python Developer","Junior Python Developer"),("jr python dev","Junior Python Developer"),("Fresher Python Developer","Fresher Python Developer"),
("fresher java dev","Fresher Java Developer"),("Sr. Java Dev","Senior Java Developer"),("Senior SWE","Senior Software Engineer"),
("Electrical Engineer","Electrical Engineer"),("video editor","Video Editor"),("Financial Data Analyst","Financial Data Analyst"),("Clinical Data Analyst","Clinical Data Analyst"),
]

@pytest.mark.parametrize("query,title",MATCHES)
def test_persisted_canonical_identity(taxonomy,query,title):
    result=resolve_role_input(taxonomy,query)
    assert result["canonical_title"]==title
    assert result["evidence"]["record_id"] is not None
    assert result["evidence"]["source"] in {"role_abbreviation_mappings","job_roles","universal_roles","taxonomy_roles"}
    if result["evidence"]["source"]=="role_abbreviation_mappings":
        record=taxonomy.scalar(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id==result["canonical_role_id"]))
        assert record is not None and record.canonical_title==title
        assert resolve_role_input(taxonomy,title)["canonical_role_id"]==record.canonical_role_id

@pytest.mark.parametrize("query",["SR","Sr.","Senior","JR","Jr.","fresher"])
def test_seniority_alone_requests_role_context(taxonomy,query):
    result=resolve_role_input(taxonomy,query)
    assert result["match_type"]=="seniority_only"
    assert not result.get("canonical_role_id")
    assert result["evidence"]["source"]=="seniority_levels"
    assert "Which job role" in result["clarification"]["question"]

@pytest.mark.parametrize("query",["PM","Auditor","engineer"])
def test_ambiguity_candidates_have_database_records(taxonomy,query):
    result=resolve_role_input(taxonomy,query)
    assert result["status"]=="ambiguous"
    assert len({r["canonical_role_id"] for r in result["candidates"]})>1
    assert all(r["evidence"]["record_id"] for r in result["candidates"])

@pytest.mark.parametrize("query",["xqzv_739_unknown","SR xqzv_unknown","CHRO unknown xyz","Senior imaginary occupation 555"])
def test_no_records_created_for_unknown_query(taxonomy,query):
    before=taxonomy.scalar(select(func.count()).select_from(RoleAbbreviationMapping))
    assert resolve_role_input(taxonomy,query)["status"]=="unknown"
    assert taxonomy.scalar(select(func.count()).select_from(RoleAbbreviationMapping))==before


def test_sde_grades_have_distinct_immutable_records(taxonomy):
    ids=[resolve_role_input(taxonomy,q)["canonical_role_id"] for q in ("SDE","SDE I","SDE II","SDE III")]
    assert len(set(ids))==4
