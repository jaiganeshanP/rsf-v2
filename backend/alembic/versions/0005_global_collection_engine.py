"""Add Global Intelligence & Automated Web Data Collection Engine tables (17 models).

Revision ID: 0005_global_collection_engine
Revises: 0004_validated_role_skills
Create Date: 2026-11-11 14:30:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0005_global_collection_engine"
down_revision: Union[str, None] = "0004_validated_role_skills"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

JSON_VARIANT = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.add_column(
        "market_job_postings",
        sa.Column("quality_confidence_avg", sa.Float(), nullable=True),
    )
    op.add_column(
        "market_job_postings",
        sa.Column("quality_breakdown_json", JSON_VARIANT, nullable=True),
    )

    op.create_table(
        "countries",
        sa.Column("code", sa.String(length=8), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("region", sa.String(length=64), nullable=False),
        sa.Column("default_language", sa.String(length=16), server_default="en", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("code"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_countries_name", "countries", ["name"])
    op.create_index("ix_countries_region", "countries", ["region"])

    op.create_table(
        "languages",
        sa.Column("code", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("native_name", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("code"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "categories",
        sa.Column("slug", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("slug"),
        sa.UniqueConstraint("name"),
    )
    op.create_index("ix_categories_name", "categories", ["name"])

    op.create_table(
        "data_sources",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_uid", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("domain", sa.String(length=255), nullable=False),
        sa.Column("base_url", sa.String(length=512), nullable=False),
        sa.Column("country_code", sa.String(length=8), nullable=False),
        sa.Column("language_code", sa.String(length=16), nullable=False),
        sa.Column("category_slug", sa.String(length=64), nullable=False),
        sa.Column("website_type", sa.String(length=64), server_default="public_web", nullable=False),
        sa.Column("status", sa.String(length=32), server_default="MANUAL_REVIEW", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("collection_method", sa.String(length=32), server_default="html_parser", nullable=False),
        sa.Column("data_type", sa.String(length=64), server_default="job_postings", nullable=False),
        sa.Column("priority", sa.Integer(), server_default="5", nullable=False),
        sa.Column("crawl_frequency", sa.String(length=32), server_default="weekly", nullable=False),
        sa.Column("custom_interval_hours", sa.Integer(), nullable=True),
        sa.Column("next_scheduled_crawl", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_successful_crawl", sa.DateTime(timezone=True), nullable=True),
        sa.Column("reliability_tier", sa.String(length=32), server_default="standard", nullable=False),
        sa.Column("retention_days", sa.Integer(), server_default="180", nullable=False),
        sa.Column("pii_minimization_enabled", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["country_code"], ["countries.code"]),
        sa.ForeignKeyConstraint(["language_code"], ["languages.code"]),
        sa.ForeignKeyConstraint(["category_slug"], ["categories.slug"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_uid"),
        sa.UniqueConstraint("domain"),
    )
    for col in (
        "source_uid",
        "name",
        "domain",
        "country_code",
        "language_code",
        "category_slug",
        "status",
        "is_active",
        "collection_method",
        "data_type",
        "next_scheduled_crawl",
        "last_successful_crawl",
        "updated_at",
    ):
        op.create_index(f"ix_data_sources_{col}", "data_sources", [col])

    op.create_table(
        "source_permissions",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("permission_status", sa.String(length=32), server_default="MANUAL_REVIEW", nullable=False),
        sa.Column("robots_txt_url", sa.String(length=512), nullable=True),
        sa.Column("robots_txt_status", sa.String(length=32), server_default="not_checked", nullable=False),
        sa.Column("robots_allowed", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("crawl_delay_seconds", sa.Float(), server_default="5.0", nullable=False),
        sa.Column("requests_per_minute", sa.Integer(), server_default="12", nullable=False),
        sa.Column("tos_summary", sa.Text(), nullable=True),
        sa.Column("privacy_requirements", sa.Text(), nullable=True),
        sa.Column("data_licensing", sa.String(length=128), nullable=True),
        sa.Column("requires_login", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("has_paywall", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("has_captcha", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("has_anti_bot", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("public_access_available", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("domain_allowlist_json", JSON_VARIANT, nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("evaluated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.CheckConstraint(
            "permission_status IN ('APPROVED_PUBLIC', 'APPROVED_WITH_RESTRICTIONS', 'AUTHORIZATION_REQUIRED', 'MANUAL_REVIEW', 'BLOCKED')",
            name="ck_source_permission_status",
        ),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id"),
    )
    op.create_index("ix_source_permissions_source_id", "source_permissions", ["source_id"])
    op.create_index("ix_source_permissions_status", "source_permissions", ["permission_status"])

    op.create_table(
        "crawler_configurations",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("crawler_engine", sa.String(length=32), server_default="html_parser", nullable=False),
        sa.Column("user_agent", sa.String(length=255), server_default="RoleSkillFrameworkBot/1.0", nullable=False),
        sa.Column("respect_robots_txt", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("max_pages_per_run", sa.Integer(), server_default="10", nullable=False),
        sa.Column("max_depth", sa.Integer(), server_default="2", nullable=False),
        sa.Column("timeout_seconds", sa.Float(), server_default="15.0", nullable=False),
        sa.Column("request_delay_seconds", sa.Float(), server_default="2.0", nullable=False),
        sa.Column("pagination_selector", sa.String(length=255), nullable=True),
        sa.Column("next_page_pattern", sa.String(length=255), nullable=True),
        sa.Column("sitemap_url", sa.String(length=512), nullable=True),
        sa.Column("use_sitemap", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("stay_within_domain", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("encrypted_credentials", sa.Text(), nullable=True),
        sa.Column("credential_hint", sa.String(length=64), nullable=True),
        sa.Column("custom_headers_masked", JSON_VARIANT, nullable=False),
        sa.Column("is_enabled", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id"),
    )
    op.create_index("ix_crawler_configurations_source_id", "crawler_configurations", ["source_id"])

    op.create_table(
        "extraction_rules",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("version", sa.Integer(), server_default="1", nullable=False),
        sa.Column("rule_name", sa.String(length=128), nullable=False),
        sa.Column("target_type", sa.String(length=64), server_default="job_posting", nullable=False),
        sa.Column("item_selector", sa.String(length=255), nullable=False),
        sa.Column("field_selectors_json", JSON_VARIANT, nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("success_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("failure_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_by_system", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("approved_by_user_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["approved_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id", "version", name="uq_extraction_rule_source_version"),
    )
    op.create_index("ix_extraction_rules_source_id", "extraction_rules", ["source_id"])
    op.create_index("ix_extraction_rules_is_active", "extraction_rules", ["is_active"])

    op.create_table(
        "crawl_jobs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("job_uid", sa.String(length=64), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("trigger_type", sa.String(length=32), server_default="manual", nullable=False),
        sa.Column("celery_task_id", sa.String(length=128), nullable=True),
        sa.Column("crawler_used", sa.String(length=32), server_default="html_parser", nullable=False),
        sa.Column("status", sa.String(length=32), server_default="QUEUED", nullable=False),
        sa.Column("priority", sa.Integer(), server_default="5", nullable=False),
        sa.Column("scheduled_for", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("pages_discovered", sa.Integer(), server_default="0", nullable=False),
        sa.Column("pages_fetched", sa.Integer(), server_default="0", nullable=False),
        sa.Column("records_extracted", sa.Integer(), server_default="0", nullable=False),
        sa.Column("records_validated", sa.Integer(), server_default="0", nullable=False),
        sa.Column("duplicates_found", sa.Integer(), server_default="0", nullable=False),
        sa.Column("retry_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("max_retries", sa.Integer(), server_default="3", nullable=False),
        sa.Column("error_summary", sa.Text(), nullable=True),
        sa.Column("cancelled_by_user_id", sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "status IN ('QUEUED', 'RUNNING', 'SUCCEEDED', 'FAILED', 'CANCELLED', 'BLOCKED_BY_POLICY', 'NEEDS_REVIEW')",
            name="ck_crawl_job_status",
        ),
        sa.ForeignKeyConstraint(["cancelled_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("job_uid"),
    )
    op.create_index("ix_crawl_jobs_job_uid", "crawl_jobs", ["job_uid"])
    op.create_index("ix_crawl_jobs_source_id", "crawl_jobs", ["source_id"])
    op.create_index("ix_crawl_jobs_status", "crawl_jobs", ["status"])

    op.create_table(
        "crawl_pages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("crawl_job_id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.String(length=1024), nullable=False),
        sa.Column("canonical_url", sa.String(length=1024), nullable=False),
        sa.Column("http_status", sa.Integer(), server_default="200", nullable=False),
        sa.Column("content_type", sa.String(length=128), server_default="text/html", nullable=False),
        sa.Column("language_detected", sa.String(length=16), nullable=True),
        sa.Column("title", sa.String(length=512), nullable=True),
        sa.Column("raw_html_excerpt", sa.Text(), nullable=True),
        sa.Column("raw_text", sa.Text(), nullable=True),
        sa.Column("dom_signature_json", JSON_VARIANT, nullable=False),
        sa.Column("dom_hash", sa.String(length=64), nullable=False),
        sa.Column("metadata_json", JSON_VARIANT, nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["crawl_job_id"], ["crawl_jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_crawl_pages_crawl_job_id", "crawl_pages", ["crawl_job_id"])
    op.create_index("ix_crawl_pages_source_id", "crawl_pages", ["source_id"])
    op.create_index("ix_crawl_pages_canonical_url", "crawl_pages", ["canonical_url"])
    op.create_index("ix_crawl_pages_dom_hash", "crawl_pages", ["dom_hash"])
    op.create_index("ix_crawl_pages_fetched_at", "crawl_pages", ["fetched_at"])

    op.create_table(
        "extracted_records",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("record_uid", sa.String(length=64), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("crawl_job_id", sa.Integer(), nullable=False),
        sa.Column("crawl_page_id", sa.Integer(), nullable=False),
        sa.Column("source_url", sa.String(length=1024), nullable=False),
        sa.Column("canonical_url", sa.String(length=1024), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("dedup_signature", sa.String(length=64), nullable=False),
        sa.Column("extraction_method", sa.String(length=64), nullable=False),
        sa.Column("ai_provider_used", sa.String(length=64), nullable=True),
        sa.Column("raw_payload_json", JSON_VARIANT, nullable=False),
        sa.Column("raw_text_excerpt", sa.Text(), nullable=False),
        sa.Column("missing_fields_json", JSON_VARIANT, nullable=False),
        sa.Column("is_duplicate", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("duplicate_of_record_id", sa.Integer(), nullable=True),
        sa.Column("is_potentially_outdated", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("collected_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("last_verified_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["crawl_job_id"], ["crawl_jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["crawl_page_id"], ["crawl_pages.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["duplicate_of_record_id"], ["extracted_records.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("record_uid"),
    )
    for col in (
        "record_uid",
        "source_id",
        "crawl_job_id",
        "crawl_page_id",
        "canonical_url",
        "content_hash",
        "dedup_signature",
        "is_duplicate",
        "collected_at",
    ):
        op.create_index(f"ix_extracted_records_{col}", "extracted_records", [col])

    op.create_table(
        "extracted_entities",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("entity_type", sa.String(length=64), nullable=False),
        sa.Column("raw_value", sa.String(length=512), nullable=False),
        sa.Column("normalized_value", sa.String(length=512), nullable=True),
        sa.Column("confidence", sa.Float(), server_default="0.0", nullable=False),
        sa.Column("evidence_span", sa.Text(), nullable=True),
        sa.Column("is_inferred", sa.Boolean(), server_default="false", nullable=False),
        sa.ForeignKeyConstraint(["record_id"], ["extracted_records.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_extracted_entities_record_id", "extracted_entities", ["record_id"])
    op.create_index("ix_extracted_entities_entity_type", "extracted_entities", ["entity_type"])

    op.create_table(
        "normalized_data",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("canonical_role", sa.String(length=255), nullable=True),
        sa.Column("raw_title", sa.String(length=255), nullable=True),
        sa.Column("normalized_title", sa.String(length=255), nullable=True),
        sa.Column("raw_company", sa.String(length=255), nullable=True),
        sa.Column("normalized_company", sa.String(length=255), nullable=True),
        sa.Column("raw_country", sa.String(length=128), nullable=True),
        sa.Column("normalized_country", sa.String(length=128), nullable=True),
        sa.Column("raw_location", sa.String(length=255), nullable=True),
        sa.Column("normalized_location", sa.String(length=255), nullable=True),
        sa.Column("posted_date", sa.Date(), nullable=True),
        sa.Column("date_is_valid", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("normalized_skills_json", JSON_VARIANT, nullable=False),
        sa.Column("keywords_json", JSON_VARIANT, nullable=False),
        sa.Column("categories_json", JSON_VARIANT, nullable=False),
        sa.Column("pii_redacted", sa.Boolean(), server_default="true", nullable=False),
        sa.Column("validation_status", sa.String(length=32), server_default="Validated", nullable=False),
        sa.Column("validation_errors_json", JSON_VARIANT, nullable=False),
        sa.Column("promoted_posting_id", sa.Integer(), nullable=True),
        sa.Column("normalized_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["promoted_posting_id"], ["market_job_postings.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["record_id"], ["extracted_records.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("record_id"),
    )
    for col in (
        "record_id",
        "source_id",
        "canonical_role",
        "normalized_company",
        "normalized_country",
        "posted_date",
        "validation_status",
    ):
        op.create_index(f"ix_normalized_data_{col}", "normalized_data", [col])

    op.create_table(
        "data_quality",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("completeness_score", sa.Float(), nullable=False),
        sa.Column("validity_score", sa.Float(), nullable=False),
        sa.Column("reliability_score", sa.Float(), nullable=False),
        sa.Column("freshness_score", sa.Float(), nullable=False),
        sa.Column("verification_score", sa.Float(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("is_factual_accuracy_claim", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("confidence_explanation", sa.Text(), nullable=False),
        sa.Column("provenance_json", JSON_VARIANT, nullable=False),
        sa.Column("scored_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["record_id"], ["extracted_records.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("record_id"),
    )
    op.create_index("ix_data_quality_record_id", "data_quality", ["record_id"])
    op.create_index("ix_data_quality_source_id", "data_quality", ["source_id"])
    op.create_index("ix_data_quality_confidence_score", "data_quality", ["confidence_score"])

    op.create_table(
        "source_health",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("health_status", sa.String(length=32), server_default="UNKNOWN", nullable=False),
        sa.Column("consecutive_failures", sa.Integer(), server_default="0", nullable=False),
        sa.Column("last_http_status", sa.Integer(), nullable=True),
        sa.Column("last_dom_hash", sa.String(length=64), nullable=True),
        sa.Column("last_dom_signature_json", JSON_VARIANT, nullable=True),
        sa.Column("avg_completeness", sa.Float(), server_default="0.0", nullable=False),
        sa.Column("validation_rate", sa.Float(), server_default="0.0", nullable=False),
        sa.Column("error_rate", sa.Float(), server_default="0.0", nullable=False),
        sa.Column("last_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_success_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_failure_reason", sa.Text(), nullable=True),
        sa.Column("corrective_action", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("source_id"),
    )
    op.create_index("ix_source_health_source_id", "source_health", ["source_id"])
    op.create_index("ix_source_health_health_status", "source_health", ["health_status"])

    op.create_table(
        "crawl_logs",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=True),
        sa.Column("crawl_job_id", sa.Integer(), nullable=True),
        sa.Column("level", sa.String(length=16), server_default="INFO", nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("suggested_action", sa.Text(), nullable=True),
        sa.Column("context_json", JSON_VARIANT, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["crawl_job_id"], ["crawl_jobs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_crawl_logs_source_id", "crawl_logs", ["source_id"])
    op.create_index("ix_crawl_logs_crawl_job_id", "crawl_logs", ["crawl_job_id"])
    op.create_index("ix_crawl_logs_level", "crawl_logs", ["level"])
    op.create_index("ix_crawl_logs_category", "crawl_logs", ["category"])
    op.create_index("ix_crawl_logs_created_at", "crawl_logs", ["created_at"])

    op.create_table(
        "review_queue",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("review_uid", sa.String(length=64), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("crawl_job_id", sa.Integer(), nullable=True),
        sa.Column("review_type", sa.String(length=64), nullable=False),
        sa.Column("status", sa.String(length=32), server_default="PENDING", nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("previous_structure_json", JSON_VARIANT, nullable=True),
        sa.Column("current_structure_json", JSON_VARIANT, nullable=True),
        sa.Column("changed_elements_json", JSON_VARIANT, nullable=False),
        sa.Column("suggested_rule_json", JSON_VARIANT, nullable=True),
        sa.Column("sample_test_result_json", JSON_VARIANT, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("reviewed_by_user_id", sa.Integer(), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.ForeignKeyConstraint(["crawl_job_id"], ["crawl_jobs.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["reviewed_by_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("review_uid"),
    )
    op.create_index("ix_review_queue_review_uid", "review_queue", ["review_uid"])
    op.create_index("ix_review_queue_source_id", "review_queue", ["source_id"])
    op.create_index("ix_review_queue_review_type", "review_queue", ["review_type"])
    op.create_index("ix_review_queue_status", "review_queue", ["status"])
    op.create_index("ix_review_queue_created_at", "review_queue", ["created_at"])

    op.create_table(
        "data_change_history",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=True),
        sa.Column("entity_table", sa.String(length=64), nullable=False),
        sa.Column("entity_id", sa.String(length=64), nullable=False),
        sa.Column("change_type", sa.String(length=32), nullable=False),
        sa.Column("actor_user_id", sa.Integer(), nullable=True),
        sa.Column("before_json", JSON_VARIANT, nullable=True),
        sa.Column("after_json", JSON_VARIANT, nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("changed_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["actor_user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_data_change_history_source_id", "data_change_history", ["source_id"])
    op.create_index("ix_data_change_history_entity_table", "data_change_history", ["entity_table"])
    op.create_index("ix_data_change_history_changed_at", "data_change_history", ["changed_at"])


def downgrade() -> None:
    for tbl in (
        "data_change_history",
        "review_queue",
        "crawl_logs",
        "source_health",
        "data_quality",
        "normalized_data",
        "extracted_entities",
        "extracted_records",
        "crawl_pages",
        "crawl_jobs",
        "extraction_rules",
        "crawler_configurations",
        "source_permissions",
        "data_sources",
        "categories",
        "languages",
        "countries",
    ):
        op.drop_table(tbl)
    op.drop_column("market_job_postings", "quality_breakdown_json")
    op.drop_column("market_job_postings", "quality_confidence_avg")

