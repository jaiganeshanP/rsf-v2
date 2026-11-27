"""Create only isolated PostgreSQL test fixtures for the requested SQL demo."""
import json,os,secrets
from pathlib import Path
from datetime import date
from uuid import uuid4
from sqlalchemy import create_engine,select,text
from sqlalchemy.engine import make_url
from app.config import get_settings
root=Path(__file__).resolve().parents[2]
url=make_url(get_settings().database_url)
assert url.get_backend_name()=="postgresql"
name="rsf_sql_demo_"+uuid4().hex[:8]+"_test"
engine=create_engine(url,isolation_level="AUTOCOMMIT")
with engine.connect() as connection:connection.execute(text('CREATE DATABASE "'+name+'"'))
engine.dispose();url=url.set(database=name)
os.environ["DATABASE_URL"]=url.render_as_string(hide_password=False)
get_settings.cache_clear()
from alembic import command
from alembic.config import Config
cfg=Config(str(root/"backend/alembic.ini"));cfg.set_main_option("script_location",str(root/"backend/alembic"));command.upgrade(cfg,"head")
from app.database import SessionLocal
from app.importer import run_import
from app.seed_demo import run_seed_demo
from app.auth import hash_password
from app.models import Department,JobRole,RoleSkillMapping,Skill,Employee,EmployeeSkillAssessment,User,DataChangeHistory
from app.services.role_taxonomy_store import register_source_identities
from app.services.taxonomy_catalog import ensure_taxonomy_seeded
password=secrets.token_urlsafe(24)
with SessionLocal() as db:
    run_import(db,root/"backend/data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx")
    run_seed_demo(db)
    ensure_taxonomy_seeded(db)
    if os.environ.get("RSF_INCLUDE_SQL_FIXTURES","1")=="1":
        department=db.scalar(select(Department).where(Department.company_id=="C001").order_by(Department.id))
        for rid,title,level in [("DEMO-JPY","Junior Python Developer","Junior"),("DEMO-SPY","Senior Python Developer","Senior")]:
            db.add(JobRole(id=rid,company_id="C001",department_id=department.id,job_title=title,job_family="SQL demo fixture / Software Engineering",career_level=level,industry="Banking & Financial Services"))
        db.flush()
        skills={s.name.casefold():s for s in db.scalars(select(Skill))}
        selected=[(skills["python"],2,4),(skills["sql"],2,3)]
        for skill,junior,senior in selected:
            for rid,required in [("DEMO-JPY",junior),("DEMO-SPY",senior)]:
                db.add(RoleSkillMapping(pixel_id=f"PX-{rid}-{skill.id}",company_id="C001",department_id=department.id,role_id=rid,skill_id=skill.id,industry="Banking & Financial Services",required_level=required,requirement_type="Mandatory",importance="High",lifecycle_status="Active",skill_trend="Current",demand_direction="Stable",observation_period="Isolated test fixture",trend_rationale="Explicit synthetic demo requirement; not a market claim or official workbook change.",confidence_score=0,evidence_status="Unverified"))
        db.add(Employee(id="SQLDEMO-E001",company_id="C001",department_id=department.id,role_id="DEMO-JPY",manager_id="M001",full_name="Synthetic SQL Demo Employee",email="employee@sql-demo.invalid",is_synthetic_demo=True))
        db.flush()
        db.add(EmployeeSkillAssessment(assessment_uid="ASM-SQLDEMO-PYTHON-L2",company_id="C001",employee_id="SQLDEMO-E001",skill_id=skills["python"].id,assessed_level=2,provenance="Validated",assessed_on=date.today(),assessor_id="SQLDEMO-REVIEWER",assessor_name="Synthetic fixture reviewer",evidence="Approved isolated fixture for demonstrating L2 to L4 progression, not real employee evidence",source_system="sql_demo_fixture",source_key="SQLDEMO-PYTHON-L2",is_synthetic_demo=True))
        identities=[("hr-a@sql-demo.invalid","hr_admin","C001",None),("hr-b@sql-demo.invalid","hr_admin","C002",None),("employee@sql-demo.invalid","employee","C001","SQLDEMO-E001"),("platform@sql-demo.invalid","platform_admin",None,None)]
        for email,role,cid,eid in identities:
            db.add(User(email=email,full_name="SQL Demo "+role,hashed_password=hash_password(password),role=role,company_id=cid,employee_id=eid,is_verified=True))
        db.add(DataChangeHistory(entity_table="job_roles",entity_id="DEMO-SPY",change_type="create",after_json={"fixture_only":True,"junior_role":"DEMO-JPY","senior_role":"DEMO-SPY"},reason="Explicitly authorised isolated SQL demo fixtures; original workbook unchanged"))
        register_source_identities(db);db.commit()

access=Path(os.environ.get("RSF_DEMO_ACCESS_FILE","/private/tmp/rsf-sql-demo-access.json"))
access.write_text(json.dumps({"database_url":url.render_as_string(hide_password=False),"database_name":name,"password":password,"base_url":"http://127.0.0.1:3024","api_url":"http://127.0.0.1:8024"}));access.chmod(0o600)
evidence_dir = Path(os.environ.get("RSF_SQL_EVIDENCE_DIR", root / "backend/docs/reports/rsf-20261118/evidence"))
fixture_ids = ["DEMO-JPY", "DEMO-SPY", "SQLDEMO-E001"] if os.environ.get("RSF_INCLUDE_SQL_FIXTURES", "1") == "1" else []
environment_file = "demo-environment.json" if fixture_ids else "regression-environment.json"
(evidence_dir / environment_file).write_text(json.dumps(
    {"database_name": name, "fixture_ids": fixture_ids, "source_workbook_modified": False}, indent=2
))
print("Isolated PostgreSQL demo prepared:",name,"; credentials stored privately, not in reports")
