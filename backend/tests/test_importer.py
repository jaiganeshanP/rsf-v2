from datetime import date, datetime
from pathlib import Path

import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.importer import (
    ImportReconciliationError,
    compute_pixel_id,
    derive_skill_status,
    excel_to_date,
    run_import,
)
from app.models import RoleSkillMapping

WORKBOOK_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
)


def test_excel_to_date_conversions():
    assert excel_to_date(None) is None
    assert excel_to_date("") is None
    assert excel_to_date(46326) == date(2026, 10, 31)
    assert excel_to_date("46326") == date(2026, 10, 31)
    assert excel_to_date("2026-10-31") == date(2026, 10, 31)
    assert excel_to_date(datetime(2026, 10, 31, 14, 30)) == date(2026, 10, 31)
    assert excel_to_date(date(2026, 10, 31)) == date(2026, 10, 31)


def test_compute_pixel_id_and_derive_skill_status():
    assert compute_pixel_id("R001", "S001") == "PX-R001-S001"
    assert derive_skill_status(3, 1) == "Active"
    assert derive_skill_status(0, 2) == "Archived (all roles)"
    assert derive_skill_status(0, 0) == "Unmapped"


def test_import_real_workbook_reconciliation_and_idempotency():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    with Session() as db:
        report1 = run_import(db, WORKBOOK_PATH)
        assert report1.passed is True
        assert report1.companies == 3
        assert report1.departments == 12
        assert report1.roles == 36
        assert report1.skills_total == 65
        assert report1.skills_active == 60
        assert report1.skills_archived_all_roles == 5
        assert report1.archived_all_roles_skill_ids == [
            "S053",
            "S054",
            "S055",
            "S056",
            "S057",
        ]
        assert report1.mappings_active == 268
        assert report1.mappings_archived == 10
        assert report1.mappings_total == 278
        assert report1.duplicate_pixel_ids == 0
        assert report1.archived_leaking_into_active_view == 0
        assert report1.crosswalk_rows == 278

        # Idempotent second run keeps identical counts
        report2 = run_import(db, WORKBOOK_PATH)
        assert report2.passed is True
        assert report2.mappings_total == 278
        total_rows = db.execute(
            select(func.count()).select_from(RoleSkillMapping)
        ).scalar_one()
        assert total_rows == 278


def test_import_missing_workbook_raises():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        with pytest.raises(ImportReconciliationError):
            run_import(db, "/nonexistent/workbook.xlsx")
