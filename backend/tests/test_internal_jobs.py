from __future__ import annotations

import io
import pytest
from starlette.testclient import TestClient

from app.auth import create_access_token, hash_password
from app.database import SessionLocal
from app.main import app
from app.models import Company, Department, Employee, InternalJobApplication, InternalJobPosting, JobRole, User


@pytest.fixture
def test_setup():
    db = SessionLocal()
    try:
        # Create test company
        comp = db.get(Company, "C_TEST_IGPT")
        if not comp:
            comp = Company(
                id="C_TEST_IGPT",
                name="Test IGPT Corp",
                industry="Financial Services",
                industry_domain="Finance",
            )
            db.add(comp)
            db.flush()

        # Create test department
        dept = db.get(Department, "D_TEST_IGPT")
        if not dept:
            dept = Department(
                id="D_TEST_IGPT",
                company_id=comp.id,
                name="Risk & Analytics",
            )
            db.add(dept)
            db.flush()

        # Create test job role
        role = db.get(JobRole, "R_TEST_IGPT")
        if not role:
            role = JobRole(
                id="R_TEST_IGPT",
                company_id=comp.id,
                department_id=dept.id,
                job_title="Lead Risk Specialist",
                job_family="Risk Management",
                career_level="Senior (L4)",
                industry="Financial Services",
            )
            db.add(role)
            db.flush()

        # Create HR user
        hr_user = db.query(User).filter(User.email == "hr_igpt@test.com").first()
        if not hr_user:
            hr_user = User(
                email="hr_igpt@test.com",
                full_name="HR IGPT Admin",
                hashed_password=hash_password("Password123!"),
                role="hr_admin",
                company_id=comp.id,
                is_active=True,
            )
            db.add(hr_user)
            db.flush()

        # Create employee record & user
        emp = db.get(Employee, "E_TEST_IGPT")
        if not emp:
            emp = Employee(
                id="E_TEST_IGPT",
                company_id=comp.id,
                department_id=dept.id,
                role_id=role.id,
                full_name="Jane IGPT Employee",
                email="jane_igpt@test.com",
            )
            db.add(emp)
            db.flush()

        emp_user = db.query(User).filter(User.email == "jane_igpt@test.com").first()
        if not emp_user:
            emp_user = User(
                email="jane_igpt@test.com",
                full_name="Jane IGPT Employee",
                hashed_password=hash_password("Password123!"),
                role="employee",
                company_id=comp.id,
                employee_id=emp.id,
                is_active=True,
            )
            db.add(emp_user)
            db.flush()

        db.commit()

        hr_token = create_access_token(hr_user)
        emp_token = create_access_token(emp_user)

        yield {
            "hr_token": hr_token,
            "emp_token": emp_token,
            "company_id": comp.id,
            "role_id": role.id,
            "employee_id": emp.id,
        }
    finally:
        # Cleanup
        db.query(InternalJobApplication).filter(InternalJobApplication.employee_id == "E_TEST_IGPT").delete()
        db.query(InternalJobPosting).filter(InternalJobPosting.company_id == "C_TEST_IGPT").delete()
        db.query(User).filter(User.email.in_(["hr_igpt@test.com", "jane_igpt@test.com"])).delete()
        db.query(Employee).filter(Employee.id == "E_TEST_IGPT").delete()
        db.query(JobRole).filter(JobRole.id == "R_TEST_IGPT").delete()
        db.query(Department).filter(Department.id == "D_TEST_IGPT").delete()
        db.query(Company).filter(Company.id == "C_TEST_IGPT").delete()
        db.commit()
        db.close()


def test_internal_jobs_e2e_flow(test_setup):
    client = TestClient(app)
    hr_headers = {"Authorization": f"Bearer {test_setup['hr_token']}"}
    emp_headers = {"Authorization": f"Bearer {test_setup['emp_token']}"}

    # 1. Download template
    res = client.get("/api/v1/internal-jobs/template")
    assert res.status_code == 200
    assert "Job Title,Department" in res.text

    # 2. Upload CSV with preview mode
    csv_content = (
        "Job Title,Department,Location,Employment Type,Experience Required,Job Role ID,Description\n"
        f"Senior Compliance Analyst,Risk & Analytics,Hybrid,Full-time,3+ Years,{test_setup['role_id']},Lead internal audit reviews.\n"
    )
    files = {"file": ("vacancies.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")}
    res_preview = client.post("/api/v1/internal-jobs/upload-excel", headers=hr_headers, files=files, data={"preview": "true"})
    assert res_preview.status_code == 200
    preview_data = res_preview.json()
    assert preview_data["mode"] == "preview"
    assert preview_data["valid_count"] == 1
    assert preview_data["duplicate_count"] == 0

    # 3. Confirm ingestion (preview=false)
    files = {"file": ("vacancies.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")}
    res_import = client.post("/api/v1/internal-jobs/upload-excel", headers=hr_headers, files=files, data={"preview": "false"})
    assert res_import.status_code == 200
    import_data = res_import.json()
    assert import_data["mode"] == "imported"
    assert import_data["imported_count"] == 1
    posting_uid = import_data["posting_uids"][0]

    # 4. Upload duplicate and assert duplicate detection
    files = {"file": ("vacancies.csv", io.BytesIO(csv_content.encode("utf-8")), "text/csv")}
    res_dup = client.post("/api/v1/internal-jobs/upload-excel", headers=hr_headers, files=files, data={"preview": "true"})
    assert res_dup.status_code == 200
    assert res_dup.json()["duplicate_count"] == 1

    # 5. Recruitment system integration sync
    res_sync = client.post(
        "/api/v1/internal-jobs/sync-recruitment",
        headers=hr_headers,
        json={"system_name": "Workday", "api_endpoint": "https://api.workday.mock/v1", "api_key": "sec_123"},
    )
    assert res_sync.status_code == 200
    assert res_sync.json()["status"] == "SUCCESS"

    # 6. Employee views vacancies
    res_list = client.get("/api/v1/internal-jobs", headers=emp_headers)
    assert res_list.status_code == 200
    postings = res_list.json()["postings"]
    assert len(postings) >= 1
    target_post = next(p for p in postings if p["posting_uid"] == posting_uid)
    assert target_post["title"] == "Senior Compliance Analyst"
    assert target_post["is_applied"] is False

    # 7. Employee applies to vacancy
    res_apply = client.post(
        f"/api/v1/internal-jobs/{target_post['id']}/apply",
        headers=emp_headers,
        json={"notes": "Strong interest in compliance analytics."},
    )
    assert res_apply.status_code == 200
    assert res_apply.json()["status"] == "Submitted"

    # 8. Employee cannot apply duplicate times
    res_apply_dup = client.post(
        f"/api/v1/internal-jobs/{target_post['id']}/apply",
        headers=emp_headers,
        json={},
    )
    assert res_apply_dup.status_code == 409

    # 9. Verify in employee's my-applications
    res_my_apps = client.get("/api/v1/internal-jobs/my-applications", headers=emp_headers)
    assert res_my_apps.status_code == 200
    assert len(res_my_apps.json()["applications"]) == 1
    assert res_my_apps.json()["applications"][0]["posting_title"] == "Senior Compliance Analyst"

