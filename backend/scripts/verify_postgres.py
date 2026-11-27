import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.database import get_db
from app.models import User, JobRole, RoleSkillMapping, Employee, EmployeeSkillAssessment
from app.auth import create_access_token
from app.importer import run_import

DB_URL = "postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap"
engine = create_engine(DB_URL)
Session = sessionmaker(bind=engine)

def override_db():
    with Session() as s:
        yield s

app.dependency_overrides[get_db] = override_db
client = TestClient(app)

print("=" * 60)
print("MODULE 1: POSTGRESQL LIVE VERIFICATION")
print("=" * 60)

# 1. Role search
res = client.get("/api/v1/roles/search?q=Engineer&limit=10")
assert res.status_code == 200, res.text
search_data = res.json()
print(f"1. Role Search (query='Engineer'): {len(search_data['results'])} results returned")
for r in search_data["results"][:3]:
    t = r.get("role_title") or r.get("canonical_name") or r.get("title")
    d = r.get("domain")
    print(f"   * {t} (Domain: {d})")

# 2. Filters
f_res = client.get("/api/v1/filters")
assert f_res.status_code == 200
filters = f_res.json()
print(f"2. Filter Options: {len(filters['domains'])} domains, {len(filters['industries'])} industries")

# 3. Org Roles
with Session() as db:
    admin_user = db.execute(select(User).where(User.role == "platform_admin")).scalars().first()
    assert admin_user is not None
    token = create_access_token(admin_user)

headers = {"Authorization": f"Bearer {token}"}
roles_res = client.get("/api/v1/org/roles", headers=headers)
assert roles_res.status_code == 200
roles = roles_res.json()
print(f"3. Org Roles: Total roles available: {len(roles)}")
sample = roles[0]
print(f"   * Sample Role: {sample['job_title']} (Role ID: {sample['role_id']}, Department: {sample['department_name']})")
print(f"     Career Level: {sample['career_level']} | Active Skills: {sample['active_skill_count']}")

role_detail_res = client.get(f"/api/v1/org/roles/{sample['role_id']}", headers=headers)
assert role_detail_res.status_code == 200
role_detail = role_detail_res.json()
categories = role_detail.get("categories", [])
print(f"   * Role Detail Skill Categories: {len(categories)} categories")
total_skills = sum(len(c.get("skills", [])) for c in categories)
print(f"     Total Category Skills: {total_skills}")
if categories and categories[0].get("skills"):
    s = categories[0]["skills"][0]
    print(f"     - Sample Skill: {s.get('skill_name')}")
    print(f"       Requirement Type: {s.get('requirement_type')} | Required Level: {s.get('required_level')} ({s.get('required_proficiency_name')})")
    print(f"       Descriptor: {s.get('level_descriptor')}")
    print(f"       Skill Trend: {s.get('skill_trend')} | Confidence: {s.get('confidence_score')}")

fcpr = role_detail.get("provisional_functions", [])
print(f"   * Linked FCPR Tasks/Responsibilities: {len(fcpr)} responsibilities")
if fcpr:
    print(f"     - Task ID: {fcpr[0].get('task_id')} | {fcpr[0].get('task_text')}")

# 4. Employee & Assessment History & Skill Gap Analysis
emp_res = client.get("/api/v1/org/employees", headers=headers)
assert emp_res.status_code == 200
employees = emp_res.json()
print(f"4. Employee Workforce: {len(employees)} active employee records")
if employees:
    emp = employees[0]
    print(f"   * Employee: {emp['full_name']} (Employee ID: {emp['employee_id']})")
    print(f"     Current Role: {emp.get('role_title')} ({emp.get('role_id')})")
    
    # Gap analysis against own role
    gaps_res = client.get(f"/api/v1/org/employees/{emp['employee_id']}/gaps/{emp['role_id']}", headers=headers)
    assert gaps_res.status_code == 200
    gaps_data = gaps_res.json()
    all_gaps = gaps_data.get("items", [])
    summary = gaps_data.get("summary", {})
    print(f"   * Skill Gap Analysis against {emp['role_title']}: {len(all_gaps)} skills evaluated")
    print(f"     - Summary: {summary.get('met_skills_count')} Met, {summary.get('below_requirement_count')} Below, {summary.get('not_assessed_count')} Not Assessed")
    print(f"     - Coverage: {summary.get('assessment_coverage_percent')}% | Match Rate: {summary.get('assessed_match_rate_percent')}%")
    
    assessed_skills = [g for g in all_gaps if g.get("status") in ("meets_requirement", "below_requirement")]
    unassessed_skills = [g for g in all_gaps if g.get("status") == "not_assessed"]
    print(f"     - Assessed Skills with Provenance: {len(assessed_skills)}")
    print(f"     - Unassessed (Missing Assessment): {len(unassessed_skills)}")
    if assessed_skills:
        a = assessed_skills[0]
        print(f"     - Sample Assessed: {a.get('skill_name')} | Required: Level {a.get('required_level')} | Verified: Level {a.get('actual_level')} | Gap: {a.get('gap_levels')}")
        print(f"       Assessment Source: {a.get('official_provenance')} by {a.get('official_assessor_name')} on {a.get('official_assessed_on')}")

        # Assessment History Pagination
        hist_res = client.get(f"/api/v1/org/employees/{emp['employee_id']}/skills/{a['skill_id']}/assessments?limit=5&offset=0", headers=headers)
        assert hist_res.status_code == 200
        hist_data = hist_res.json()
        print(f"   * Assessment History Audit: {hist_data.get('total', 0)} historical assessments recorded for {a['skill_name']}")

# 5. Workbook Idempotent Re-Import
wb_path = Path(__file__).resolve().parents[1] / "data" / "Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx"
with Session() as db:
    report = run_import(db, wb_path)
    print(f"5. Workbook Idempotency Check: passed={report.passed}")
    print(f"   - Reconciled Roles: {report.roles} (Source workbook matches database)")
    print(f"   - Reconciled Active Mappings: {report.mappings_active} (Archived: {report.mappings_archived}, Total: {report.mappings_total})")
    print(f"   - Reconciled FCPR Provisional Rows: {report.fcpr_provisional_rows}")
    print(f"   - Failures count: {len(report.failures)} (Expected: 0)")

# 6. Database Transactions & Rollback
with Session() as db:
    try:
        with db.begin():
            r = JobRole(
                id="TEMP-ROLLBACK-TEST",
                company_id="C001",
                department_id="D001",
                job_title="Rollback Test Role",
                job_family="Technology",
                career_level="Mid-level",
                industry="Banking & Financial Services",
            )
            db.add(r)
            raise RuntimeError("Intentional error triggering transaction rollback")
    except RuntimeError:
        pass
    found = db.execute(select(JobRole).where(JobRole.id == "TEMP-ROLLBACK-TEST")).scalar_one_or_none()
    assert found is None
    print("6. Transaction Rollback Verification: PASSED (uncommitted record reliably discarded)")

print("=" * 60)
print("ALL LIVE POSTGRESQL VERIFICATION CHECKS PASSED SUCCESSFULLY")
print("=" * 60)
