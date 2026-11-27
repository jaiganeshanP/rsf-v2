import io
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from openpyxl import Workbook
from fastapi import HTTPException
from app.database import Base
from app.models import Company,User,Skill,SkillLibraryMetadata,DataImportBatch
from app.services.skill_import import preview,confirm,rollback

@pytest.fixture()
def db_and_users():
    engine=create_engine('sqlite:///:memory:');Base.metadata.create_all(engine)
    with Session(engine,expire_on_commit=False) as db:
        db.add_all([Company(id='C1',name='One',industry='Finance',industry_domain='Finance'),Company(id='C2',name='Two',industry='Health',industry_domain='Health')]);db.flush()
        users=[User(email=f'hr{i}@test',full_name='HR',hashed_password='unused',role='hr_admin',company_id=f'C{i}') for i in (1,2)]
        db.add_all(users)
        db.add_all([Skill(id='PY',name='Python',definition='Python programming',category='Technical',skill_type='Technical'),Skill(id='JV',name='Java',definition='Java programming',category='Technical',skill_type='Technical'),Skill(id='PY2',name='Python 2',definition='Legacy Python',category='Technical',skill_type='Technical'),Skill(id='SQL',name='SQL',definition='Structured queries',category='Technical',skill_type='Technical')]);db.commit()
        yield db,*users
    engine.dispose()

def test_duplicates_include_archived_and_preserve_distinct_versions(db_and_users):
    db,hr,_=db_and_users
    content=b'name,definition,category\npython,Programming,Technical\nJAVA,Programming,Technical\nPython 2,Legacy,Technical\nJavaScript,Scripting,Technical\nPython 3,Programming,Technical\nPython 4,New version,Technical\nSQL Querying,Queries,Technical\n'
    result=preview(db,hr,content,'skills.csv')
    assert result['duplicate_rows']==5
    assert result['valid_rows']==2
    assert len(list(db.scalars(select(Skill))))==4
    done=confirm(db,hr,result['batch_uid'])
    assert done['imported']==2
    assert all(sid.startswith('CS') for sid in done['ids'])
    assert db.get(Skill,'PY').name=='Python'
    rollback(db,hr,result['batch_uid'])
    assert len(list(db.scalars(select(Skill))))==4

def test_conflicting_ids_and_other_tenant_cannot_confirm(db_and_users):
    db,hr,other=db_and_users
    result=preview(db,hr,b'skill_id,skill_name,definition,skill_category\nPY,Unrelated competence,Different,Technical\n','skills.csv')
    assert result['error_rows']==1
    with pytest.raises(HTTPException):confirm(db,hr,result['batch_uid'])
    with pytest.raises(HTTPException) as e:confirm(db,other,result['batch_uid'])
    assert e.value.status_code==404
    assert db.get(Skill,'PY').name=='Python'

def test_excel_preview_cancel_and_atomic_confirmation_revalidation(db_and_users):
    db,hr,_=db_and_users
    wb=Workbook();ws=wb.active;ws.append(['name','definition','category']);ws.append(['Internal policy','Apply internal policy','Functional']);ws.append(['Second policy','Apply second policy','Functional']);out=io.BytesIO();wb.save(out)
    result=preview(db,hr,out.getvalue(),'skills.xlsx')
    assert result['valid_rows']==2
    assert len(list(db.scalars(select(Skill))))==4
    # Concurrent creation after preview must reject confirmation atomically.
    db.add(Skill(id='OTHER',name='Second policy',definition='Existing',category='Functional',skill_type='Functional'));db.commit()
    with pytest.raises(HTTPException):confirm(db,hr,result['batch_uid'])
    assert not db.scalar(select(Skill).where(Skill.name=='Internal policy'))
    assert db.scalar(select(DataImportBatch).where(DataImportBatch.batch_uid==result['batch_uid'])).status=='PREVIEW'


def test_skill_workbook_headers_and_reimport(db_and_users):
    db, hr, _ = db_and_users

    def workbook_bytes(headers, row):
        workbook = Workbook()
        workbook.active.append(headers)
        workbook.active.append(row)
        output = io.BytesIO()
        workbook.save(output)
        return output.getvalue()

    incomplete = workbook_bytes(["Skill Name", "Skill Category"], ["Incident response", "Technical"])
    with pytest.raises(HTTPException, match="Missing required columns: definition"):
        preview(db, hr, incomplete, "skills.xlsx")
    assert not db.scalars(select(DataImportBatch)).all()

    complete = workbook_bytes(
        [" Skill Name ", "Skill-Definition", "Skill Category"],
        ["Incident response", "Coordinate response to incidents", "Technical"],
    )
    result = preview(db, hr, complete, "skills.xlsx")
    original_id = confirm(db, hr, result["batch_uid"])["ids"][0]
    repeated = preview(db, hr, complete, "skills.xlsx")
    assert repeated["duplicates"][0]["canonical_skill_id"] == original_id
    assert confirm(db, hr, repeated["batch_uid"])["ids"] == []
