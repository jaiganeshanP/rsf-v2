"""Run complete regressions against the designated test DB, never production."""
import os
import sys
from pathlib import Path
from sqlalchemy.engine import make_url
from app.config import get_settings
url=make_url(os.environ.get('TEST_DATABASE_URL') or get_settings().database_url)
from sqlalchemy import create_engine, text
base_engine=create_engine(url,isolation_level="AUTOCOMMIT")
from uuid import uuid4
target="roleskillmap_audit_"+uuid4().hex[:8]+"_test"
print("Isolated regression database:",target,flush=True)
with base_engine.connect() as connection:
    if not connection.scalar(text("SELECT 1 FROM pg_database WHERE datname=:name"),{"name":target}):
        connection.execute(text('CREATE DATABASE "'+target+'"'))
base_engine.dispose()
url=url.set(database=target)
assert url.database.endswith('_test')
os.environ['DATABASE_URL']=url.render_as_string(hide_password=False)
os.environ['TEST_DATABASE_URL']=url.render_as_string(hide_password=False)
# Ordinary regressions are deterministic; online transport is mocked explicitly.
# Real provider checks are recorded separately by verify_provider_generation.py.
os.environ['AI_PROVIDER']='stub'
os.environ['DEMO_MODE']='true'
os.environ['EMAIL_TESTING_MODE']='true'
get_settings.cache_clear()
from alembic import command
from alembic.config import Config
root=Path(__file__).resolve().parents[1]
config=Config(str(root/'alembic.ini'));config.set_main_option('script_location',str(root/'alembic'))
command.upgrade(config,'head')
from app.database import SessionLocal
from app.importer import run_import
from app.seed_demo import run_seed_demo
from app.services.skill_taxonomy_matcher import seed_skillprint_catalogue
from scripts.seed_acceptance_personas import seed_acceptance_personas
with SessionLocal() as db:
    run_import(db,root/'data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx')
    run_seed_demo(db)
    # The relationship graph is canonical reference data, not test fixture
    # fabrication.  Every isolated acceptance database needs the same graph.
    seed_skillprint_catalogue(db)
    seed_acceptance_personas(db)
import pytest
targets = sys.argv[1:] or [str(root / 'tests')]
raise SystemExit(pytest.main([
    '-q', '--tb=short',
    '--junitxml=' + os.environ.get('AUDIT_JUNIT_PATH', str(root / 'docs/audit-evidence/pytest-final.xml')),
    *targets,
]))
