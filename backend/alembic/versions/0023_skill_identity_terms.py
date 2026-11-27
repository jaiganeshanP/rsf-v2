"""Reserve normalized names and approved aliases without changing skill identifiers."""
from alembic import op
import sqlalchemy as sa
revision = "0023_skill_identity_terms"
down_revision = "0022_industry_taxonomy"
branch_labels = depends_on = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if not insp.has_table("skill_identity_terms"):
        op.create_table("skill_identity_terms", sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("skill_id", sa.String(32), sa.ForeignKey("skills.id", ondelete="CASCADE"), nullable=False),
            sa.Column("scope_key", sa.String(64), nullable=False), sa.Column("normalized_term", sa.String(255), nullable=False),
            sa.UniqueConstraint("scope_key", "normalized_term", name="uq_skill_term_scope_key"))
        op.create_index("ix_skill_identity_terms_skill_id", "skill_identity_terms", ["skill_id"])
        # Offline SQL cannot read existing rows; online upgrades backfill identities.
        if not op.get_context().as_sql:
            from sqlalchemy.orm import Session
            from app.services.skill_uniqueness import backfill_terms
            with Session(bind=op.get_bind()) as db:
                backfill_terms(db)
                db.commit()

    if op.get_bind().dialect.name == "postgresql":
        op.execute("""CREATE OR REPLACE FUNCTION guard_skill_identity_term() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
          PERFORM pg_advisory_xact_lock(734210053);
          IF EXISTS (SELECT 1 FROM skill_identity_terms t WHERE t.normalized_term=NEW.normalized_term
              AND t.skill_id<>NEW.skill_id AND (t.scope_key=NEW.scope_key OR t.scope_key='global' OR NEW.scope_key='global')) THEN
            RAISE EXCEPTION 'Equivalent skill identity already reserved' USING ERRCODE='23505';
          END IF;
          RETURN NEW;
        END $$""")
        op.execute("DROP TRIGGER IF EXISTS guard_skill_identity_term ON skill_identity_terms")
        op.execute("CREATE TRIGGER guard_skill_identity_term BEFORE INSERT OR UPDATE ON skill_identity_terms FOR EACH ROW EXECUTE FUNCTION guard_skill_identity_term()")


def downgrade():
    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP TRIGGER guard_skill_identity_term ON skill_identity_terms")
        op.execute("DROP FUNCTION guard_skill_identity_term()")
    op.drop_table("skill_identity_terms")
