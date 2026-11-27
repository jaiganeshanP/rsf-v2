# Phase 1: Data Lineage and Traceability Report

**Audit Date:** 2026-11-20  
**Evaluator:** RSF Enterprise Systems Team  
**Evaluation Target:** End-to-End Data Lineage Chain  
**Status Overview:** Verified end-to-end with specific missing connectors identified in Phase 2/3/4 employee lifecycle interfaces.

---

## 1. Complete Lineage Chain Mapping

The Role Skill Framework data lineage connects raw market evidence and corporate workbooks to employee progression and career mobility:

```
[Imported Workbook / AI Market Evidence]
                    │
                    ▼
       [Canonical Skill Taxonomy]
                    │
                    ▼
         [Role & Skill Mapping]
                    │
                    ▼
     [Required Proficiency Descriptors]
                    │
                    ▼
     [Published Org Framework (Pixel ID)]
                    │
                    ▼
        [Employee Role Assignment]
                    │
                    ▼
       [Employee Actual Proficiency]
                    │
                    ▼
         [Assessment & Evidence]
                    │
                    ▼
        [Manager Review & Validation]
                    │
                    ▼
          [Deterministic Gap Score]
                    │
                    ▼
         [Learning / Development Plan]
                    │
                    ▼
     [Career Mobility & Transition Paths]
                    │
                    ▼
         [Historical Skill Progress]
```

---

## 2. Step-by-Step Transition Audit

| # | Lineage Step | Source Table / Keys | Service / Engine Function | API Endpoint | Frontend Route | Status | Observed Findings |
|---|---|---|---|---|---|---|---|
| **1** | **Workbook & Market Evidence** | `market_job_postings`, `market_posting_skills`, `data_import_batches` (PK: `id`, FK: `batch_id`) | `app.services.market_analytics.ingest_market_postings_csv`, `app.importer.import_workbook` | `POST /api/v1/market-data/ingest-csv`, `GET /api/v1/market-data/summary` | `/market-data`, `/sources` | **PASS** | Deduplicated postings; verified sample thresholds; minimum 30 sample size required. |
| **2** | **Canonical Skill Taxonomy** | `skills`, `skill_canonical_identities`, `skill_identity_terms` (PK: `id`, `term_normalized`) | `app.services.canonical_role_engine`, `app.services.taxonomy_catalog` | `GET /api/v1/skills`, `POST /api/v1/taxonomy/skills` | `/skills`, `/intelligence` | **PASS** | 65 official skills (S001-S065) deduplicated; alias terms preserved; category and definition enforced. |
| **3** | **Role & Skill Mapping** | `role_skill_mappings`, `pixel_id_crosswalk` (PK: `id`, `pixel_id`) | `app.services.framework_generator.generate_role_framework` | `GET /api/v1/roles/{role_id}`, `GET /api/v1/frameworks/{pixel_id}` | `/frameworks/[pixelId]`, `/org/roles/[roleId]` | **PASS** | Canonical Pixel IDs preserved; 14-column output format supported. |
| **4** | **Required Proficiency Descriptors** | `skill_level_competencies` (PK: `id`, UK: `skill_id` + `level`) | `app.services.competency_breakdown.get_skill_competencies` | `GET /api/v1/skills/{skill_id}/competencies` | Modal in `/frameworks/[pixelId]` | **PASS** | L1 through L5 specific behavior descriptors seeded and tested. |
| **5** | **Published Org Framework** | `framework_version_snapshots`, `framework_approvals` (PK: `id`, FK: `role_id`, `company_id`) | `app.services.cascading_recalculation_service.publish_framework` | `POST /api/v1/admin/frameworks/decide`, `POST /api/v1/framework/versions/{id}/publish` | `/org/manage`, `/evolution` | **PASS** | Snapshot frozen upon publish; versions increment monotonically; unapproved drafts kept isolated. |
| **6** | **Employee Role Assignment** | `employees`, `job_roles`, `departments`, `companies` (PK: `id`, FK: `company_id`, `role_id`, `department_id`) | `app.services.org_portal.list_org_employees` | `GET /api/v1/org/employees`, `GET /api/v1/org/members` | `/org`, `/org/manage` | **PASS** | Multi-tenant company scoping strictly enforced; cross-tenant access returns 403 Forbidden. |
| **7** | **Employee Actual Proficiency** | `employee_skill_assessments` (PK: `id`, FK: `employee_id`, `skill_id`, `company_id`) | `app.services.proficiency_records.latest_verified_by_skill` | `GET /api/v1/org/employees/{id}/assessments` | `/org/preview/[employeeId]` | **PASS** | Distinguishes `Validated`, `Manager assessed`, `Self-assessed`. Missing skills never default to L0. |
| **8** | **Assessment & Evidence** | `employee_evidence_submissions`, `employee_skill_claims` (PK: `id`, FK: `submission_id`) | `app.services.evidence_engine.record_employee_evidence` | `POST /api/v1/validation/evidence`, `POST /api/v1/validation/cv/preview` | `/learning/validation` | **PASS** | Uploaded documents & claims stored as `unverified`; requires formal validation review. |
| **9** | **Manager Review & Validation** | `employee_skill_claims`, `assessment_audit_logs` (PK: `id`) | `app.services.competency_validation.api_validate_claim` | `POST /api/v1/validation/claims/{claim_uid}/validate` | `/learning/validation` | **PARTIAL** | Core validation logic exists; however, a dedicated employee-facing `/me/proficiency-requests` and manager queue `/managers/proficiency-requests` requires standardized reconciliation. |
| **10** | **Deterministic Gap Calculation** | `role_skill_mappings` vs `employee_skill_assessments` | `app.services.org_portal.get_employee_role_gaps` | `GET /api/v1/org/employees/{id}/gaps/{role_id}` | `/org/gaps/[employeeId]/[roleId]` | **PASS** | Deterministic formulas: `gap = max(0, required_level - actual_level)`. Exceeded requirements preserved as negative gap or zero shortfall. |
| **11** | **Learning / Development Plan** | `learning_plans`, `learning_plan_items`, `learning_tasks` (PK: `id`, FK: `plan_id`) | `app.services.learning_engine.generate_learning_roadmap` | `POST /api/v1/learning/roadmaps/generate`, `GET /api/v1/learning/tasks/daily` | `/learning/tasks`, `/planning` | **PARTIAL** | Tasks generated and streak tracking works; however, dedicated `/me/learning/tasks` and overdue query `/me/learning/overdue` are missing. |
| **12** | **Career Mobility & Transitions** | `career_paths`, `company_mobility_settings`, `career_move_decisions` (PK: `id`) | `app.services.career_mobility_engine.compare_roles`, `calculate_employee_readiness` | `GET /api/v1/mobility/compare`, `GET /api/v1/mobility/readiness/{employee_id}/{target_role_id}` | `/mobility` | **PASS** | Role overlap and employee readiness computed independently; transferable skills and shortfalls isolated. |
| **13** | **Historical Progress & Auditing** | `assessment_audit_logs`, `data_change_history` | `record_assessment`, `log_audit_event` | Audit queries internal | Not exposed to employee | **PARTIAL** | Comprehensive audit logs exist in `assessment_audit_logs`; however, a dedicated immutable timeline table `employee_skill_history` and `/me/skills/journey` route is required for Phase 2. |

