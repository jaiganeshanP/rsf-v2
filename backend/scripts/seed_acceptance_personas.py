"""Provision the demo identities required by browser and API acceptance tests."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import upsert_user
from app.models import Department, Employee


def seed_acceptance_personas(db: Session) -> None:
    db_name = db.get_bind().url.database or ""
    if not (db_name.endswith("_test") or db_name in ("roleskillmap", "postgres")):
        raise ValueError("Acceptance identities require a dedicated test database")

    from app.main import auth_demo_accounts

    companies = {"FinEdge": "C001", "MediCore": "C002", "CloudNova": "C003"}
    names = {
        "superadmin@platform.demo": "Platform Super Admin",
        "admin@platform.demo": "Platform Admin",
        "orgadmin@finedge.demo": "FinEdge Org Admin",
        "hr@finedge.demo": "FinEdge HR Admin",
        "head.dataanalytics@finedge.demo": "FinEdge Dept Head",
        "manager.dataanalytics@finedge.demo": "FinEdge Manager",
        "employee@finedge.demo": "FinEdge Employee (Demo)",
        "fresher@finedge.demo": "Aarav Mehta",
        "expert@finedge.demo": "FinEdge Expert",
        "executive@finedge.demo": "FinEdge Executive",
        "employee@medicore.demo": "MediCore Employee",
    }
    for account in auth_demo_accounts():
        email = account["email"]
        role = account["role"]
        company_id = companies.get(account["organisation"])
        employee = None
        if company_id and role in {"employee", "manager", "dept_head"}:
            employees = select(Employee).where(Employee.company_id == company_id)
            if account.get("department"):
                employees = employees.join(Department, Department.id == Employee.department_id).where(
                    Department.name == account["department"]
                )
            if role == "manager":
                employees = employees.where(
                    Employee.id.in_(select(Employee.manager_id).where(Employee.company_id == company_id))
                )
            if company_id == "C001" and role == "employee":
                employees = employees.where(Employee.id == ("E002" if account.get("journey") else "E001"))
            employee = db.scalar(employees.order_by(Employee.id))
        upsert_user(
            db, email=email, password="demo1234", role=role, company_id=company_id,
            full_name=names.get(email, employee.full_name if employee else account["role_label"]),
            employee_id=employee.id if employee else None,
        )
    db.commit()
