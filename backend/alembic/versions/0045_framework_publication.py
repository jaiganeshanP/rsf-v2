"""Install the published framework view and enforce immutable mapping keys."""

import sqlalchemy as sa
from alembic import op

revision = "0045_framework_publication"
down_revision = "0044_recruitment_sync_audit"


def upgrade():
    if "v_framework" not in sa.inspect(op.get_bind()).get_view_names():
        op.execute("""
            CREATE VIEW v_framework AS
            SELECT * FROM role_skill_mappings
            WHERE lifecycle_status = 'Active' AND approval_status = 'Published'
        """)
    op.execute("""
        CREATE FUNCTION rsf_guard_mapping_identity() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NEW.pixel_id IS DISTINCT FROM OLD.pixel_id THEN
                RAISE EXCEPTION 'pixel_id is immutable' USING ERRCODE = 'check_violation';
            END IF;
            IF NEW.role_id IS DISTINCT FROM OLD.role_id THEN
                RAISE EXCEPTION 'role_id is immutable' USING ERRCODE = 'check_violation';
            END IF;
            IF NEW.skill_id IS DISTINCT FROM OLD.skill_id THEN
                RAISE EXCEPTION 'skill_id is immutable' USING ERRCODE = 'check_violation';
            END IF;
            IF NEW.company_id IS DISTINCT FROM OLD.company_id THEN
                RAISE EXCEPTION 'company_id is immutable' USING ERRCODE = 'check_violation';
            END IF;
            RETURN NEW;
        END;
        $$
    """)
    op.execute("""
        CREATE TRIGGER rsf_guard_mapping_identity
        BEFORE UPDATE OF pixel_id, role_id, skill_id, company_id ON role_skill_mappings
        FOR EACH ROW EXECUTE FUNCTION rsf_guard_mapping_identity()
    """)


def downgrade():
    op.execute("DROP TRIGGER rsf_guard_mapping_identity ON role_skill_mappings")
    op.execute("DROP FUNCTION rsf_guard_mapping_identity()")
