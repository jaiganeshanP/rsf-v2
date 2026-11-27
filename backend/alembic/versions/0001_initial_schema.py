"""Initial RoleSkillMap schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-11-10 14:47:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("industry_domain", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "proficiency_levels",
        sa.Column("level", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=64), nullable=False),
        sa.Column("descriptor", sa.Text(), nullable=False),
        sa.Column("source_level_id", sa.String(length=32), nullable=True),
        sa.PrimaryKeyConstraint("level"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "skills",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=255), nullable=False),
        sa.Column("definition", sa.Text(), nullable=False),
        sa.Column("skill_type", sa.String(length=128), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_skills_category", "skills", ["category"])
    op.create_index("ix_skills_name", "skills", ["name"])

    op.create_table(
        "trend_taxonomy",
        sa.Column("trend", sa.String(length=32), nullable=False),
        sa.Column("meaning", sa.Text(), nullable=False),
        sa.Column("evidence_needed", sa.Text(), nullable=False),
        sa.Column("displayed_in_framework", sa.Boolean(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("trend"),
    )

    op.create_table(
        "trend_examples",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("trend", sa.String(length=32), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("role_name", sa.String(length=255), nullable=False),
        sa.Column("skill_name", sa.String(length=255), nullable=False),
        sa.Column("required_level_label", sa.String(length=64), nullable=False),
        sa.Column("requirement_type", sa.String(length=64), nullable=False),
        sa.Column("why", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "trend", "industry", "role_name", "skill_name", name="uq_trend_example_key"
        ),
    )
    op.create_index("ix_trend_examples_industry", "trend_examples", ["industry"])
    op.create_index("ix_trend_examples_trend", "trend_examples", ["trend"])

    op.create_table(
        "import_runs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_filename", sa.String(length=255), nullable=False),
        sa.Column("source_sha256", sa.String(length=64), nullable=False),
        sa.Column(
            "reconciliation_json",
            sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql"),
            nullable=False,
        ),
        sa.Column("passed", sa.Boolean(), nullable=False),
        sa.Column(
            "imported_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "departments",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("company_id", "name", name="uq_departments_company_name"),
    )
    op.create_index("ix_departments_company_id", "departments", ["company_id"])

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=True),
        sa.Column("employee_id", sa.String(length=32), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "role IN ('platform_admin', 'hr_admin', 'manager', 'employee')",
            name="ck_users_role",
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_users_company_id", "users", ["company_id"])
    op.create_index("ix_users_email", "users", ["email"])
    op.create_index("ix_users_role", "users", ["role"])

    op.create_table(
        "job_roles",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("department_id", sa.String(length=32), nullable=False),
        sa.Column("job_title", sa.String(length=255), nullable=False),
        sa.Column("job_family", sa.String(length=255), nullable=False),
        sa.Column("career_level", sa.String(length=64), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["department_id"], ["departments.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_job_roles_company_id", "job_roles", ["company_id"])
    op.create_index("ix_job_roles_department_id", "job_roles", ["department_id"])
    op.create_index("ix_job_roles_industry", "job_roles", ["industry"])
    op.create_index("ix_job_roles_job_family", "job_roles", ["job_family"])
    op.create_index("ix_job_roles_job_title", "job_roles", ["job_title"])

    op.create_table(
        "employees",
        sa.Column("id", sa.String(length=32), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("department_id", sa.String(length=32), nullable=False),
        sa.Column("role_id", sa.String(length=32), nullable=False),
        sa.Column("manager_id", sa.String(length=32), nullable=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("is_synthetic_demo", sa.Boolean(), server_default="true", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["department_id"], ["departments.id"]),
        sa.ForeignKeyConstraint(["role_id"], ["job_roles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_employees_company_id", "employees", ["company_id"])
    op.create_index("ix_employees_department_id", "employees", ["department_id"])
    op.create_index("ix_employees_manager_id", "employees", ["manager_id"])
    op.create_index("ix_employees_role_id", "employees", ["role_id"])

    op.create_table(
        "fcpr_provisional",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("role_id", sa.String(length=32), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("function_id", sa.String(length=64), nullable=False),
        sa.Column("function_text", sa.Text(), nullable=False),
        sa.Column("task_id", sa.String(length=64), nullable=False),
        sa.Column("task_text", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=255), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["role_id"], ["job_roles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("role_id", "function_id", "task_id", name="uq_fcpr_role_func_task"),
    )
    op.create_index("ix_fcpr_provisional_company_id", "fcpr_provisional", ["company_id"])
    op.create_index("ix_fcpr_provisional_role_id", "fcpr_provisional", ["role_id"])

    op.create_table(
        "role_skill_mappings",
        sa.Column("pixel_id", sa.String(length=64), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("department_id", sa.String(length=32), nullable=False),
        sa.Column("role_id", sa.String(length=32), nullable=False),
        sa.Column("skill_id", sa.String(length=32), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("required_level", sa.Integer(), nullable=False),
        sa.Column("requirement_type", sa.String(length=64), nullable=False),
        sa.Column("importance", sa.String(length=32), nullable=False),
        sa.Column("lifecycle_status", sa.String(length=32), nullable=False),
        sa.Column("skill_trend", sa.String(length=32), nullable=False),
        sa.Column("demand_direction", sa.String(length=32), nullable=False),
        sa.Column("observation_period", sa.String(length=64), nullable=False),
        sa.Column("trend_rationale", sa.Text(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column(
            "evidence_status", sa.String(length=32), server_default="Unverified", nullable=False
        ),
        sa.Column("archived_on", sa.Date(), nullable=True),
        sa.Column("archive_reason_category", sa.String(length=128), nullable=True),
        sa.Column("archive_reason", sa.Text(), nullable=True),
        sa.Column("review_flag", sa.Boolean(), server_default="false", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("required_level BETWEEN 1 AND 5", name="ck_mapping_required_level"),
        sa.CheckConstraint(
            "lifecycle_status IN ('Active', 'Archived')", name="ck_mapping_lifecycle_status"
        ),
        sa.CheckConstraint(
            "(lifecycle_status = 'Archived' AND skill_trend = 'Archived') OR "
            "(lifecycle_status = 'Active' AND skill_trend IN ('Current', 'Emerging', 'Declining'))",
            name="ck_mapping_lifecycle_trend_sync",
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["department_id"], ["departments.id"]),
        sa.ForeignKeyConstraint(["required_level"], ["proficiency_levels.level"]),
        sa.ForeignKeyConstraint(["role_id"], ["job_roles.id"]),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"]),
        sa.PrimaryKeyConstraint("pixel_id"),
        sa.UniqueConstraint("company_id", "role_id", "skill_id", name="uq_mapping_company_role_skill"),
    )
    op.create_index("ix_role_skill_mappings_company_id", "role_skill_mappings", ["company_id"])
    op.create_index("ix_role_skill_mappings_department_id", "role_skill_mappings", ["department_id"])
    op.create_index("ix_role_skill_mappings_industry", "role_skill_mappings", ["industry"])
    op.create_index(
        "ix_role_skill_mappings_lifecycle_status", "role_skill_mappings", ["lifecycle_status"]
    )
    op.create_index("ix_role_skill_mappings_role_id", "role_skill_mappings", ["role_id"])
    op.create_index("ix_role_skill_mappings_skill_id", "role_skill_mappings", ["skill_id"])
    op.create_index("ix_role_skill_mappings_skill_trend", "role_skill_mappings", ["skill_trend"])

    op.create_table(
        "employee_skill_assessments",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("assessment_uid", sa.String(length=64), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("employee_id", sa.String(length=32), nullable=False),
        sa.Column("skill_id", sa.String(length=32), nullable=False),
        sa.Column("assessed_level", sa.Integer(), nullable=False),
        sa.Column("provenance", sa.String(length=32), nullable=False),
        sa.Column("assessed_on", sa.Date(), nullable=False),
        sa.Column("assessor_id", sa.String(length=64), nullable=True),
        sa.Column("assessor_name", sa.String(length=255), nullable=True),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column("source_system", sa.String(length=64), nullable=False),
        sa.Column("source_key", sa.String(length=128), nullable=True),
        sa.Column("is_synthetic_demo", sa.Boolean(), server_default="false", nullable=False),
        sa.Column(
            "recorded_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("assessed_level BETWEEN 1 AND 5", name="ck_assessment_level"),
        sa.CheckConstraint(
            "provenance IN ('Validated', 'Manager assessed', 'Self-assessed', 'Unknown')",
            name="ck_assessment_provenance",
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["employee_id"], ["employees.id"]),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("assessment_uid"),
        sa.UniqueConstraint("source_key"),
    )
    op.create_index(
        "ix_employee_skill_assessments_company_id", "employee_skill_assessments", ["company_id"]
    )
    op.create_index(
        "ix_employee_skill_assessments_employee_id", "employee_skill_assessments", ["employee_id"]
    )
    op.create_index(
        "ix_employee_skill_assessments_provenance", "employee_skill_assessments", ["provenance"]
    )
    op.create_index(
        "ix_employee_skill_assessments_recorded_at", "employee_skill_assessments", ["recorded_at"]
    )
    op.create_index(
        "ix_employee_skill_assessments_skill_id", "employee_skill_assessments", ["skill_id"]
    )

    op.create_table(
        "mapping_lifecycle_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("pixel_id", sa.String(length=64), nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=False),
        sa.Column("action", sa.String(length=32), nullable=False),
        sa.Column("actor_user_id", sa.Integer(), nullable=True),
        sa.Column("reason_category", sa.String(length=128), nullable=True),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("previous_trend", sa.String(length=32), nullable=False),
        sa.Column("previous_requirement_type", sa.String(length=64), nullable=False),
        sa.Column("previous_level", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["pixel_id"], ["role_skill_mappings.pixel_id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_mapping_lifecycle_events_company_id", "mapping_lifecycle_events", ["company_id"]
    )
    op.create_index(
        "ix_mapping_lifecycle_events_pixel_id", "mapping_lifecycle_events", ["pixel_id"]
    )

    op.create_table(
        "pixel_id_crosswalk",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("old_role_skill_id", sa.String(length=64), nullable=False),
        sa.Column("old_framework_id", sa.String(length=64), nullable=False),
        sa.Column("pixel_id", sa.String(length=64), nullable=False),
        sa.Column("role_id", sa.String(length=32), nullable=False),
        sa.Column("skill_id", sa.String(length=32), nullable=False),
        sa.Column("lifecycle_status", sa.String(length=32), nullable=False),
        sa.Column("where_it_appears", sa.String(length=128), nullable=False),
        sa.ForeignKeyConstraint(["pixel_id"], ["role_skill_mappings.pixel_id"]),
        sa.ForeignKeyConstraint(["role_id"], ["job_roles.id"]),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("old_role_skill_id", "pixel_id", name="uq_crosswalk_old_rs_pixel"),
    )
    op.create_index(
        "ix_pixel_id_crosswalk_old_framework_id", "pixel_id_crosswalk", ["old_framework_id"]
    )
    op.create_index(
        "ix_pixel_id_crosswalk_old_role_skill_id", "pixel_id_crosswalk", ["old_role_skill_id"]
    )
    op.create_index("ix_pixel_id_crosswalk_pixel_id", "pixel_id_crosswalk", ["pixel_id"])

    op.create_table(
        "trend_changes",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("pixel_id", sa.String(length=64), nullable=False),
        sa.Column("role_name", sa.String(length=255), nullable=False),
        sa.Column("skill_name", sa.String(length=255), nullable=False),
        sa.Column("industry", sa.String(length=255), nullable=False),
        sa.Column("trend_previous", sa.String(length=32), nullable=False),
        sa.Column("trend_current", sa.String(length=32), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["pixel_id"], ["role_skill_mappings.pixel_id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pixel_id", name="uq_trend_changes_pixel_id"),
    )
    op.create_index("ix_trend_changes_pixel_id", "trend_changes", ["pixel_id"])

    op.execute(
        """
        CREATE VIEW active_role_skill_mappings AS
        SELECT * FROM role_skill_mappings WHERE lifecycle_status = 'Active'
        """
    )


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS active_role_skill_mappings")
    op.drop_table("trend_changes")
    op.drop_table("pixel_id_crosswalk")
    op.drop_table("mapping_lifecycle_events")
    op.drop_table("employee_skill_assessments")
    op.drop_table("role_skill_mappings")
    op.drop_table("fcpr_provisional")
    op.drop_table("employees")
    op.drop_table("job_roles")
    op.drop_table("users")
    op.drop_table("departments")
    op.drop_table("import_runs")
    op.drop_table("trend_examples")
    op.drop_table("trend_taxonomy")
    op.drop_table("skills")
    op.drop_table("proficiency_levels")
    op.drop_table("companies")

