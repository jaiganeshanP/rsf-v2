"""Allow only FK-driven author anonymization on immutable framework evidence."""

from alembic import op


revision = "0048_snapshot_author_anonymization"
down_revision = "0047_internal_job_transfer"


def upgrade():
    op.execute("""
        CREATE OR REPLACE FUNCTION rsf_guard_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION '% is append-only', TG_TABLE_NAME USING ERRCODE = 'check_violation';
        END;
        $$
    """)
    # PL/pgSQL validates record fields when compiling a trigger function. Keep
    # the snapshot-specific author reference out of the shared audit trigger.
    op.execute("DROP TRIGGER rsf_guard_append_only ON framework_version_snapshots")
    op.execute("""
        CREATE FUNCTION rsf_guard_framework_snapshot_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP = 'UPDATE' AND OLD.author_id IS NOT NULL AND NEW.author_id IS NULL THEN
                RETURN NEW;
            END IF;
            RAISE EXCEPTION 'framework_version_snapshots is append-only' USING ERRCODE = 'check_violation';
        END;
        $$
    """)
    op.execute("""
        CREATE TRIGGER rsf_guard_append_only BEFORE UPDATE OR DELETE ON framework_version_snapshots
        FOR EACH ROW EXECUTE FUNCTION rsf_guard_framework_snapshot_append_only()
    """)


def downgrade():
    op.execute("DROP TRIGGER rsf_guard_append_only ON framework_version_snapshots")
    op.execute("DROP FUNCTION rsf_guard_framework_snapshot_append_only()")
    op.execute("""
        CREATE TRIGGER rsf_guard_append_only BEFORE UPDATE OR DELETE ON framework_version_snapshots
        FOR EACH ROW EXECUTE FUNCTION rsf_guard_append_only()
    """)
    op.execute("""
        CREATE OR REPLACE FUNCTION rsf_guard_append_only() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            RAISE EXCEPTION '% is append-only', TG_TABLE_NAME USING ERRCODE = 'check_violation';
        END;
        $$
    """)
