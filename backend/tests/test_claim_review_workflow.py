import pytest

from app.auth import create_access_token, hash_password
from app.database import get_db
from app.main import app
from app.models import Employee, JobRole, User, AssessmentAuditLog, EmployeeSkillAssessment
from tests.test_framework_generator import gen_client


@pytest.mark.parametrize("reviewer_role", ["manager", "expert"])
def test_claim_request_requires_independent_authorised_validation(gen_client, reviewer_role):
    provider = app.dependency_overrides[get_db]()
    db = next(provider)
    role = db.query(JobRole).first()
    manager = Employee(id="REVIEW-MANAGER", company_id=role.company_id,
                       department_id=role.department_id, role_id=role.id,
                       full_name="Assessor", email="review-manager@example.org")
    employee = Employee(id="REVIEW-EMPLOYEE", company_id=role.company_id,
                        department_id=role.department_id, role_id=role.id,
                        manager_id=manager.id, full_name="Learner", email="review-employee@example.org")
    db.add(manager)
    db.flush()
    db.add(employee)
    db.flush()
    users = []
    for person, user_role in [(manager, reviewer_role), (employee, "employee")]:
        user = User(email=person.email, full_name=person.full_name,
                    hashed_password=hash_password("review-password"), role=user_role,
                    company_id=person.company_id, employee_id=person.id)
        db.add(user)
        users.append(user)
    db.commit()
    reviewer_headers, employee_headers = [
        {"Authorization": f"Bearer {create_access_token(user)}"} for user in users]
    try:
        response = gen_client.post("/api/v1/validation/evidence", headers=employee_headers,
            json={"processing_consent_granted": True,
                  "declared_skills": [{"skill_id": "S002", "claimed_level": 4,
                                       "notes": "Project implementation submitted for review"}]})
        assert response.status_code == 200, response.text
        uid = response.json()["claims"][0]["claim_uid"]
        assert db.query(EmployeeSkillAssessment).filter_by(employee_id=employee.id).count() == 0
        assert gen_client.post(f"/api/v1/validation/claims/{uid}/request-review", headers=employee_headers).status_code == 200
        assert gen_client.get("/api/v1/validation/review-requests", headers=employee_headers).status_code == 403
        queue = gen_client.get("/api/v1/validation/review-requests", headers=reviewer_headers)
        assert queue.status_code == 200
        assert queue.json()[0]["claim_uid"] == uid
        decision = {"assessed_level": 2, "evidence": "Independent practical assessment demonstrated level two outcomes."}
        assert gen_client.post(f"/api/v1/validation/claims/{uid}/validate", headers=employee_headers, json=decision).status_code == 403
        validated = gen_client.post(f"/api/v1/validation/claims/{uid}/validate", headers=reviewer_headers, json=decision)
        assert validated.status_code == 200, validated.text
        assert validated.json()["assessed_level"] == 2
        assert gen_client.post(f"/api/v1/validation/claims/{uid}/validate", headers=reviewer_headers, json=decision).status_code == 409
        consent = db.query(AssessmentAuditLog).filter_by(action="evidence_consent_recorded").one()
        assert consent.details_json["local_processing_consent"] is True
        assert db.query(EmployeeSkillAssessment).filter_by(employee_id=employee.id).one().assessed_level == 2
    finally:
        db.close()
        provider.close()
