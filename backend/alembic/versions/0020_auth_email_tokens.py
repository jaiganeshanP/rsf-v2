"""Auth email delivery, security tokens, and rate limits.

Revision ID: 0020_auth_email_and_security_tokens
Revises: 0019_update_ck_users_role
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0020_auth_email_tokens"
down_revision = "0019_update_ck_users_role"
branch_labels = None
depends_on = None


def upgrade():
    # 1. Add User security columns
    op.add_column("users", sa.Column("is_verified", sa.Boolean(), server_default="true", nullable=False))
    op.add_column("users", sa.Column("email_verified_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("password_changed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("token_version", sa.Integer(), server_default="1", nullable=False))

    # 2. Create security_tokens table
    op.create_table(
        "security_tokens",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("token_hash", sa.String(64), nullable=False, unique=True, index=True),
        sa.Column("token_type", sa.String(32), nullable=False, server_default="password_reset", index=True),
        sa.Column("target_email", sa.String(255), nullable=True),
        sa.Column("metadata_json", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False, index=True),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_invalidated", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("user_agent", sa.String(255), nullable=True),
    )

    # 3. Create email_notifications table
    op.create_table(
        "email_notifications",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("recipient_email", sa.String(255), nullable=False, index=True),
        sa.Column("recipient_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True),
        sa.Column("email_type", sa.String(64), nullable=False, index=True),
        sa.Column("subject", sa.String(255), nullable=False),
        sa.Column("template_name", sa.String(64), nullable=False),
        sa.Column("delivery_status", sa.String(32), nullable=False, server_default="queued", index=True),
        sa.Column("provider_name", sa.String(32), nullable=False, server_default="smtp"),
        sa.Column("provider_message_id", sa.String(255), nullable=True),
        sa.Column("attempt_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("max_attempts", sa.Integer(), server_default="3", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failure_category", sa.String(64), nullable=True),
        sa.Column("error_detail", sa.Text(), nullable=True),
        sa.Column("is_testing_mode", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("dedup_key", sa.String(64), nullable=True, index=True),
        sa.Column("retention_until", sa.DateTime(timezone=True), nullable=True),
    )

    # 4. Create auth_rate_limits table
    op.create_table(
        "auth_rate_limits",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("scope_key", sa.String(128), nullable=False, index=True),
        sa.Column("action", sa.String(32), nullable=False, index=True),
        sa.Column("window_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempt_count", sa.Integer(), server_default="1", nullable=False),
        sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade():
    op.drop_table("auth_rate_limits")
    op.drop_table("email_notifications")
    op.drop_table("security_tokens")
    op.drop_column("users", "token_version")
    op.drop_column("users", "password_changed_at")
    op.drop_column("users", "email_verified_at")
    op.drop_column("users", "is_verified")
