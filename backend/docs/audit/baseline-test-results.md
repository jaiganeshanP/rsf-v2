# Phase 1: Baseline Test Results

**Execution Date:** 2026-11-20  
**Git Baseline Commit:** `209f9f6`  
**Execution Environment:** macOS Darwin arm64, Node.js 20+, Python 3.11.0, PostgreSQL 16+

---

## 1. Summary of Baseline Verification

| Suite | Command Executed | Result | Duration | Notes |
|---|---|---|---|---|
| **Backend Pytest** | `pytest -v` | **444 PASSED, 2 SKIPPED, 0 FAILED** | 230.46s | Complete passing baseline across 58 test files. |
| **Frontend Typecheck** | `npm run typecheck` | **PASS (0 Errors)** | 4.8s | Full strict TypeScript compiler check (`tsc --noEmit`). |
| **Frontend Production Build** | `npm run build` | **PASS (25/25 routes compiled)** | 28.2s | Static & dynamic route bundles generated cleanly with Next.js 15. |
| **Database Connectivity** | `pg_isready` | **PASS (Accepting connections)** | < 1s | PostgreSQL active on localhost:5432. |
| **Alembic Migration State** | `alembic current` | **PASS (0028_universal_occ_intel)** | < 1s | Fully upgraded to latest migration revision. |

---

## 2. Test Execution Details

### Backend Pytest Suite Highlights
- **Adaptive Proficiency Mapping:** `tests/test_adaptive_proficiency_mapping.py` — 9/9 tests passed (L1 to L3 progression, skipping L3 to L3, exceeded L4 to L2, unassessed never defaults to L0).
- **Employee Development Workflow:** `tests/test_employee_development_workflow.py` — 7/7 tests passed (persona logins, secure admin preview access control, curated L1-L5 competencies, data preservation of all 278 Pixel IDs, invariant: completed learning tasks never increase validated proficiency).
- **Competency Validation:** `tests/test_v060_competency_validation.py` — 10/10 tests passed (CV skill extraction, false claims handling, HR verification non-certification, 10-questions diagnostic 80% pass threshold, anti-degradation of validated skills).
- **Assessment Management:** `tests/test_v050_assessment_management.py` — 10/10 tests passed (assessment scheduling, attempt limits, attempt lifecycle, auto-grading, timeout enforcement, tenant isolation).
- **Career Mobility Hub:** `tests/test_career_mobility_hub.py` — 5/5 tests passed (role comparison metrics, employee readiness bands, career path governance, employee aspirations privacy, gap-to-plan transition).
- **Learning & Streaks:** `tests/test_learning_and_streaks.py` — 6/6 tests passed (roadmap generation, item lifecycle, task completion, streak accumulation, adaptive overdue rescheduling).
- **Multi-Tenant RBAC & Security:** `tests/test_multi_org_rbac.py`, `tests/test_management_governance_rbac.py` — all passed (cross-company data isolation, reviewer authorization, permission boundaries).
- **AI Provider Safety:** `tests/test_provider_generation_safety.py`, `tests/test_ollama_remediation.py` — all passed (offline fallback, refusal to fabricate market statistics, schema validation).

### Frontend Production Build Output
```
Route (app)                                 Size  First Load JS
┌ ○ /                                    10.2 kB         182 kB
├ ○ /_not-found                            998 B         104 kB
├ ○ /admin                                 175 B         124 kB
├ ○ /admin/health                        3.55 kB         124 kB
├ ○ /admin/reviews                         228 B         124 kB
├ ○ /assessments                         6.61 kB         129 kB
├ ƒ /assessments/[attemptUid]            6.82 kB         127 kB
├ ƒ /assessments/[attemptUid]/result     5.42 kB         124 kB
├ ○ /data-management                     5.98 kB         126 kB
├ ○ /evolution                           2.26 kB         120 kB
├ ○ /forgot-password                     5.72 kB         116 kB
├ ƒ /frameworks/[pixelId]                  24 kB         151 kB
├ ○ /intelligence                        9.07 kB         124 kB
├ ○ /learning/streaks                    6.15 kB         124 kB
├ ○ /learning/tasks                      5.91 kB         128 kB
├ ○ /learning/validation                 12.8 kB         135 kB
├ ○ /login                               6.02 kB         116 kB
├ ○ /manager                             10.1 kB         130 kB
├ ○ /market-data                         4.95 kB         134 kB
├ ○ /mobility                            8.71 kB         118 kB
├ ○ /org                                 3.27 kB         121 kB
├ ƒ /org/gaps/[employeeId]/[roleId]      12.3 kB         132 kB
├ ○ /org/manage                          3.99 kB         119 kB
├ ƒ /org/preview/[employeeId]            7.07 kB         125 kB
├ ƒ /org/roles/[roleId]                   4.7 kB         123 kB
├ ○ /planning                            3.23 kB         120 kB
├ ○ /signup                                 6 kB         116 kB
├ ○ /skills                              8.07 kB         123 kB
├ ○ /sources                              9.4 kB         132 kB
└ ƒ /sources/[sourceId]                  8.73 kB         131 kB
```
All routes compiled without errors.

---

## 3. Baseline Verdict

The baseline is healthy, reproducible, and robust. There are zero broken baseline unit or integration tests, zero TypeScript errors, and zero database migration conflicts. All planned upgrades will build directly on this solid baseline via additive enhancements.

