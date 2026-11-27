# Phase 7 Deliverable 04: Database Migration Log and Versioning

## 1. Migration Overview

The Role Skill Framework utilizes Alembic for managed, version-controlled PostgreSQL schema evolutions alongside initial SQL scripts in `db/migrations/`. All migrations are strictly additive, non-destructive, and backward-compatible.

---

## 2. Complete Migration History

| Revision / Migration | Name | Target Database / Tables | Purpose & Additive Changes |
| :--- | :--- | :--- | :--- |
| `001_schema.sql` | Baseline Schema | `users`, `employees`, `job_roles`, `canonical_skills`, `role_skill_mappings`, `employee_skill_assessments` | Established primary relational tables, foreign key constraints, and initial role taxonomy. |
| `002_library_requests...` | Role Fallback & Library Requests | `library_requests`, role fallback views | Support for ad-hoc skill submissions and role mapping fallbacks. |
| `003_market_jobs.sql` | Market Jobs | `market_job_postings`, `market_skill_evidence` | Persists scraped and extracted market evidence for skill demand analysis. |
| `004_imports.sql` | Imports & Data Staging | `import_batches`, `import_records` | Staging tables for workbook imports and bulk upload validation. |
| `0005`–`0027` | Alembic Evolutions | Core platform evolution | Added learning plans, streaks, assessments, and AI benchmark tables. |
| `0028_universal_occ_intel` | Universal Occupation Intelligence | `universal_occupations`, `occupation_nodes` | Integrated universal occupational taxonomy with cross-industry mapping. |
| **`0029_employee_skill_intelligence`** | **Employee Skill Intelligence & Governance** | **`employee_skill_history`**, **`proficiency_change_requests`**, **`learning_tasks` columns** | **P0 Foundation:** Created immutable skill history table, created proficiency change request queue, and extended learning task lifecycle tracking with overdue and review metadata. Backfilled 129 historical records. |

---

## 3. Migration Verification

Both PostgreSQL databases (`roleskillmap` for development and `roleskillmap_test` for automated pytest execution) were migrated successfully to `0029_employee_skill_intelligence`:

```bash
# Production/Dev Database
.venv/bin/alembic upgrade head
# Current Revision: 0029_employee_skill_intelligence

# Test Database
DATABASE_URL="postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test" .venv/bin/alembic upgrade head
# Current Revision: 0029_employee_skill_intelligence
```

### Safety and Rollback Guarantees
- No existing columns were dropped or renamed.
- Existing historical employee assessments (129 records) were safely preserved and seeded into `employee_skill_history`.
- Downgrade function `downgrade()` in `0029_employee_skill_intelligence.py` cleanly drops only the newly created tables and columns if required.
