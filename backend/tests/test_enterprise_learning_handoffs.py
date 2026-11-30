from datetime import date, timedelta

from sqlalchemy import func, select

from app.auth import create_access_token
from app.models import Employee, EmployeeSkillAssessment, JobRole, LearningPlan, LearningTask, User, UserNotification


def test_manager_task_completion_updates_learning_without_adding_proficiency(client, db_session):
    def headers(email):
        account = db_session.scalar(select(User).where(User.email == email))
        assert account is not None
        return {"Authorization": f"Bearer {create_access_token(account)}"}

    manager = headers("mgr.finedge@rsf.local")
    member = headers("emp.finedge@rsf.local")
    outsider = headers("hr@medicore.demo")
    employee = db_session.get(Employee, "E001")
    role = db_session.get(JobRole, employee.role_id)
    assessments = select(func.count(EmployeeSkillAssessment.id)).where(EmployeeSkillAssessment.employee_id == employee.id)
    before = db_session.scalar(assessments)
    db_session.query(UserNotification).filter(
        UserNotification.category == "TASK_APPROVED",
        UserNotification.title == "Task Approved: Evidence review learning task"
    ).delete(synchronize_session=False)
    db_session.commit()
    response = client.post("/api/v1/managers/team/tasks", headers=manager, json={
        "employee_id": employee.id, "skill_id": "S001", "title": "Evidence review learning task",
        "due_date": (date.today() + timedelta(days=5)).isoformat(), "estimated_minutes": 60,
    })
    assert response.status_code == 200, response.text
    task = db_session.get(LearningTask, response.json()["id"])
    assert task.plan.target_role_title == role.job_title
    assert task.plan_item.skill_name != task.skill_id
    assert task.plan.progress_percent == 0
    link = f"/api/v1/me/learning/tasks/{task.id}/submit"
    submitted = client.post(link, headers=member, json={"notes": "Completed the documented exercise.", "actual_minutes_spent": 60})
    assert submitted.status_code == 200, submitted.text
    assert submitted.json()["status"] == "submitted"
    review = f"/api/v1/managers/team/tasks/{task.id}"
    assert client.patch(review, headers=outsider, json={"review_status": "approved"}).status_code == 403
    result = client.patch(review, headers=manager, json={"review_status": "approved"})
    assert result.status_code == 200, result.text
    assert result.json()["status"] == "completed"
    db_session.refresh(task.plan)
    assert task.plan.progress_percent == 100
    assert db_session.scalar(assessments) == before
    assert client.patch(review, headers=manager, json={"review_status": "approved"}).status_code == 200
    assert db_session.scalar(select(func.count(UserNotification.id)).where(
        UserNotification.category == "TASK_APPROVED", UserNotification.title == f"Task Approved: {task.title}",
    )) == 1


def test_primary_and_secondary_career_destinations_create_separate_gap_plans(client, db_session):
    employee = db_session.get(Employee, "E001")
    account = db_session.scalar(select(User).where(User.email == "emp.finedge@rsf.local"))
    headers = {"Authorization": f"Bearer {create_access_token(account)}"}
    for slot, role_id in (("PRIMARY", "R002"), ("SECONDARY", "R008")):
        response = client.post("/api/v1/mobility/aspirations", headers=headers, json={
            "aspiration_type": slot, "target_role_id": role_id,
        })
        assert response.status_code == 201, response.text
        aspiration = response.json()
        assert aspiration["shared_with_manager"] is False
        unmet = {skill["skill_id"]: skill["required_level"] for skill in aspiration["readiness"]["skills"] if not skill["is_met"]}
        plan = db_session.scalar(select(LearningPlan).where(
            LearningPlan.employee_id == employee.id, LearningPlan.target_role_id == role_id,
            LearningPlan.plan_type == "role_elevation",
        ))
        assert unmet and plan is not None
        assert plan.is_active_primary == (slot == "PRIMARY")
        assert {item.skill_id: item.target_level for item in plan.items if item.gap > 0} == unmet
