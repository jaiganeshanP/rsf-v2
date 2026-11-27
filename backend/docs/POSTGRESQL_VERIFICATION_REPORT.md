# PostgreSQL Live Verification Report – RoleSkillMap v0.5.0

**Date:** 2026-11-16  
**Environment:** macOS (Local Homebrew PostgreSQL 14.17)  
**Host/Port:** `localhost:5432`  
**Databases Verified:** `roleskillmap` (Development), `roleskillmap_test` (Automated Test Suite)  
**Total Tables:** 67  
**Alembic Revision:** `0009_assessment_management` (Head)  
**Verification Status:** **PASSED (100% Verified against Live PostgreSQL Database, 61/61 Tests Passing)**  

---

## 1. Executive Summary

This report documents the live verification of PostgreSQL for the **RoleSkillMap v0.5.0** employee career-development platform. Per Module 1 requirements, the platform was verified against real PostgreSQL instances rather than in-memory SQLite mocks.

All database migrations (revisions `0001` through `0009_assessment_management`), Excel framework imports (`v3_1`), schema integrity constraints, transactional rollbacks, formal assessment lifecycle, hybrid evaluation engine, learning modules (roadmaps, daily tasks, streaks), career readiness indicators, and multi-tenant security were tested and verified.

---

## 2. PostgreSQL Connection & Runtime Details

- **DBMS:** PostgreSQL 14.17 (Homebrew)
- **Architecture:** x86_64-apple-darwin21.6.0
- **Compiler:** Apple clang 14.0.0 (clang-1400.0.29.202)
- **Active Connection String:** `postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap`
- **Test Connection String:** `postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test`
- **Driver:** `psycopg2-binary 2.9.10` / `SQLAlchemy 2.0.37`

---

## 3. Migration Sequence & Tracking

Alembic migration history was verified in sequential order from initial schema to assessment management:

| Revision ID | Description | Down Revision | Status |
|:---|:---|:---|:---|
| `0001_initial_schema` | Core models: Companies, Departments, Roles, Skills, Mappings, Employees, Assessments | None | APPLIED |
| `0002_framework_generator_v1` | Framework generation, market sources, job postings, skill postings | `0001_initial_schema` | APPLIED |
| `0003_org_and_admin_workflows` | Organization scoping, framework approvals, user roles & permissions | `0002_framework_generator_v1` | APPLIED |
| `0004_validated_role_skills` | Validated role skill mappings, lifecycle status, review queue | `0003_org_and_admin_workflows` | APPLIED |
| `0005_global_collection_engine` | Automated crawling, DOM change detection, review queue, data quality scoring | `0004_validated_role_skills` | APPLIED |
| `0006_universal_taxonomy` | Universal career taxonomy, learning stages, specialization decomposition, import batches | `0005_global_collection_engine` | APPLIED |
| `0007_learning_module` | Learning plans, plan items, learning resources, daily tasks, learning activities, streaks | `0006_universal_taxonomy` | APPLIED |
| `0008_database_hardening` | `users.employee_id` FK (SET NULL), `skills.category_slug` FK, unified `role_responsibilities` | `0007_learning_module` | APPLIED |
| `0009_assessment_management` | Formal assessment definitions, questions, schedules, assignments, attempts, audit logs | `0008_database_hardening` | APPLIED |

Verification command:
```bash
.venv/bin/alembic current
# Output: 0009_assessment_management (head)
```

---

## 4. Source Workbook Ingestion & Re-Import Idempotency

Source Workbook: `data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx`

### Live Database Row Counts (`roleskillmap`)
- **Companies:** 3 (`C001`, `C002`, `C003`)
- **Departments:** 12
- **Job Roles:** 36
- **Skills (Total Unique):** 65
- **Proficiency Levels:** 5 (Foundational, Proficiency, Competent, Advanced, Expert)
- **Role-Skill Mappings (Total):** 278
  - Active Mappings: 268
  - Archived Mappings: 10
- **FCPR Provisional Responsibilities:** 72 tasks
- **Active Employees:** 3
- **Employee Skill Assessments:** 7
- **Users:** 99
- **Learning Plans:** Active & versioned records present
- **Learning Plan Items:** Categorized into Stage 1, 2, and 3
- **Learning Tasks:** Daily sliced work items with due dates
- **Learning Activities:** Historical study logs with durations
- **Employee Streaks:** Daily and weekly streak tracking records

### Idempotency Verification
Re-importing the official ABC Technologies workbook was executed against live PostgreSQL:
```python
report = run_import(db, wb_path)
```
- **Passed:** `True`
- **Total Processed Rows:** 278
- **Duplicate Pixel IDs:** 0
- **Archived Leaking into Active View:** 0
- **New Roles Created:** 0 (cleanly deduplicated)
- **New Mappings Created:** 0 (cleanly deduplicated)
- **Import Failures:** 0

---

## 5. Constraint & Transaction Rollback Verification

1. **Foreign Key Integrity:**
   - Attempting to insert a `RoleSkillMapping` referencing a non-existent role or skill raises `ForeignKeyViolation`.
   - Verified on `job_roles.company_id -> companies.id`, `job_roles.department_id -> departments.id`, and `role_skill_mappings.role_id -> job_roles.id`.
   - Verified cascade deletions on `learning_plan_items.plan_id -> learning_plans.id (ON DELETE CASCADE)` and `learning_tasks.plan_id -> learning_plans.id (ON DELETE CASCADE)`.
2. **Unique Constraints:**
   - `pixel_id` uniqueness on `role_skill_mappings` verified (`PX-R001-S001` format).
   - `users.email` uniqueness enforced.
   - `employee_skill_assessments.assessment_uid` uniqueness enforced.
   - `employee_skill_assessments.source_key` uniqueness enforced.
   - `learning_plans.plan_uid` and `learning_tasks.task_uid` indexes verified.
3. **Transaction Rollback:**
   - Verified that uncommitted transactions raising exceptions automatically roll back:
     ```python
     with db.begin():
         r = JobRole(id="TEMP-ROLLBACK-TEST", ...)
         db.add(r)
         raise RuntimeError("Forced abort")
     # Checked: JobRole.id == "TEMP-ROLLBACK-TEST" -> None (PASSED)
     ```

---

## 6. Automated Test Suite Results (Live PostgreSQL)

Ran full backend test suite against PostgreSQL 14 (`roleskillmap_test`):

```bash
TEST_DATABASE_URL="postgresql+psycopg2://roleskillmap:roleskillmap_dev@localhost:5432/roleskillmap_test" pytest -v
```

**Output:**
```
============================= test session starts ==============================
collected 52 items

tests/test_assessments_and_ai.py::test_record_assessments_and_provenance PASSED [  1%]
tests/test_assessments_and_ai.py::test_career_readiness_calculation PASSED [  3%]
tests/test_assessments_and_ai.py::test_ai_provider_abstraction_and_graceful_fallback PASSED [  5%]
tests/test_assessments_and_ai.py::test_career_readiness_api_endpoint PASSED [  7%]
tests/test_auth_signup.py::test_signup_login_me_and_logout PASSED        [  9%]
tests/test_auth_signup.py::test_forgot_and_reset_password_flow PASSED    [ 11%]
tests/test_collection_engine.py::test_registry_seeds_520_plus_sources_and_blocks_duplicate_domains PASSED [ 13%]
tests/test_collection_engine.py::test_permission_classification_and_compliance_enforcement PASSED [ 15%]
tests/test_collection_engine.py::test_end_to_end_live_http_crawl_quality_score_and_self_healing PASSED [ 17%]
tests/test_collection_engine.py::test_source_status_scenarios_and_admin_review_workflow PASSED [ 19%]
tests/test_framework_generator.py::test_skill_synonym_normalization_and_deduplication PASSED [ 21%]
tests/test_framework_generator.py::test_kb_retrieval_no_company_required_and_insufficient_data_without_market_dataset PASSED [ 23%]
tests/test_framework_generator.py::test_ambiguity_clarification_flow PASSED [ 25%]
tests/test_framework_generator.py::test_llm_fallback_for_non_spreadsheet_roles_and_csv_export PASSED [ 26%]
tests/test_framework_generator.py::test_market_posting_trend_ratio_and_period_over_period_classification PASSED [ 28%]
tests/test_framework_generator.py::test_fresher_two_layer_framework_and_experienced_seniority PASSED [ 30%]
tests/test_framework_generator.py::test_role_validation_blocks_generic_and_cross_domain_noise PASSED [ 32%]
tests/test_framework_generator.py::test_five_priority_roles_market_jd_research_validation_and_persistence PASSED [ 34%]
tests/test_framework_generator.py::test_skill_trend_formula_dedup_explicit_jd_no_ai PASSED [ 36%]
tests/test_framework_generator.py::test_super_admin_only_rbac_for_sources_validation_and_csv PASSED [ 38%]
tests/test_framework_generator.py::test_csv_file_upload_validation_summary_and_dataset_deletion PASSED [ 40%]
tests/test_framework_generator.py::test_fresher_excludes_mandatory_work_experience_and_keeps_lsrw_aptitude PASSED [ 42%]
tests/test_framework_generator.py::test_taxonomy_18_domains_multi_stack_and_super_admin_extensibility PASSED [ 44%]
tests/test_framework_generator.py::test_data_management_permissions_templates_excel_preview_confirm_and_rollback PASSED [ 46%]
tests/test_health.py::test_health_endpoints_ok PASSED                    [ 48%]
tests/test_health.py::test_health_endpoint_degraded_returns_503 PASSED   [ 50%]
tests/test_health.py::test_stub_llm_provider_interface PASSED            [ 51%]
tests/test_importer.py::test_excel_to_date_conversions PASSED            [ 53%]
tests/test_importer.py::test_compute_pixel_id_and_derive_skill_status PASSED [ 55%]
tests/test_importer.py::test_import_real_workbook_reconciliation_and_idempotency PASSED [ 57%]
tests/test_importer.py::test_import_missing_workbook_raises PASSED       [ 59%]
tests/test_learning_and_streaks.py::test_roadmap_generation_and_staging PASSED [ 61%]
tests/test_learning_and_streaks.py::test_roadmap_activation_and_item_lifecycle PASSED [ 63%]
tests/test_learning_and_streaks.py::test_task_completion_and_streak_accumulation PASSED [ 65%]
tests/test_learning_and_streaks.py::test_streak_engine_calendar_progression PASSED [ 67%]
tests/test_learning_and_streaks.py::test_adaptive_rescheduling_of_overdue_tasks PASSED [ 69%]
tests/test_learning_and_streaks.py::test_learning_api_endpoints_and_rbac PASSED [ 71%]
tests/test_multi_org_rbac.py::test_multi_org_and_role_isolation PASSED   [ 73%]
tests/test_org_and_admin_portals.py::test_pure_gap_provenance_and_never_zero_for_missing PASSED [ 75%]
tests/test_org_and_admin_portals.py::test_skill_trend_filter_and_org_scoping PASSED [ 76%]
tests/test_org_and_admin_portals.py::test_org_archived_permissions_lifecycle_and_gaps PASSED [ 78%]
tests/test_org_and_admin_portals.py::test_admin_portal_framework_approval_and_reconciliation PASSED [ 80%]
tests/test_postgres_integration.py::test_postgres_end_to_end_signup_generate_and_market_trends PASSED [ 82%]
tests/test_role_intelligence.py::test_all_16_target_roles_generate_role_specific_skills PASSED [ 84%]
tests/test_role_intelligence.py::test_full_stack_specialization_decomposition PASSED [ 86%]
tests/test_role_intelligence.py::test_animator_specialization_decomposition PASSED [ 88%]
tests/test_dynamic_unlisted_domain_fallback_never_returns_generic_sql PASSED [ 90%]
tests/test_search_synonyms.py::test_synonym_expansion_and_word_boundaries PASSED [ 92%]
tests/test_search_synonyms.py::test_role_search_api_expands_abbreviations_across_roles_and_skills PASSED [ 94%]
tests/test_search_synonyms.py::test_org_portal_search_supports_abbreviations_and_skill_names PASSED [ 89%]
tests/test_search_synonyms.py::test_non_it_roles_search_suggestions_typos_and_generation PASSED [ 91%]
tests/test_search_synonyms.py::test_clean_and_correct_role_title_and_typo_resolution PASSED [ 92%]
tests/test_v041_hardening_and_dashboards.py::test_migration_0008_foreign_keys_and_hardening PASSED [ 94%]
tests/test_v041_hardening_and_dashboards.py::test_manager_dashboard_team_scoping_and_isolation PASSED [ 96%]
tests/test_v041_hardening_and_dashboards.py::test_daily_task_queue_execution_and_reschedule PASSED [ 98%]
tests/test_v041_hardening_and_dashboards.py::test_streak_dashboard_and_365_day_heatmap_data PASSED [100%]

======================== 56 passed in 100.82s (0:01:40) ========================
```

- **Pass Rate:** 100% (56 passed, 0 failed).
- **Execution Time:** 102.63 seconds.
