"""Add Employee Skill History, Proficiency Change Requests, and Learning Task Extensions.

Revision ID: 0029_employee_skill_intelligence
Revises: 0028_universal_occ_intel
"""

import sqlalchemy as sa
from alembic import op

revision = "0029_employee_skill_intelligence"
down_revision = "0028_universal_occ_intel"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Employee Skill History
    op.create_table(
        "employee_skill_history",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False),
        sa.Column("employee_id", sa.String(32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_id", sa.String(32), sa.ForeignKey("skills.id", ondelete="CASCADE"), nullable=False),
        sa.Column("previous_level", sa.Integer(), nullable=True),
        sa.Column("new_level", sa.Integer(), nullable=False),
        sa.Column("change_source", sa.String(64), nullable=False),
        sa.Column("evidence_id", sa.String(64), nullable=True),
        sa.Column("evidence_summary", sa.Text(), nullable=True),
        sa.Column("approved_by", sa.String(64), nullable=True),
        sa.Column("effective_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_emp_skill_hist_emp_id", "employee_skill_history", ["employee_id"])
    op.create_index("ix_emp_skill_hist_company_id", "employee_skill_history", ["company_id"])
    op.create_index("ix_emp_skill_hist_skill_id", "employee_skill_history", ["skill_id"])
    op.create_index("ix_emp_skill_hist_emp_skill", "employee_skill_history", ["employee_id", "skill_id"])

    # 2. Proficiency Change Requests
    op.create_table(
        "proficiency_change_requests",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("request_uid", sa.String(64), unique=True, nullable=False),
        sa.Column("company_id", sa.String(32), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False),
        sa.Column("employee_id", sa.String(32), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_id", sa.String(32), sa.ForeignKey("skills.id", ondelete="CASCADE"), nullable=False),
        sa.Column("current_level", sa.Integer(), nullable=True),
        sa.Column("requested_level", sa.Integer(), nullable=False),
        sa.Column("project_name", sa.String(255), nullable=False),
        sa.Column("project_description", sa.Text(), nullable=False),
        sa.Column("repository_url", sa.String(512), nullable=True),
        sa.Column("supporting_documents", sa.Text(), nullable=True),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="submitted"),
        sa.Column("assigned_reviewer_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("reviewer_feedback", sa.Text(), nullable=True),
        sa.Column("decision_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_prof_req_uid", "proficiency_change_requests", ["request_uid"])
    op.create_index("ix_prof_req_employee_id", "proficiency_change_requests", ["employee_id"])
    op.create_index("ix_prof_req_company_id", "proficiency_change_requests", ["company_id"])
    op.create_index("ix_prof_req_skill_id", "proficiency_change_requests", ["skill_id"])
    op.create_index("ix_prof_req_status", "proficiency_change_requests", ["status"])

    # 3. Additive columns for learning_tasks
    op.add_column("learning_tasks", sa.Column("assigned_by", sa.String(64), nullable=True))
    op.add_column("learning_tasks", sa.Column("priority", sa.String(16), nullable=False, server_default="medium"))
    op.add_column("learning_tasks", sa.Column("progress_percent", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("learning_tasks", sa.Column("evidence", sa.Text(), nullable=True))
    op.add_column("learning_tasks", sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("learning_tasks", sa.Column("review_status", sa.String(32), nullable=True))


def downgrade():
    op.drop_column("learning_tasks", "review_status")
    op.drop_column("learning_tasks", "submitted_at")
    op.drop_column("learning_tasks", "evidence")
    op.drop_column("learning_tasks", "progress_percent")
    op.drop_column("learning_tasks", "priority")
    op.drop_column("learning_tasks", "assigned_by")

    op.drop_table("proficiency_change_requests")
    op.drop_table("employee_skill_history")

