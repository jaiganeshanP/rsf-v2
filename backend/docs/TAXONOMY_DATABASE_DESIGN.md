# Role Skill Framework (RSF): Taxonomy & Skill Graph Database Design

**Document Version:** 1.0.0  
**Target Engine:** PostgreSQL 15+ (with SQLite fallback parity)  
**Schema Scope:** Domain Hierarchy, Multi-Category Classification, Dedicated Skill Graph, Alias Registry, Proficiency Separation, and Audit Trails.

---

## 1. Architectural Overview & Entity-Relationship Model

The database design provides first-class relational modeling for the complete 5-tier taxonomy hierarchy and the multi-relational skill graph, while preserving backward compatibility with the existing 65 canonical skills (`skills`), 278 role-skill mappings (`role_skill_mappings`), and 278 Pixel ID crosswalk entries (`pixel_id_crosswalk`).

```mermaid
erDiagram
    TAXONOMY_DOMAIN ||--o{ SKILL_FAMILY : "groups"
    SKILL_FAMILY ||--o{ CATEGORY : "contains"
    CATEGORY ||--o{ SKILL_CATEGORY_ASSIGNMENT : "classifies"
    SKILL ||--o{ SKILL_CATEGORY_ASSIGNMENT : "belongs to"
    SKILL ||--o{ SKILL_ALIAS : "has synonyms"
    SKILL ||--o{ SKILL_LEVEL_COMPETENCY : "defines L1-L5"
    SKILL ||--o{ SKILL_RELATIONSHIP : "source of edge"
    SKILL ||--o{ SKILL_RELATIONSHIP : "target of edge"
    SKILL ||--o{ ROLE_SKILL_MAPPING : "mapped to roles"
    JOB_ROLE ||--o{ ROLE_SKILL_MAPPING : "requires skills"
    SKILL ||--o{ EMPLOYEE_SKILL_ASSESSMENT : "assessed in"
    EMPLOYEE ||--o{ EMPLOYEE_SKILL_ASSESSMENT : "demonstrates"

    SKILL {
        varchar(32) id PK "e.g. S001"
        varchar(255) name "Canonical Name"
        varchar(255) category "Primary Category Name"
        varchar(64) category_slug FK "Primary Category Slug"
        text definition "Official Description"
        varchar(128) skill_type "Classification"
        varchar(32) lifecycle_status "Active / Archived"
        integer version "Incremented on edits"
        timestamp created_at
        timestamp updated_at
    }

    SKILL_RELATIONSHIP {
        bigserial id PK
        varchar(32) source_skill_id FK "skills.id"
        varchar(32) target_skill_id FK "skills.id"
        varchar(32) relationship_type "prerequisite, part_of, etc."
        boolean is_directed "True for directed, False for symmetric"
        float confidence_score "0.0 to 1.0"
        varchar(64) source "curated, ai_inferred, market_mined"
        jsonb evidence "Rationale and citations"
        varchar(32) approval_status "approved, pending_review, rejected"
        integer approved_by FK "users.id"
        timestamp approved_at
        timestamp created_at
        timestamp updated_at
    }

    SKILL_CATEGORY_ASSIGNMENT {
        bigserial id PK
        varchar(32) skill_id FK "skills.id"
        varchar(64) category_slug FK "categories.slug"
        boolean is_primary "True for primary category"
        timestamp created_at
    }

    SKILL_ALIAS {
        bigserial id PK
        varchar(32) skill_id FK "skills.id"
        varchar(255) alias "Normalized synonym"
        varchar(64) source "manual, import, mined"
        boolean is_active "Governance toggle"
        timestamp created_at
    }
```

---

## 2. Table Specifications & Data Dictionaries

### 2.1 Table: `skill_relationships` (Dedicated Skill Graph Edges)
Stores all directed and symmetric edges between canonical skills.

| Column | Type | Nullable | Default | Description & Constraints |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `BIGSERIAL` | No | Auto | Surrogate primary key. |
| `source_skill_id` | `VARCHAR(32)` | No | - | Foreign key to `skills(id)` ON DELETE RESTRICT. |
| `target_skill_id` | `VARCHAR(32)` | No | - | Foreign key to `skills(id)` ON DELETE RESTRICT. |
| `relationship_type` | `VARCHAR(32)` | No | - | Must be one of: `'prerequisite'`, `'part_of'`, `'related_to'`, `'used_with'`, `'alternative_to'`, `'builds_on'`, `'supersedes'`. |
| `is_directed` | `BOOLEAN` | No | `TRUE` | `TRUE` for asymmetric relationships; `FALSE` for symmetric. |
| `confidence_score` | `FLOAT` | No | `1.0` | Range `0.0` to `1.0`. For curated relationships = 1.0. |
| `source` | `VARCHAR(64)` | No | `'curated'` | Origin: `'curated'`, `'framework_import'`, `'ai_inferred'`, `'market_research'`. |
| `evidence` | `JSONB` | Yes | `NULL` | Structured rationale, citations, market posting references, or human notes. |
| `approval_status` | `VARCHAR(32)` | No | `'approved'` | Status: `'approved'`, `'pending_review'`, `'rejected'`. Only approved edges affect progression. |
| `approved_by` | `INTEGER` | Yes | `NULL` | Foreign key to `users(id)` of authorizing admin. |
| `approved_at` | `TIMESTAMP` | Yes | `NULL` | Timestamp of authorized approval. |
| `created_at` | `TIMESTAMP` | No | `NOW()` | Audit creation timestamp. |
| `updated_at` | `TIMESTAMP` | No | `NOW()` | Record modification timestamp. |

#### Constraints & Indexes:
```sql
-- Prevent self-loops:
CONSTRAINT ck_skill_rel_no_self_loop CHECK (source_skill_id <> target_skill_id);

-- Enforce relationship type enumeration:
CONSTRAINT ck_skill_rel_type CHECK (relationship_type IN (
    'prerequisite', 'part_of', 'related_to', 'used_with', 
    'alternative_to', 'builds_on', 'supersedes'
));

-- Enforce unique edge per relationship type:
CONSTRAINT uq_skill_rel_source_target_type UNIQUE (source_skill_id, target_skill_id, relationship_type);

-- Outgoing traversal index:
CREATE INDEX idx_skill_rel_outgoing ON skill_relationships (source_skill_id, relationship_type, approval_status);

-- Incoming traversal index:
CREATE INDEX idx_skill_rel_incoming ON skill_relationships (target_skill_id, relationship_type, approval_status);

-- Approval queue index:
CREATE INDEX idx_skill_rel_pending ON skill_relationships (approval_status) WHERE approval_status = 'pending_review';
```

---

### 2.2 Table: `skill_category_assignments` (Multi-Category Classification)
Permits a canonical skill to be associated with multiple functional categories without duplicating its canonical ID or record.

| Column | Type | Nullable | Default | Description & Constraints |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `BIGSERIAL` | No | Auto | Primary key. |
| `skill_id` | `VARCHAR(32)` | No | - | Foreign key to `skills(id)` ON DELETE CASCADE. |
| `category_slug` | `VARCHAR(64)` | No | - | Foreign key to `categories(slug)` ON DELETE CASCADE. |
| `is_primary` | `BOOLEAN` | No | `FALSE` | Denotes whether this is the skill's primary category. |
| `created_at` | `TIMESTAMP` | No | `NOW()` | Assignment creation timestamp. |

#### Constraints & Indexes:
```sql
CONSTRAINT uq_skill_cat_assign UNIQUE (skill_id, category_slug);
CREATE INDEX idx_skill_cat_skill ON skill_category_assignments (skill_id);
CREATE INDEX idx_skill_cat_category ON skill_category_assignments (category_slug);
```

---

### 2.3 Table: `skill_aliases` (Structured Synonym Management)
Maintains full occupational synonyms and spelling variants pointing to canonical skills.

| Column | Type | Nullable | Default | Description & Constraints |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `BIGSERIAL` | No | Auto | Primary key. |
| `skill_id` | `VARCHAR(32)` | No | - | Foreign key to `skills(id)` ON DELETE CASCADE. |
| `alias` | `VARCHAR(255)` | No | - | Raw alias string (e.g. `'PySpark'`, `'EC2'`). |
| `normalized_alias` | `VARCHAR(255)` | No | - | Lowercased, whitespace-collapsed alias for matching. |
| `source` | `VARCHAR(64)` | No | `'curated'` | Origin of synonym. |
| `is_active` | `BOOLEAN` | No | `TRUE` | Active flag for governance disabling. |
| `created_at` | `TIMESTAMP` | No | `NOW()` | Timestamp. |

#### Constraints & Indexes:
```sql
CONSTRAINT uq_skill_alias_normalized UNIQUE (normalized_alias, skill_id);
CREATE INDEX idx_skill_alias_lookup ON skill_aliases (normalized_alias) WHERE is_active = TRUE;
```

---

### 2.4 Table: `skill_families` (Middle Tier Grouping)
Bridges Domains and Categories to complete the 5-tier taxonomy hierarchy.

| Column | Type | Nullable | Default | Description & Constraints |
| :--- | :--- | :---: | :---: | :--- |
| `id` | `BIGSERIAL` | No | Auto | Primary key. |
| `domain_id` | `INTEGER` | No | - | Foreign key to `taxonomy_domains(id)`. |
| `name` | `VARCHAR(128)` | No | - | Family name (e.g. `'Data Architecture'`, `'Cloud Operations'`). |
| `slug` | `VARCHAR(128)` | No | - | URL-safe slug. |
| `description` | `TEXT` | Yes | `NULL` | Detailed description. |
| `created_at` | `TIMESTAMP` | No | `NOW()` | Timestamp. |

#### Constraints & Indexes:
```sql
CONSTRAINT uq_skill_family_slug UNIQUE (slug);
CREATE INDEX idx_skill_family_domain ON skill_families (domain_id);
```

---

## 3. Database Migration Script Specification

The migration is defined non-destructively as Alembic revision `0020_skill_taxonomy_and_graph.py`:

```python
"""Add dedicated skill relationship graph and multi-category taxonomy tables.

Revision ID: 0020_skill_taxonomy_and_graph
Revises: 0019_reconcile_schema_drift
Create Date: 2026-11-18 13:10:00
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # 1. Create skill_families table
    op.create_table(
        'skill_families',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('domain_id', sa.Integer(), sa.ForeignKey('taxonomy_domains.id', ondelete='CASCADE'), nullable=False),
        sa.Column('name', sa.String(128), nullable=False),
        sa.Column('slug', sa.String(128), nullable=False, unique=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False)
    )
    op.create_index('idx_skill_family_domain', 'skill_families', ['domain_id'])

    # 2. Create skill_category_assignments junction table
    op.create_table(
        'skill_category_assignments',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('skill_id', sa.String(32), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('category_slug', sa.String(64), sa.ForeignKey('categories.slug', ondelete='CASCADE'), nullable=False),
        sa.Column('is_primary', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('skill_id', 'category_slug', name='uq_skill_cat_assign')
    )
    op.create_index('idx_skill_cat_skill', 'skill_category_assignments', ['skill_id'])
    op.create_index('idx_skill_cat_category', 'skill_category_assignments', ['category_slug'])

    # 3. Create skill_aliases table
    op.create_table(
        'skill_aliases',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('skill_id', sa.String(32), sa.ForeignKey('skills.id', ondelete='CASCADE'), nullable=False),
        sa.Column('alias', sa.String(255), nullable=False),
        sa.Column('normalized_alias', sa.String(255), nullable=False),
        sa.Column('source', sa.String(64), server_default='curated', nullable=False),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('normalized_alias', 'skill_id', name='uq_skill_alias_normalized')
    )
    op.create_index('idx_skill_alias_lookup', 'skill_aliases', ['normalized_alias'])

    # 4. Create dedicated skill_relationships table
    op.create_table(
        'skill_relationships',
        sa.Column('id', sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column('source_skill_id', sa.String(32), sa.ForeignKey('skills.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('target_skill_id', sa.String(32), sa.ForeignKey('skills.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('relationship_type', sa.String(32), nullable=False),
        sa.Column('is_directed', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('confidence_score', sa.Float(), server_default=sa.text('1.0'), nullable=False),
        sa.Column('source', sa.String(64), server_default='curated', nullable=False),
        sa.Column('evidence', sa.JSON(), nullable=True),
        sa.Column('approval_status', sa.String(32), server_default='approved', nullable=False),
        sa.Column('approved_by', sa.Integer(), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('approved_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.CheckConstraint('source_skill_id <> target_skill_id', name='ck_skill_rel_no_self_loop'),
        sa.CheckConstraint(
            "relationship_type IN ('prerequisite', 'part_of', 'related_to', 'used_with', 'alternative_to', 'builds_on', 'supersedes')",
            name='ck_skill_rel_type'
        ),
        sa.UniqueConstraint('source_skill_id', 'target_skill_id', 'relationship_type', name='uq_skill_rel_source_target_type')
    )
    op.create_index('idx_skill_rel_outgoing', 'skill_relationships', ['source_skill_id', 'relationship_type', 'approval_status'])
    op.create_index('idx_skill_rel_incoming', 'skill_relationships', ['target_skill_id', 'relationship_type', 'approval_status'])

    # 5. Populate initial skill_category_assignments from existing skills.category_slug
    op.execute("""
        INSERT INTO skill_category_assignments (skill_id, category_slug, is_primary)
        SELECT id, category_slug, true FROM skills WHERE category_slug IS NOT NULL
        ON CONFLICT DO NOTHING;
    """)

def downgrade():
    op.drop_table('skill_relationships')
    op.drop_table('skill_aliases')
    op.drop_table('skill_category_assignments')
    op.drop_table('skill_families')
```

---

## 4. Preservation & Invariance Guarantees

1. **Invariance of 65 Canonical Skills:**
   - Table `skills` remains the single canonical source of truth for skill identity.
   - All 65 IDs (`S001` through `S065`) retain exact names, primary categories, definitions, and types.
2. **Invariance of 278 Role-Skill Mappings & Pixel IDs:**
   - Table `role_skill_mappings` and `pixel_id_crosswalk` are unmodified.
   - Zero cascading deletes or nullifications affect existing `pixel_id` foreign keys.
3. **Multi-Tenant Scoping:**
   - Global relationships are created with `approved_by` referencing super admin / system.
   - Company overrides continue to leverage `SkillLibraryMetadata(company_id=...)`.
