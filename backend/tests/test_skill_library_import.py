import io
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from openpyxl import Workbook
from app.database import Base, get_db
from app.auth import get_current_user
from app.main import app
from app.models import Company, User, Skill


def test_atomic_csv_excel_import_alias_search_and_company_isolation():
    engine = create_engine("sqlite://", connect_args={"check_same_thread":False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory() as db:
        db.add_all([Company(id="C1",name="One",industry="Banking",industry_domain="Finance"), Company(id="C2",name="Two",industry="Banking",industry_domain="Finance")])
        user = User(email="hr@test",full_name="HR",hashed_password="unused",role="hr_admin",company_id="C1")
        db.add(user); db.commit()
    def database():
        with factory() as db: yield db
    app.dependency_overrides[get_db] = database
    app.dependency_overrides[get_current_user] = lambda: user
    try:
        client=TestClient(app)
        csv="name,definition,category,skill_type,aliases\nPolicy A,Internal policy,Functional,Functional,Policy alias\nPolicy A,Duplicate,Functional,Functional,\n"
        r=client.post("/api/v1/skills/import", files={"file":("skills.csv",csv,"text/csv")})
        assert r.status_code == 200, r.text
        assert r.json()["duplicate_rows"] == 1
        with factory() as db: assert list(db.scalars(select(Skill))) == []
        csv="name,definition,category,skill_type,aliases\nPolicy A,Internal policy,Functional,Functional,Policy alias\n"
        r=client.post("/api/v1/skills/import", files={"file":("skills.csv",csv,"text/csv")})
        assert r.status_code == 200, r.text
        assert r.json()["status"] == "PREVIEW"
        r=client.post(f'/api/v1/skills/import/{r.json()["batch_uid"]}/confirm')
        assert r.json()["imported"] == 1
        items=client.get("/api/v1/skills?include_archived=true&q=Policy%20alias").json()["items"]
        assert len(items)==1
        assert items[0]["scope"]=="Company"
        wb=Workbook(); ws=wb.active;ws.append(["name","definition","category","skill_type"]);ws.append(["Policy B","Another internal policy","Functional","Functional"])
        content=io.BytesIO();wb.save(content)
        xlsx_preview=client.post("/api/v1/skills/import",files={"file":("skills.xlsx",content.getvalue(),"application/octet-stream")}).json()
        assert client.post(f'/api/v1/skills/import/{xlsx_preview["batch_uid"]}/confirm').json()["imported"]==1
        user.company_id="C2"
        assert client.get("/api/v1/skills?include_archived=true").json()["total"]==0
        assert client.get(f'/api/v1/skills/{items[0]["id"]}').status_code==404
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
