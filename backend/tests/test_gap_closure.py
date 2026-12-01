import pytest
from types import SimpleNamespace
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token
from app.database import get_db
from app.main import app
from app.models import Employee, PixelEducationalReel, User
from app.services.org_portal import AssessmentRecord, compute_gap_analysis
from app.services.gap_closure import _match_reel
from datetime import date, datetime, timezone


@pytest.mark.parametrize("email", ["emp.finedge@rsf.local", "fresher@finedge.demo"])
def test_gap_closure_requires_independent_review(db_session, email, record_property):
    # The application commits at each workflow step. Roll back the whole journey afterwards.
    with db_session.get_bind().connect() as connection, connection.begin() as transaction:
        with Session(bind=connection, join_transaction_mode="create_savepoint", autoflush=False) as db:
            app.dependency_overrides[get_db] = lambda: db
            try:
                with TestClient(app) as client:
                    def account(login):
                        return db.scalar(select(User).where(User.email == login))

                    def headers(user):
                        return {"Authorization": f"Bearer {create_access_token(user)}"}

                    learner = account(email)
                    employee = db.get(Employee, learner.employee_id)
                    own = headers(learner)
                    hr = headers(account("hr@finedge.demo"))
                    champion = headers(account("expert@finedge.demo"))
                    outsider = headers(account("hr@medicore.demo"))
                    manager = headers(account("mgr.finedge@rsf.local"))
                    role_id = employee.role_id
                    path_url = f"/api/v1/learning/gap-path/{employee.id}/{role_id}"
                    gap_url = f"/api/v1/org/employees/{employee.id}/gaps/{role_id}"
                    readiness_url = f"/api/v1/org/employees/{employee.id}/career-readiness/{role_id}"
                    before = client.get(gap_url, headers=own).json()
                    readiness_before = client.get(readiness_url, headers=own)
                    assert readiness_before.status_code == 200
                    opened = client.post(path_url, headers=own)
                    record_property("path_open_ms", round(opened.elapsed.total_seconds() * 1000, 1))
                    assert opened.status_code == 200, opened.text
                    path = opened.json()
                    plan_id = path["plan_id"]
                    assert plan_id
                    assert len(path["items"]) > 1
                    assert client.get(path_url, headers=outsider).status_code == 403
                    reopened = client.post(path_url, headers=own)
                    record_property("path_reuse_ms", round(reopened.elapsed.total_seconds() * 1000, 1))
                    assert reopened.json()["plan_id"] == plan_id

                    gap = next(item for item in path["items"] if not item["learning_complete"])
                    reel = PixelEducationalReel(
                        reel_id="RSFGapTest1", reel_url="https://www.youtube.com/watch?v=RSFGapTest1",
                        category=gap["skill_name"].upper(), view_count=9_000_000_000,
                    )
                    db.add(reel)
                    db.flush()
                    refreshed = client.get(path_url, headers=own).json()
                    selected = next(row for row in refreshed["items"] if row["pixel_id"] == gap["pixel_id"])
                    assert selected["reel"]["id"] == reel.id
                    assert all(
                        row["reel"] is None or row["reel"]["id"] != reel.id
                        for row in refreshed["items"] if row["pixel_id"] != gap["pixel_id"]
                    )
                    assert gap["pixel_id"]
                    assert [row["level"] for row in gap["milestones"]] == list(
                        range(gap["current_level"] + 1, gap["required_level"] + 1)
                    )
                    assert not any(
                        row["skill_id"] in {item["skill_id"] for item in path["items"]}
                        for row in before["items"] if row["status"] in {"meets_requirement", "exceeds_requirement"}
                    )
                    assess_url = f"{path_url}/{gap['pixel_id']}/assessment"
                    assert client.post(assess_url, headers=own).status_code == 409
                    complete_url = f"/api/v1/learning/roadmaps/{plan_id}/items/{gap['item_id']}"
                    assert client.patch(complete_url, headers=own, json={"status": "completed"}).status_code == 200
                    assert client.get(gap_url, headers=own).json()["summary"] == before["summary"]

                    for reviewer, score, verified, expected in (
                        (manager if email.startswith("emp.") else hr, 10, True, "FAILED"),
                        (hr, 100, False, "FAILED"),
                        (champion, 100, True, "PASSED"),
                    ):
                        started = client.post(assess_url, headers=own)
                        assert started.status_code == 200, started.text
                        attempt_url = f"/api/v1/assessments/attempts/{started.json()['attempt_uid']}"
                        attempt = client.get(attempt_url, headers=own).json()
                        question = attempt["questions"][0]["id"]
                        submitted = client.post(f"{attempt_url}/submit", headers=own, json={
                            "answers": [{"question_id": question, "answer": "Evidence and demonstration of a role-relevant exercise."}],
                        })
                        assert submitted.json()["status"] == "UNDER_REVIEW", submitted.text
                        assert client.post(assess_url, headers=own).json() == {
                            "attempt_uid": attempt["attempt_uid"], "status": "UNDER_REVIEW",
                        }
                        evaluation = {
                            "question_scores": {str(question): score},
                            "mark_verified": verified,
                            "feedback": "Reviewed demonstration against the competency criteria.",
                        }
                        assert client.post(f"{attempt_url}/evaluate", headers=outsider, json=evaluation).status_code == 403
                        reviewed = client.post(f"{attempt_url}/evaluate", headers=reviewer, json=evaluation)
                        assert reviewed.status_code == 200, reviewed.text
                        assert reviewed.json()["status"] == expected
                        if not verified:
                            assert reviewed.json()["evaluator_feedback"].startswith("Validation declined.")
                        updated = client.get(gap_url, headers=own).json()
                        if expected != "PASSED":
                            assert updated["summary"] == before["summary"]
                        else:
                            assert next(row for row in updated["items"] if row["pixel_id"] == gap["pixel_id"])["actual_level"] == gap["required_level"]
                            assert gap["pixel_id"] not in {row["pixel_id"] for row in client.get(path_url, headers=own).json()["items"]}
                            assert client.get(readiness_url, headers=own).json()["overall_coverage_percent"] > readiness_before.json()["overall_coverage_percent"]
            finally:
                app.dependency_overrides.pop(get_db, None)
        transaction.rollback()


def test_pixel_reel_matches_skill_mentioned_in_broad_category():
    unrelated = SimpleNamespace(category="Code tips", description="SAST scans")
    sas = SimpleNamespace(category="Code tips", description="Build reports with SAS.")
    exact = SimpleNamespace(category="SAS (Base / Enterprise Guide)", description=None)
    skill = "SAS (Base / Enterprise Guide)"
    assert _match_reel(skill, [unrelated, sas]) is sas
    assert _match_reel(skill, [unrelated, sas, exact]) is exact
    assert _match_reel(skill, [unrelated]) is None


def test_explicit_tool_alternatives_count_as_one_requirement():
    options = [{
        "pixel_id": f"PX-{skill}", "skill_id": skill, "skill_name": skill,
        "category": "Testing", "importance": "High",
        "requirement_type": "Alternative: browser automation", "required_level": 3,
    } for skill in ("Selenium", "Playwright")]
    gap = compute_gap_analysis(options, {}, {})
    assert gap["summary"]["total_required_skills"] == 1
    assert len(gap["items"]) == 2
    assert sum(row["alternative_recommended"] for row in gap["items"]) == 1
    selenium = AssessmentRecord(
        assessment_uid="ASM-SYNTHETIC", skill_id="Selenium", assessed_level=3,
        provenance="Validated", assessed_on=date.today(), recorded_at=datetime.now(timezone.utc),
        assessor_name="Test reviewer", evidence="Demonstrated", source_system="test", record_id=1,
    )
    closed = compute_gap_analysis(options, {"Selenium": [selenium]}, {})
    assert closed["summary"]["demonstrated_coverage_percent"] == 100
    assert [row["skill_id"] for row in closed["items"]] == ["Selenium"]
