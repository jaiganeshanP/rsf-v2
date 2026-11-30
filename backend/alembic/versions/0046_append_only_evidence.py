"""Protect workflow evidence against update and delete statements."""

from alembic import op

revision = "0046_append_only_evidence"
down_revision = "0045_framework_publication"

EVIDENCE_TABLES = (
    "mapping_lifecycle_events",
    "data_change_history",
    "assessment_snapshots",
    "framework_version_snapshots",
)


def upgrade():
    op.execute("""
        CREATE FUNCTION rsf_guard_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION '% is append-only', TG_TABLE_NAME USING ERRCODE = 'check_violation';
        END;
        $$
    """)
    for table in EVIDENCE_TABLES:
        granularity = "ROW" if table == "framework_version_snapshots" else "STATEMENT"
        op.execute(f"""
            CREATE TRIGGER rsf_guard_append_only BEFORE UPDATE OR DELETE ON {table}
            FOR EACH {granularity} EXECUTE FUNCTION rsf_guard_append_only()
        """)


def downgrade():
    for table in EVIDENCE_TABLES:
        op.execute(f"DROP TRIGGER rsf_guard_append_only ON {table}")
    op.execute("DROP FUNCTION rsf_guard_append_only()")
