"""Prepare a disposable PostgreSQL database for browser acceptance tests.

The script deliberately does not start application processes.  Its JSON output
can be passed to Uvicorn and Next so both services use exactly the same DB.
"""

import json
import os
from pathlib import Path
from uuid import uuid4

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from app.config import get_settings


root = Path(__file__).resolve().parents[2]
base_url = make_url(os.environ["TEST_DATABASE_URL"])
if base_url.get_backend_name() != "postgresql":
    raise RuntimeError("TEST_DATABASE_URL must identify the disposable PostgreSQL cluster")

database_name = f"rsf_playwright_{uuid4().hex[:8]}_test"
engine = create_engine(base_url, isolation_level="AUTOCOMMIT")
with engine.connect() as connection:
    connection.execute(text(f'CREATE DATABASE "{database_name}"'))
engine.dispose()

database_url = base_url.set(database=database_name).render_as_string(hide_password=False)
os.environ["DATABASE_URL"] = database_url
os.environ["TEST_DATABASE_URL"] = database_url
os.environ["DEMO_MODE"] = "true"
os.environ["EMAIL_TESTING_MODE"] = "true"
get_settings.cache_clear()

from alembic import command
from alembic.config import Config
from app.database import SessionLocal
from app.importer import run_import
from app.seed_demo import run_seed_demo
from app.services.skill_taxonomy_matcher import seed_skillprint_catalogue
from scripts.seed_acceptance_personas import seed_acceptance_personas

config = Config(str(root / "backend" / "alembic.ini"))
config.set_main_option("script_location", str(root / "backend" / "alembic"))
command.upgrade(config, "head")
with SessionLocal() as db:
    run_import(db, root / "backend" / "data" / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx")
    run_seed_demo(db)  # legacy *.rsf.local browser identities
    seed_skillprint_catalogue(db)
    seed_acceptance_personas(db)  # nine current *.demo personas

environment = {
    "database_name": database_name,
    "database_url": database_url,
    "backend_url": "http://127.0.0.1:58003",
    "frontend_url": "http://127.0.0.1:3025",
    "demo_mode": True,
}
(root / "enterprise-audit-playwright-environment.json").write_text(json.dumps(environment, indent=2), encoding="utf-8")
print(json.dumps(environment))
