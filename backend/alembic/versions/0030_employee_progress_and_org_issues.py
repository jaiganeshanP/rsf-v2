"""Add Employee Skill Progress, Organisation Issues, and Employee Meeting Requests.

Revision ID: 0030_emp_progress_org_issues
Revises: 0029_employee_skill_intelligence
"""

import sqlalchemy as sa
from alembic import op

revision = "0030_emp_progress_org_issues"
down_revision = "0029_employee_skill_intelligence"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    existing_tables = set(inspector.get_table_names())

    # 1. Employee Skill Progress Table
    if "employee_skill_progress" not in existing_tables:
        op.create_table(
            "employee_skill_progress",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("employee_id", sa.String(32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False),
            sa.Column("skill_id", sa.String(32), sa.ForeignKey("skills.id", ondelete="CASCADE"), nullable=False),
            sa.Column("base_level", sa.Integer(), nullable=False, server_default="3"),
            sa.Column("progress_points", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.UniqueConstraint("employee_id", "skill_id", name="uq_emp_skill_progress"),
        )
        op.create_index("ix_employee_skill_progress_employee_id", "employee_skill_progress", ["employee_id"])
        op.create_index("ix_employee_skill_progress_skill_id", "employee_skill_progress", ["skill_id"])

    # 2. Organisation Issues Table
    if "organisation_issues" not in existing_tables:
        op.create_table(
            "organisation_issues",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("issue_uid", sa.String(64), unique=True, nullable=False),
            sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False),
            sa.Column("pixel_id", sa.String(64), nullable=True),
            sa.Column("title", sa.String(255), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("priority", sa.String(32), nullable=False, server_default="Medium"),
            sa.Column("status", sa.String(32), nullable=False, server_default="Open"),
            sa.Column("resolution_notes", sa.Text(), nullable=True),
            sa.Column("reported_by_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        )
        op.create_index("ix_organisation_issues_issue_uid", "organisation_issues", ["issue_uid"])
        op.create_index("ix_organisation_issues_company_id", "organisation_issues", ["company_id"])
        op.create_index("ix_organisation_issues_pixel_id", "organisation_issues", ["pixel_id"])

    # 3. Employee Meeting Requests Table
    if "employee_meeting_requests" not in existing_tables:
        op.create_table(
            "employee_meeting_requests",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("request_uid", sa.String(64), unique=True, nullable=False),
            sa.Column("employee_id", sa.String(32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False),
            sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False),
            sa.Column("meeting_with", sa.String(32), nullable=False),
            sa.Column("agenda", sa.String(255), nullable=False),
            sa.Column("proposed_date", sa.String(64), nullable=True),
            sa.Column("notes", sa.Text(), nullable=True),
            sa.Column("status", sa.String(32), nullable=False, server_default="Requested"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        )
        op.create_index("ix_employee_meeting_requests_request_uid", "employee_meeting_requests", ["request_uid"])
        op.create_index("ix_employee_meeting_requests_employee_id", "employee_meeting_requests", ["employee_id"])
        op.create_index("ix_employee_meeting_requests_company_id", "employee_meeting_requests", ["company_id"])


def downgrade():
    op.drop_table("employee_meeting_requests")
    op.drop_table("organisation_issues")
    op.drop_table("employee_skill_progress")
