# Phase 1: Database Schema & Migration Inventory

**Audit Date:** 2026-11-20  
**Database Engine:** PostgreSQL 16+ (`roleskillmap`)  
**Current Alembic Revision:** `0028_universal_occ_intel`  
**Migration Directory:** `backend/alembic/versions/`

---

## 1. Migration History

| Revision ID | Description | Down Revision | Status |
|---|---|---|---|
| `0001_initial_schema` | Core users, companies, departments, roles, skills, mappings | None | **APPLIED** |
| `0002_framework_generator_v1` | Framework generator cache, pixel crosswalk | `0001_initial_schema` | **APPLIED** |
| `0003_org_and_admin_workflows`| Framework approvals, org portal structures | `0002_framework_generator_v1` | **APPLIED** |
| `0004_validated_role_skills` | Validated role skill mappings | `0003_org_and_admin_workflows` | **APPLIED** |
| `0005_global_collection_engine`| Market data crawler, sources, extracted records | `0004_validated_role_skills` | **APPLIED** |
| `0006_universal_career_and_taxonomy`| Universal career ladders, specializations | `0005_global_collection_engine` | **APPLIED** |
| `0007_learning_module` | Learning plans, plan items, tasks, activities, resources | `0006_universal_career_and_taxonomy`| **APPLIED** |
| `0008_database_hardening` | Foreign key cascading, performance indexes | `0007_learning_module` | **APPLIED** |
| `0009_assessment_management` | Schedules, assignments, attempts, audit logs | `0008_database_hardening` | **APPLIED** |
| `0010_adaptive_skill_mapping`| Experience levels, adaptive roadmaps | `0009_assessment_management` | **APPLIED** |
| `0011_prior_skill_recognition`| Evidence submissions, skill claims, diagnostics | `0010_adaptive_skill_mapping` | **APPLIED** |
| `0012_role_abbreviations` | Abbreviation matrix, context mapping | `0011_prior_skill_recognition` | **APPLIED** |
| `0013_career_mobility_hub` | Career paths, mobility settings, aspirations, decisions | `0012_role_abbreviations` | **APPLIED** |
| `0014_workforce_planning` | Workforce plans, roles, skills | `0013_career_mobility_hub` | **APPLIED** |
| `0015_skill_library` | Skill library metadata, categories | `0014_workforce_planning` | **APPLIED** |
| `0016_organisation_governance`| Org governance, mapping proposals | `0015_skill_library` | **APPLIED** |
| `0017_skill_identity_uniqueness`| Canonical skill identities | `0016_organisation_governance` | **APPLIED** |
| `0018_role_identity_taxonomy`| Canonical role references | `0017_skill_identity_uniqueness` | **APPLIED** |
| `0019_update_ck_users_role` | Extended user role constraints | `0018_role_identity_taxonomy` | **APPLIED** |
| `0020_auth_email_tokens` | Security tokens, email verification | `0019_update_ck_users_role` | **APPLIED** |
| `0021_canonical_role_references`| Canonical role reference hardening | `0020_auth_email_tokens` | **APPLIED** |
| `0022_industry_taxonomy` | Industry sectors, variations | `0021_canonical_role_references`| **APPLIED** |
| `0023_skill_identity_terms` | Skill identity terms mapping | `0022_industry_taxonomy` | **APPLIED** |
| `0024_reconcile_schema_drift`| Alignment of models and schema | `0023_skill_identity_terms` | **APPLIED** |
| `0025_enterprise_database_reliability`| Idempotency records, audit trails | `0024_reconcile_schema_drift` | **APPLIED** |
| `0026_framework_lifecycle` | Framework draft, snapshot, background jobs, user notifications | `d57be6e10fc3` | **APPLIED** |
| `0027_mapping_drafts` | Mapping draft proposals | `724201152fe9` | **APPLIED** |
| `0028_universal_occ_intel` | Universal occupation crosswalk & sectors | `0027_mapping_drafts` | **APPLIED** |
| **`0029_employee_skill_intelligence`** | **Additive: `employee_skill_history`, `proficiency_change_requests` & task extensions** | `0028_universal_occ_intel` | **PLANNED (Phase 2-4)** |

---

## 2. Authoritative Database Tables (85+ Verified)

### Core Tenancy & Users
- `companies`: Primary tenant boundary (`id` VARCHAR(32)).
- `departments`: Functional org units scoped to company (`id`, `company_id`).
- `users`: User authentication & authorization identity (`id`, `company_id`, `role`, `email`, `employee_id`).
- `employees`: Core worker record (`id`, `company_id`, `department_id`, `role_id`, `manager_id`).

### Taxonomy, Roles & Skills
- `skills`: Canonical skill entities (`id` VARCHAR(64) e.g., S001-S065, `name`, `category`, `definition`).
- `skill_level_competencies`: Explicit L1-L5 behavior descriptors per skill.
- `job_roles`: Published organization roles (`id`, `company_id`, `job_title`, `department_id`, `career_level`).
- `role_skill_mappings`: Required skill assignments per role (`pixel_id`, `role_id`, `skill_id`, `required_level`, `lifecycle_status`, `approval_status`).
- `pixel_id_crosswalk`: 278 immutable Pixel IDs mapping legacy to canonical representations.

### Employee Proficiency & Evidence
- `employee_skill_assessments`: Recorded skill evaluations with provenance (`Validated`, `Manager assessed`, `Self-assessed`).
- `employee_evidence_submissions`: CV, portfolio, project evidence payloads.
- `employee_skill_claims`: Self-declared or extracted competencies pending review (`unverified`, `validation_requested`, `verified`).

### Learning & Tasks
- `learning_plans`: Structured learning plans per employee and target role.
- `learning_plan_items`: Skill-level milestones within a learning plan.
- `learning_tasks`: Concrete actionable learning tasks (`task_uid`, `employee_id`, `skill_id`, `due_date`, `status`).
- `learning_activities`: Immutable logs of completed learning events powering streaks.
- `employee_streaks`: Daily learning engagement statistics.

### Framework Lifecycle & Governance
- `framework_version_snapshots`: Immutable historical frozen framework snapshots upon publication.
- `framework_drafts`: Staged drafts of role skill framework modifications.
- `user_notifications`: In-app notification delivery to users.
- `assessment_audit_logs`: Audit logs for assessment and claim validation actions.
- `data_change_history`: Generic entity mutation audit log.

---

## 3. Required Additive Schema Extensions for P0/P1

To satisfy Phase 2, Phase 3, and Phase 4 requirements without breaking any existing table or destroying historical records:
1. `employee_skill_history`:
   - Tracks every validated rating transition with timestamps, prior/new level, change source, approver, and evidence ID.
2. `proficiency_change_requests`:
   - Dedicated workflow table for project-demonstrated skill improvement requests with status transitions (`draft` -> `submitted` -> `under_review` -> `more_evidence_required` -> `approved` / `rejected` / `withdrawn`).
3. Task lifecycle extensions:
   - Synchronized derived status calculations for `overdue` without mutating irreversible historical records.

