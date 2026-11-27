"""Regression tests for both framework upload methods (Mandatory Stakeholder Correction 7):
Method A: Role plus Job Description import ('job_descriptions' dataset).
Method B: Direct Role plus Skill plus Required Proficiency CSV/Excel import ('role_skill_mappings' dataset).
"""

import io
import pytest
from fastapi.testclient import TestClient
from openpyxl import Workbook
from sqlalchemy.orm import Session
from app.main import app
from app.database import get_db
from app.models import User
from app.auth import create_access_token, hash_password


def _super_admin_headers(client: TestClient) -> dict[str, str]:
    db_gen = app.dependency_overrides.get(get_db, None)
    if db_gen:
        db = next(db_gen())
    else:
        from app.database import SessionLocal
        db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == "superadmin@rsf.local").first()
        if user is None:
            user = User(
                email="superadmin@rsf.local",
                full_name="Super Admin",
                hashed_password=hash_password("SuperAdmin123!"),
                role="platform_admin",
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        token = create_access_token(user)
        return {"Authorization": f"Bearer {token}"}
    finally:
        db.close()


def test_upload_method_a_role_plus_job_description(client: TestClient):
    """Regression test Method A: Upload CSV containing role plus job description."""
    headers = _super_admin_headers(client)

    csv_content = (
        "external_posting_id,source_name,canonical_role,domain,industry,geography,posted_date,raw_title,source_url,jd_text,skills\n"
        "JD-REG-TEST-001,Enterprise SRE Feed,Site Reliability Engineer,Cloud & Infrastructure,Information Technology Services,Global,2026-06-15,Staff SRE,https://example.com/jobs/1,\"Lead production cluster reliability, SLO enforcement, and incident postmortems.\",Docker;Kubernetes;Linux\n"
    ).encode("utf-8")

    prev_resp = client.post(
        "/api/v1/data-management/preview",
        headers=headers,
        data={"dataset_type": "job_descriptions", "overwrite_existing": "true"},
        files={"file": ("jds.csv", csv_content, "text/csv")},
    )
    assert prev_resp.status_code == 200, f"Preview failed: {prev_resp.text}"
    pbody = prev_resp.json()
    assert pbody["total_rows"] >= 1
    assert pbody["valid_rows"] >= 1
    batch_uid = pbody["batch_uid"]

    # Confirm import
    conf_resp = client.post(
        f"/api/v1/data-management/confirm/{batch_uid}",
        headers=headers,
    )
    assert conf_resp.status_code == 200, f"Confirm failed: {conf_resp.text}"
    cbody = conf_resp.json()
    assert "batch" in cbody
    assert cbody["batch"]["batch_uid"] == batch_uid


def test_upload_method_b_direct_role_skill_proficiency(client: TestClient):
    """Regression test Method B: Direct role plus skill plus required proficiency CSV/Excel import."""
    headers = _super_admin_headers(client)

    # 1. Test CSV format
    csv_content = (
        "role_id,skill_id,required_proficiency,requirement_type,importance,status\n"
        "R001,S001,4,Mandatory,High,Active\n"
    ).encode("utf-8")

    prev_resp = client.post(
        "/api/v1/data-management/preview",
        headers=headers,
        data={"dataset_type": "role_skill_mappings", "overwrite_existing": "true"},
        files={"file": ("mappings.csv", csv_content, "text/csv")},
    )
    assert prev_resp.status_code == 200, f"CSV preview failed: {prev_resp.text}"
    pbody = prev_resp.json()
    assert pbody["total_rows"] == 1
    assert pbody["valid_rows"] == 1
    batch_uid_csv = pbody["batch_uid"]

    # Confirm CSV import
    conf_resp = client.post(
        f"/api/v1/data-management/confirm/{batch_uid_csv}",
        headers=headers,
    )
    assert conf_resp.status_code == 200, f"CSV confirm failed: {conf_resp.text}"

    # 2. Test Excel (.xlsx) format
    wb = Workbook()
    ws = wb.active
    ws.append(["role_id", "skill_id", "required_proficiency", "requirement_type", "importance", "status"])
    ws.append(["R001", "S002", 3, "Preferred", "Medium", "Active"])
    buf = io.BytesIO()
    wb.save(buf)

    prev_xlsx = client.post(
        "/api/v1/data-management/preview",
        headers=headers,
        data={"dataset_type": "role_skill_mappings", "overwrite_existing": "true"},
        files={
            "file": (
                "mappings.xlsx",
                buf.getvalue(),
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        },
    )
    assert prev_xlsx.status_code == 200, f"XLSX preview failed: {prev_xlsx.text}"
    xbody = prev_xlsx.json()
    assert xbody["total_rows"] == 1
    assert xbody["valid_rows"] == 1
    batch_uid_xlsx = xbody["batch_uid"]

    # Confirm Excel import
    conf_xlsx = client.post(
        f"/api/v1/data-management/confirm/{batch_uid_xlsx}",
        headers=headers,
    )
    assert conf_xlsx.status_code == 200, f"XLSX confirm failed: {conf_xlsx.text}"


@pytest.mark.parametrize("extension", ["csv", "xlsx"])
def test_scoped_framework_import_reviews_new_and_existing_mappings(db_session, extension):
    from app.models import RoleSkillMapping, MappingDraft

    columns = ["role_id", "skill_id", "required_proficiency", "requirement_type", "importance"]
    rows = [
        ["R001", "S005", "3", "Preferred", "Medium"],
        ["R001", "S005", "3", "Preferred", "Medium"],
        ["R001", "S003", "2", "Mandatory", "High"],
        ["R001", "S006", "9", "Mandatory", "High"],
    ]
    if extension == "xlsx":
        workbook = Workbook()
        workbook.active.append(columns)
        for row in rows:
            workbook.active.append(row)
        stream = io.BytesIO()
        workbook.save(stream)
        payload = stream.getvalue()
    else:
        payload = "\n".join(",".join(row) for row in [columns, *rows]).encode()

    with db_session.bind.connect() as connection, connection.begin() as transaction:
        with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
            users = [
                User(email="scoped-import@fixture.invalid", full_name="Platform reviewer",
                     hashed_password="fixture", role="platform_admin", is_active=True),
                User(email="scoped-other@fixture.invalid", full_name="Other tenant",
                     hashed_password="fixture", role="org_admin", company_id="C002", is_active=True),
            ]
            db.add_all(users)
            db.commit()
            headers, other_headers = [
                {"Authorization": f"Bearer {create_access_token(user)}"} for user in users
            ]
            app.dependency_overrides[get_db] = lambda: db
            try:
                with TestClient(app) as browser:
                    endpoint = "/api/v1/data-management"
                    org = "/api/v1/org"

                    def preview(company, auth=headers):
                        return browser.post(f"{endpoint}/preview", headers=auth, data={
                            "dataset_type": "role_skill_mappings", "company_id": company,
                            "overwrite_existing": "true",
                        }, files={"file": (f"framework.{extension}", payload)})

                    assert preview("C001", other_headers).status_code == 403
                    wrong_scope = preview("C002").json()
                    assert wrong_scope["error_rows"] == 4
                    response = preview("C001")
                    assert response.status_code == 200, response.text
                    data = response.json()
                    assert (data["valid_rows"], data["duplicate_rows"], data["error_rows"]) == (2, 1, 1)
                    assert {row["action"] for row in data["preview_rows"]} == {"Create mapping", "Update mapping"}
                    uid = data["batch_uid"]
                    assert browser.get(f"{endpoint}/history?company_id=C002", headers=headers).json()["batches"][0]["batch_uid"] != uid
                    assert browser.post(f"{endpoint}/confirm/{uid}", headers=other_headers).status_code == 404
                    confirmed = browser.post(f"{endpoint}/confirm/{uid}", headers=headers)
                    assert confirmed.status_code == 200, confirmed.text
                    proposal_ids = confirmed.json()["batch"]["proposal_ids"]
                    assert len(proposal_ids) == 2
                    queue = f"{org}/mapping-proposals?batch_uid={uid}"
                    assert {item["id"] for item in browser.get(queue, headers=headers).json()} == set(proposal_ids)
                    assert browser.get(queue, headers=other_headers).json() == []
                    assert browser.post(f"{endpoint}/confirm/{uid}", headers=headers).status_code == 400
                    db.expire_all()
                    assert db.get(RoleSkillMapping, "PX-R001-S005") is None
                    assert db.get(RoleSkillMapping, "PX-R001-S003").required_level == 3
                    assert db.query(MappingDraft).filter_by(pixel_id="PX-R001-S005").one().status == "Draft"
                    assert preview("C001").json()["valid_rows"] == 0
                    decision = {"approve": True, "reason": "Verified against organisation framework"}
                    for proposal_id in proposal_ids:
                        path = f"{org}/mapping-proposals/{proposal_id}/review"
                        assert browser.post(path, headers=other_headers, json=decision).status_code == 404
                        reviewed = browser.post(path, headers=headers, json=decision)
                        assert reviewed.status_code == 200, reviewed.text
                        assert reviewed.json()["status"] == "Published"
                    db.expire_all()
                    assert db.get(RoleSkillMapping, "PX-R001-S005").required_level == 3
                    assert db.get(RoleSkillMapping, "PX-R001-S003").required_level == 2
                    assert browser.post(f"{endpoint}/rollback/{uid}", headers=headers).status_code == 400
            finally:
                app.dependency_overrides.pop(get_db, None)
        transaction.rollback()
