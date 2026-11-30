"""Add Pixel Courses API integration models, course mappings, educational reels, and sync history.

Revision ID: 0049_pixel_courses_integration
Revises: 0048_snapshot_author_anonymization
Create Date: 2026-11-30 10:35:00
"""

from alembic import op
import sqlalchemy as sa


revision = "0049_pixel_courses_integration"
down_revision = "0048_snapshot_author_anonymization"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Create pixel_course_mappings table
    op.create_table(
        "pixel_course_mappings",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("skill_id", sa.String(length=32), nullable=False),
        sa.Column("skill_name", sa.String(length=255), nullable=False),
        sa.Column("external_course_id", sa.String(length=128), nullable=False),
        sa.Column("course_title", sa.String(length=512), nullable=False),
        sa.Column("course_url", sa.String(length=1024), nullable=False),
        sa.Column("course_source", sa.String(length=64), server_default="Pixel Courses", nullable=False),
        sa.Column("course_description", sa.Text(), nullable=True),
        sa.Column("difficulty_level", sa.String(length=64), nullable=True),
        sa.Column("average_rating", sa.Float(), nullable=True),
        sa.Column("duration_minutes", sa.Integer(), nullable=True),
        sa.Column("view_count", sa.BigInteger(), nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("cached_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("skill_id", "external_course_id", name="uq_pixel_course_skill_course"),
    )
    op.create_index("ix_pixel_course_mappings_skill_id", "pixel_course_mappings", ["skill_id"])
    op.create_index("ix_pixel_course_mappings_skill_name", "pixel_course_mappings", ["skill_name"])
    op.create_index("ix_pixel_course_mappings_external_course_id", "pixel_course_mappings", ["external_course_id"])

    # 2. Create pixel_educational_reels table
    op.create_table(
        "pixel_educational_reels",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("reel_id", sa.String(length=128), nullable=False),
        sa.Column("reel_url", sa.String(length=1024), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("view_count", sa.BigInteger(), nullable=True),
        sa.Column("base_language", sa.String(length=64), server_default="English", nullable=True),
        sa.Column("is_active", sa.Boolean(), server_default=sa.text("true"), nullable=False),
        sa.Column("cached_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reel_id", name="uq_pixel_educational_reels_reel_id"),
    )
    op.create_index("ix_pixel_educational_reels_category", "pixel_educational_reels", ["category"])
    op.create_index("ix_pixel_educational_reels_reel_id", "pixel_educational_reels", ["reel_id"])

    # 3. Create pixel_courses_sync_history table
    op.create_table(
        "pixel_courses_sync_history",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("company_id", sa.String(length=32), nullable=True),
        sa.Column("triggered_by_user_id", sa.Integer(), nullable=True),
        sa.Column("sync_type", sa.String(length=64), nullable=False),
        sa.Column("total_records", sa.Integer(), server_default="0", nullable=False),
        sa.Column("created_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("skipped_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("failed_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("status", sa.String(length=32), server_default="SUCCESS", nullable=False),
        sa.Column("error_details", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["triggered_by_user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_pixel_courses_sync_history_company_id", "pixel_courses_sync_history", ["company_id"])
    op.create_index("ix_pixel_courses_sync_history_sync_type", "pixel_courses_sync_history", ["sync_type"])


def downgrade() -> None:
    op.drop_index("ix_pixel_courses_sync_history_sync_type", table_name="pixel_courses_sync_history")
    op.drop_index("ix_pixel_courses_sync_history_company_id", table_name="pixel_courses_sync_history")
    op.drop_table("pixel_courses_sync_history")

    op.drop_index("ix_pixel_educational_reels_reel_id", table_name="pixel_educational_reels")
    op.drop_index("ix_pixel_educational_reels_category", table_name="pixel_educational_reels")
    op.drop_table("pixel_educational_reels")

    op.drop_index("ix_pixel_course_mappings_external_course_id", table_name="pixel_course_mappings")
    op.drop_index("ix_pixel_course_mappings_skill_name", table_name="pixel_course_mappings")
    op.drop_index("ix_pixel_course_mappings_skill_id", table_name="pixel_course_mappings")
    op.drop_table("pixel_course_mappings")
