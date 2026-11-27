"""Missing source evidence stays unresolved; confirmed batches are atomic."""
from pathlib import Path
from io import BytesIO
from unittest.mock import patch
import pytest
from openpyxl import Workbook
from sqlalchemy import create_engine,select,func
from sqlalchemy.orm import Session
from app.database import Base
from app.importer import run_import
from app.models import User,MarketJobPosting,DataImportBatch,MarketSource
from app.services.data_management import preview_data_import,confirm_data_import,rollback_data_import,_parse_uploaded_file

@pytest.fixture()
def imported():
    engine=create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        run_import(db,Path(__file__).resolve().parents[1]/"data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx")
        user=User(email="sql-demo@fixture.invalid",full_name="Synthetic fixture admin",hashed_password="not-a-login-password",role="platform_admin")
        db.add(user);db.commit()
        yield db,user
    engine.dispose()


def test_alias_columns_missing_fields_preview_idempotency_and_partial_import(imported):
    db,user=imported
    data=b"Job ID,Job Title,Sector,Date Posted,Description\nFIX-1,SR Python Dev,Technology,2026-11-01,Python fixture work\n,Python Developer,,2026-11-01,Missing source metadata\nFIX-2,xqzv739_unknown,Technology,2026-11-01,Unknown occupation\n"
    preview=preview_data_import(db,dataset_type="job_descriptions",filename="fixture.csv",raw_bytes=data,overwrite_existing=False,user=user)
    assert (preview["valid_rows"],preview["error_rows"])==(1,2)
    assert db.scalar(select(func.count()).select_from(MarketJobPosting))==0
    assert "Unresolved" in preview["errors"][0]["error"]
    assert preview["preview_rows"][0]["canonical_role"]=="Senior Python Developer"
    result=confirm_data_import(db,preview["batch_uid"])
    assert result["batch"]["inserted_count"]==1
    again=preview_data_import(db,dataset_type="job_descriptions",filename="fixture.csv",raw_bytes=data,overwrite_existing=False,user=user)
    assert again["duplicate_rows"]==1
    assert db.scalar(select(func.count()).select_from(MarketJobPosting))==1
    rollback_data_import(db,preview["batch_uid"])
    assert db.scalar(select(func.count()).select_from(MarketJobPosting))==0


def test_excel_blank_header_does_not_shift_cells_and_duplicate_headers_fail():
    workbook=Workbook();workbook.active.append(["Job ID",None,"Industry","Job Title"]);workbook.active.append(["FIX-1","ignored","Technology","Python Developer"])
    stream=BytesIO();workbook.save(stream)
    _,_,rows=_parse_uploaded_file("fixture.xlsx",stream.getvalue())
    assert rows[0]["industry"]=="Technology" and rows[0]["job title"]=="Python Developer"
    with pytest.raises(ValueError,match="Duplicate"):_parse_uploaded_file("duplicate.csv",b"Job ID,job-id\na,b\n")


def test_fatal_confirmation_rolls_back_postings_and_batch_status(imported):
    db,user=imported
    data=b"external_posting_id,canonical_role,industry,posted_date,jd_text\nFIX-ROLLBACK,Python Developer,Technology,2026-11-01,Python fixture work\n"
    preview=preview_data_import(db,dataset_type="job_descriptions",filename="fixture.csv",raw_bytes=data,overwrite_existing=False,user=user)
    from app.services.market_analytics import ingest_market_postings
    def fail_after_flush(*args,**kwargs):
        result=ingest_market_postings(*args,**kwargs)
        assert db.scalar(select(func.count()).select_from(MarketJobPosting))==1
        raise ValueError("Fatal fixture failure after insertion")
    with patch("app.services.data_management.ingest_market_postings",side_effect=fail_after_flush),pytest.raises(ValueError,match="Fatal fixture"):
        confirm_data_import(db,preview["batch_uid"])
    assert db.scalar(select(func.count()).select_from(MarketJobPosting))==0
    assert db.scalar(select(DataImportBatch).where(DataImportBatch.batch_uid==preview["batch_uid"])).status=="PREVIEW"


def test_mapping_import_creates_scoped_review_proposal_without_publishing(imported):
    db,user=imported
    from app.models import RoleSkillMapping,MappingChangeProposal
    data=b"role_id,skill_id,required_proficiency,requirement_type,importance\nR001,S001,3,Mandatory,High\n"
    preview=preview_data_import(db,dataset_type="role_skill_mappings",filename="mapping.csv",raw_bytes=data,overwrite_existing=True,user=user)
    assert preview["valid_rows"]==1
    result=confirm_data_import(db,preview["batch_uid"])
    assert result["batch"]["review_proposals_created"]==1
    assert db.get(RoleSkillMapping,"PX-R001-S001").required_level==4
    proposal=db.scalar(select(MappingChangeProposal))
    assert proposal.company_id=="C001" and proposal.pixel_id=="PX-R001-S001"
    assert proposal.proposed_json["required_level"]==3 and proposal.status=="In Review"
    rollback_data_import(db,preview["batch_uid"])
    assert db.get(MappingChangeProposal,proposal.id).status=="Withdrawn"
    assert db.get(RoleSkillMapping,"PX-R001-S001").required_level==4


def test_mapping_import_publishes_only_after_review_and_rollback_is_then_blocked(imported):
    db,user=imported
    from app.models import RoleSkillMapping,MappingChangeProposal
    from app.routers.organisation_management import review_mapping,ReviewInput
    data=b"role_id,skill_id,required_proficiency,requirement_type,importance\nR001,S001,3,Mandatory,High\n"
    preview=preview_data_import(db,dataset_type="role_skill_mappings",filename="mapping.csv",raw_bytes=data,overwrite_existing=True,user=user)
    confirm_data_import(db,preview["batch_uid"])
    proposal=db.scalar(select(MappingChangeProposal))
    review_mapping(proposal.id,ReviewInput(approve=True,reason="Authorised isolated fixture review"),user=user,db=db)
    assert db.get(RoleSkillMapping,"PX-R001-S001").required_level==3
    with pytest.raises(ValueError,match="already reviewed"):rollback_data_import(db,preview["batch_uid"])
    assert db.get(RoleSkillMapping,"PX-R001-S001").required_level==3
