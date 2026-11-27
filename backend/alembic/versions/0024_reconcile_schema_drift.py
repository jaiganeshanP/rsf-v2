"""Reconcile redundant non-unique indexes with unique constraints and add missing relational indexes.

Revision ID: 0024_reconcile_schema_drift
Revises: 0023_skill_identity_terms
Create Date: 2026-11-18 23:50:00
"""
from alembic import op

revision = "0024_reconcile_schema_drift"
down_revision = "0023_skill_identity_terms"
branch_labels = None
depends_on = None

REDUNDANT_INDEXES = [
    ("users", "ix_users_email"),
    ("source_health", "ix_source_health_source_id"),
    ("source_permissions", "ix_source_permissions_source_id"),
    ("assessment_attempts", "ix_assessment_attempts_attempt_uid"),
    ("assessment_questions", "ix_assessment_questions_question_uid"),
    ("assessment_schedules", "ix_assessment_schedules_schedule_uid"),
    ("assessments", "ix_assessments_assessment_uid"),
    ("categories", "ix_categories_name"),
    ("countries", "ix_countries_name"),
    ("crawl_jobs", "ix_crawl_jobs_job_uid"),
    ("crawler_configurations", "ix_crawler_configurations_source_id"),
    ("data_quality", "ix_data_quality_record_id"),
    ("data_sources", "ix_data_sources_domain"),
    ("data_sources", "ix_data_sources_source_uid"),
    ("extracted_records", "ix_extracted_records_record_uid"),
    ("framework_approvals", "ix_framework_approvals_approval_uid"),
    ("generated_frameworks", "ix_generated_frameworks_pixel_id"),
    ("normalized_data", "ix_normalized_data_record_id"),
    ("review_queue", "ix_review_queue_review_uid"),
]


def upgrade():
    # 1. Drop redundant non-unique indexes where unique constraints already enforce indexing
    for table_name, index_name in REDUNDANT_INDEXES:
        op.drop_index(index_name, table_name=table_name)

    # 2. Create missing relational and filter indexes
    # The 0006 revision already owns these indexes on a clean migration path.
    op.create_index("ix_normalized_data_domain", "normalized_data", ["domain"], if_not_exists=True)
    op.create_index("ix_normalized_data_role_family", "normalized_data", ["role_family"], if_not_exists=True)
    op.create_index("ix_diagnostic_assessments_assessment_id", "diagnostic_assessments", ["assessment_id"], unique=False)
    op.create_index("ix_employee_employment_records_submission_id", "employee_employment_records", ["submission_id"], unique=False)
    op.create_index("ix_employee_skill_claims_submission_id", "employee_skill_claims", ["submission_id"], unique=False)


def downgrade():
    op.drop_index("ix_employee_skill_claims_submission_id", table_name="employee_skill_claims")
    op.drop_index("ix_employee_employment_records_submission_id", table_name="employee_employment_records")
    op.drop_index("ix_diagnostic_assessments_assessment_id", table_name="diagnostic_assessments")

    # Re-create previously dropped indexes
    op.create_index("ix_review_queue_review_uid", "review_queue", ["review_uid"])
    op.create_index("ix_normalized_data_record_id", "normalized_data", ["record_id"])
    op.create_index("ix_generated_frameworks_pixel_id", "generated_frameworks", ["pixel_id"])
    op.create_index("ix_framework_approvals_approval_uid", "framework_approvals", ["approval_uid"])
    op.create_index("ix_extracted_records_record_uid", "extracted_records", ["record_uid"])
    op.create_index("ix_data_sources_source_uid", "data_sources", ["source_uid"])
    op.create_index("ix_data_sources_domain", "data_sources", ["domain"])
    op.create_index("ix_data_quality_record_id", "data_quality", ["record_id"])
    op.create_index("ix_crawler_configurations_source_id", "crawler_configurations", ["source_id"])
    op.create_index("ix_crawl_jobs_job_uid", "crawl_jobs", ["job_uid"])
    op.create_index("ix_countries_name", "countries", ["name"])
    op.create_index("ix_categories_name", "categories", ["name"])
    op.create_index("ix_assessments_assessment_uid", "assessments", ["assessment_uid"])
    op.create_index("ix_assessment_schedules_schedule_uid", "assessment_schedules", ["schedule_uid"])
    op.create_index("ix_assessment_questions_question_uid", "assessment_questions", ["question_uid"])
    op.create_index("ix_assessment_attempts_attempt_uid", "assessment_attempts", ["attempt_uid"])
    op.create_index("ix_source_permissions_source_id", "source_permissions", ["source_id"])
    op.create_index("ix_source_health_source_id", "source_health", ["source_id"])
    op.create_index("ix_users_email", "users", ["email"])
