# ROLE SKILL FRAMEWORK (RSF) — REGRESSION COMPARISON REPORT

**Document Version:** 1.0.0  
**Date:** 18 November 2026  
**Auditor / Principal Engineer:** RSF Core Team  
**Comparison Baseline:** Pre-Sprint Assessment (57% Reported) vs Post-Sprint Release Candidate  

---

## 1. Regression Analysis Matrix

| Feature / Area | Pre-Sprint Baseline (Defective) | Post-Sprint Fixed Implementation | Regression Status |
| :--- | :--- | :--- | :--- |
| **Role Abbreviation Lookup** | Searches for `"SR"`, `"JR"`, `"PM"`, `"CFO"` returned 404 or generic fallback. | Database-backed resolution (`role_abbreviation_mappings`, `seniority_levels`). Ambiguity handled explicitly. | **RESOLVED / PASS** |
| **Market Datasets Query** | Full-table ORM joinedload of 102k rows timed out (>60s). | Core SQL `GROUP BY` aggregations filtering synthetic IDs (`SYNTH-%`). Responds in **0.56 seconds**. | **RESOLVED / PASS** |
| **User Signups (`ck_users_role`)** | Registering an organization created role `org_admin`, violating PostgreSQL check constraint. | Alembic migration `0019_update_ck_users_role.py` expanded constraint to include `org_admin` and `super_admin`. | **RESOLVED / PASS** |
| **Assessment Runner Crashes** | Attempt questions with option shape `{"key": "A"}` crashed frontend with `TypeError: undefined uppercase`. | Backend normalizes option output to `{"id": opt_id, "text": opt_text}`; frontend includes defensive fallback. | **RESOLVED / PASS** |
| **UI Form Interactions** | `<main>` container had `inert={!hydrated \|\| isLoading}`, locking form inputs. | Inertness confined strictly to the mobile navigation drawer (`mobileOpen ? true : undefined`). | **RESOLVED / PASS** |
| **Test Entity Purge** | Test company deletion failed on foreign key constraint from `department_profiles`. | `cleanup_test_data` recursively deletes child `DepartmentProfile` and `DataChangeHistory` records first. | **RESOLVED / PASS** |
| **Assessment Attempt Limits** | `start_assessment_attempt` checked global attempt limits, blocking assigned employee attempts. | Attempt limits scoped to `assignment_id` when taking assigned assessments. | **RESOLVED / PASS** |
| **Proficiency Scale Integrity** | Risk of collapsing L1–L5 scale into 4 levels. | 5-level scale (L1 Awareness, L2 Foundational, L3 Competent, L4 Advanced, L5 Expert) preserved 100%. | **VERIFIED / PASS** |
| **Task Completion Rule** | Risk of task completion inflating validated skill levels. | Tasks update streaks and roadmaps only; proficiency increases require formal assessment or validation. | **VERIFIED / PASS** |
| **Missing Assessment Handling** | Gaps defaulted unassessed competencies to L0. | Explicit `NOT ASSESSED` status and `actual_level=None`; unassessed warning rendered clearly. | **VERIFIED / PASS** |

---

## 2. Quantitative Verification Metrics

```
================================================================================
Metric                      Pre-Sprint State            Post-Sprint State
================================================================================
Pytest Tests Passing        142 / 175 (81.1%)           175 / 175 (100.0%)
Playwright E2E Passing       21 / 37  (56.7%)            37 / 37  (100.0%)
Next.js Production Build    Failing (cache / inert)      24 / 24 Routes Optimized
Database Migrations         Stalled at 0017             0018, 0019, 0020, 0021 Head
Market Dataset Latency      >60.00 seconds (Timeout)     0.56 seconds
Workbook Discrepancy        3 misclassified trends       217 Current, 32 Emerging, 19 Declining
================================================================================
```

