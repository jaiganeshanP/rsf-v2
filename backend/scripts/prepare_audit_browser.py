"""Seed a new disposable real database for browser mutation tests."""
import os,json
from pathlib import Path
from sqlalchemy import create_engine,select,func
from sqlalchemy.orm import Session
from app.database import Base
from app.importer import run_import
from app.seed_demo import run_seed_demo
from app.models import Company,RoleSkillMapping
root=Path(__file__).resolve().parents[2]
path=Path(os.environ.get('AUDIT_BROWSER_DATABASE', '/private/tmp/rsf-audit-20261118-final.sqlite'))
engine=create_engine('sqlite:///'+str(path),connect_args={'check_same_thread':False})
Base.metadata.create_all(engine)
with Session(engine) as db:
    if not db.scalar(select(func.count()).select_from(Company)):
        report=run_import(db,root/'backend/data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx');run_seed_demo(db)
    print(json.dumps({'database':str(path),'companies':db.scalar(select(func.count()).select_from(Company)),'mappings':db.scalar(select(func.count()).select_from(RoleSkillMapping))}))
