import csv
import io

import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token
from app.database import get_db
from app.main import app
from app.models import DataChangeHistory, Employee, JobRole, RoleResponsibility, RoleSkillMapping, Skill, SkillLibraryMetadata, User
from app.services.company_framework_import import COLUMNS, template_bytes


@pytest.mark.parametrize("extension,approve", [("xlsx", True), ("csv", False)])
def test_company_workbook_uses_the_existing_review_queue(db_session, extension, approve):
    with db_session.bind.connect() as connection, connection.begin() as transaction:
        with Session(bind=connection, join_transaction_mode="create_savepoint") as db:
            users = [
                User(email=f"complete-framework-{role}-{company}@example.test", full_name="Framework reviewer",
                     hashed_password="fixture", role=role, company_id=company, is_active=True)
                for role, company in [("platform_admin", None), ("org_admin", "C001"), ("org_admin", "C002")]
            ]
            db.add_all(users)
            db.commit()
            uploader, reviewer, other = [
                {"Authorization": f"Bearer {create_access_token(user)}"} for user in users
            ]
            existing_mapping = db.get(RoleSkillMapping, "PX-R001-S001")
            initial_level = existing_mapping.required_level
            next_level = 5 if initial_level != 5 else 4
            role_name = db.get(JobRole, "R001").job_title
            skill_name = db.get(Skill, "S001").name
            existing = {
                "role_name": role_name, "skill_name": skill_name, "pixel_id": existing_mapping.pixel_id,
                "required_proficiency": next_level, "requirement_type": "Preferred", "importance": "Medium",
            }
            source = load_workbook(io.BytesIO(template_bytes("xlsx")[0]))
            assert source.sheetnames == ["Framework", "Instructions"]
            workbook = source.active
            sample = list(next(workbook.iter_rows(min_row=2, max_row=2, values_only=True)))
            mixed_rows = [sample, sample, [existing.get(column, "") for column in COLUMNS]]
            workbook.delete_rows(2)
            for row in mixed_rows:
                workbook.append(row)
            if extension == "xlsx":
                file = io.BytesIO()
                source.save(file)
                payload = file.getvalue()
            else:
                file = io.StringIO()
                csv.writer(file).writerows([COLUMNS, *mixed_rows])
                payload = file.getvalue().encode()
            source.close()

            app.dependency_overrides[get_db] = lambda: db
            try:
                with TestClient(app) as client:
                    endpoint = "/api/v1/data-management"
                    preview = client.post(f"{endpoint}/preview", headers=uploader, data={
                        "dataset_type": "company_framework", "company_id": "C001", "overwrite_existing": "true",
                    }, files={"file": (f"company.{extension}", payload)})
                    assert preview.status_code == 200, preview.text
                    result = preview.json()
                    assert (result["valid_rows"], result["duplicate_rows"], result["error_rows"]) == (2, 1, 0), result
                    uid = result["batch_uid"]
                    assert result["preview_rows"][1]["pixel_id"] == existing_mapping.pixel_id
                    response = client.post(f"{endpoint}/confirm/{uid}", headers=uploader)
                    assert response.status_code == 200, response.text
                    proposal_id, = response.json()["batch"]["proposal_ids"]
                    path = f"/api/v1/org/mapping-proposals/{proposal_id}"
                    assert db.scalar(select(JobRole).where(JobRole.job_title == sample[1])) is None
                    assert db.get(RoleSkillMapping, existing_mapping.pixel_id).required_level == initial_level
                    assert client.get(f"{path}/import.csv", headers=reviewer).status_code == 200
                    assert client.get(f"{path}/import.csv", headers=other).status_code == 404
                    decision = {"approve": approve, "reason": "Check organisation framework and criteria"}
                    assert client.post(f"{path}/review", headers=other, json=decision).status_code == 404
                    response = client.post(f"{path}/review", headers=reviewer, json=decision)
                    assert response.status_code == 200, response.text
                    status = "Published" if approve else "Changes Requested"
                    response = client.get(f"/api/v1/org/mapping-proposals?batch_uid={uid}", headers=reviewer)
                    assert response.json()[0]["status"] == status
                    db.expire_all()
                    assert db.get(RoleSkillMapping, existing_mapping.pixel_id).required_level == (next_level if approve else initial_level)
                    role = db.scalar(select(JobRole).where(JobRole.job_title == sample[1]))
                    assert bool(role) == approve
                    if approve:
                        assert role.department.name == sample[0] and role.company_id == "C001"
                        assert db.scalar(select(RoleResponsibility).where(RoleResponsibility.role_id == role.id)).task_statement == sample[5]
                        mapping, = role.mappings
                        assert mapping.required_level == 3 and mapping.requirement_type == "Mandatory"
                        metadata = db.get(SkillLibraryMetadata, mapping.skill_id)
                        assert metadata.company_id == "C001" and metadata.details["proficiency_levels"]["L3"] == sample[17]
                        assert metadata.details["assessment_criteria"] == sample[-1]
                        detail = client.get(f"/api/v1/org/roles/{role.id}", headers=reviewer)
                        assert detail.status_code == 200, detail.text
                        assert detail.json()["responsibilities"] == [sample[5]]
                        assert detail.json()["categories"][0]["skills"][0]["level_descriptor"] == sample[17]
                        assert client.get(f"/api/v1/org/roles/{role.id}", headers=other).status_code == 403
                        competency = f"/api/v1/skills/{mapping.skill_id}/competencies/3"
                        assert client.get(competency, headers=other).status_code == 404
                        assert client.get(competency).status_code == 404
                        competency_response = client.get(competency, headers=reviewer)
                        assert competency_response.status_code == 200, competency_response.text
                        assert competency_response.json()["expected_performance"] == sample[17]
                        assert competency_response.json()["assessment_criteria"] == sample[-1].split("; ")
                        assert client.get(f"/api/v1/frameworks/{role.id}", headers=other).status_code == 404
                        assert client.get(f"/api/v1/frameworks/{role.id}").status_code == 404
                        retrieved = client.get(f"/api/v1/frameworks/{role.id}", headers=reviewer)
                        assert retrieved.status_code == 200, retrieved.text
                        assert retrieved.json()["framework"][0]["pixel_id"] == mapping.pixel_id

                        source_role = db.get(JobRole, "R001")
                        employee = Employee(
                            id="FRAMEWORK-VERIFY-EMP", full_name="Framework Verification Employee",
                            email="framework-employee@example.test", company_id="C001",
                            role_id=source_role.id, department_id=source_role.department_id,
                        )
                        db.add(employee)
                        db.commit()
                        gaps = client.get(f"/api/v1/org/employees/{employee.id}/gaps/{role.id}", headers=reviewer)
                        assert gaps.status_code == 200, gaps.text
                        assert any(item["pixel_id"] == mapping.pixel_id and item["required_level"] == 3 for item in gaps.json()["items"])
                        mobility = client.get(
                            f"/api/v1/mobility/readiness/{employee.id}/{role.id}", headers=reviewer,
                            params={"reason": "Verify published workforce skills"},
                        )
                        assert mobility.status_code == 200, mobility.text
                        assert mobility.json()["target_skills_count"] == 1
                        assert client.get(f"/api/v1/mobility/readiness/{employee.id}/{role.id}", headers=other).status_code == 404

                        assessment = client.post("/api/v1/assessments", headers=reviewer, json={
                            "title": "Imported framework assessment", "target_role_id": role.id,
                            "skills": [{"skill_id": mapping.skill_id, "target_level": 3}],
                        })
                        assert assessment.status_code == 201, assessment.text
                        assert assessment.json()["skills_count"] == 1
                        assert client.post("/api/v1/assessments", headers=other, json={
                            "title": "Cross-tenant assessment", "skills": [{"skill_id": mapping.skill_id}],
                        }).status_code == 404
                        plan = client.post("/api/v1/planning/plans", headers=reviewer, json={
                            "name": "Imported framework workforce demand",
                        })
                        assert plan.status_code == 201, plan.text
                        assert any(item["role_id"] == role.id for item in plan.json()["roles"])
                        assert any(item["skill_id"] == mapping.skill_id for item in plan.json()["skills"])
                    assert len(list(db.scalars(select(DataChangeHistory).where(
                        DataChangeHistory.entity_table == "mapping_change_proposals",
                        DataChangeHistory.entity_id == proposal_id,
                    )))) == 2
            finally:
                app.dependency_overrides.pop(get_db, None)
        transaction.rollback()
