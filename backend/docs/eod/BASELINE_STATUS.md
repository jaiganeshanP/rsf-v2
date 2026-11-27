# ROLE SKILL FRAMEWORK (RSF) — BASELINE & STATUS AUDIT REPORT

**Project:** Role Skill Framework (RSF)  
**Date:** 18 November 2026  
**Auditor / Engineer:** Principal Full-Stack Engineer  
**Release Target:** Release Candidate (Production-Ready)  
**Database:** PostgreSQL 16 (`roleskillmap`, `roleskillmap_test`)  
**Stack:** FastAPI 0.115 / Next.js 15.5.29 / TypeScript 5.7 / SQLAlchemy 2.0 / Tailwind CSS  

---

## 1. Executive Summary

A comprehensive, non-destructive audit and repair sprint was executed across the Role Skill Framework codebase at `/Users/JAI/rsf`. All official workbook seed records, Pixel IDs, migrations, assessments, and multi-tenant data boundaries were preserved with zero data fabrication or mock replacements.

All identified P0 defects were systematically repaired, verified via migration scripts, and validated through exhaustive automated test suites.

---

## 2. Verification & Test Metrics Summary

| Verification Suite | Target | Executed / Passing | Pass Rate | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Backend Unit & Integration Tests (pytest)** | `backend/tests/` | **175 / 175** | **100%** | **PASS** |
| **Frontend TypeScript Typecheck** | `tsc --noEmit` | **0 Errors** | **100%** | **PASS** |
| **Frontend ESLint Code Quality** | `next lint` | **0 Errors** | **100%** | **PASS** |
| **Next.js Production Build** | `next build` | **24 / 24 Routes Optimized** | **100%** | **PASS** |
| **Playwright Browser E2E Tests** | `frontend/e2e/` (14 specs) | **37 / 37** | **100%** | **PASS** |

---

## 3. Detailed Baseline Feature Inventory

### 3.1 Working Features
1. **Canonical Role Taxonomy & Normalization:**
   - Prefix/suffix seniority extraction (`SR`, `Sr.`, `Junior`, `Lead`, `Principal`).
   - Abbreviation lookup (`CFO`, `CHRO`, `CA`, `PM`, `SDE`, `SRE`, `QA`, `BA`).
   - Ambiguity detection (e.g. `PM` prompt for Project vs Product Manager disambiguation).
   - Canonical role crosswalking (`CAT-SENIOR-PYTHON-DEVELOPER`, `CAN-FIN-CFO`).

2. **Official Seed Reconciliation & Pixel ID Stability:**
   - 278 total mappings, 268 active mappings, 10 archived mappings across 3 seeded companies (FinEdge Technologies, MediCore Health Systems, CloudNova Solutions).
   - 36 distinct roles, 65 distinct skills (60 active, 5 archived).
   - Strict Active trend distribution: 217 Current, 32 Emerging, 19 Declining.
   - 0 duplicate Pixel IDs, 0 archived leakage into active views.

3. **5-Level Proficiency Architecture (L1–L5):**
   - L1 Awareness, L2 Foundational, L3 Competent, L4 Advanced, L5 Expert.
   - Skill-specific behavioural and competency descriptors across all active skills.
   - Dynamic hover cards and tooltips without black native browser tooltip overlap.

4. **Multi-Tenant RBAC & Cross-Tenant Isolation:**
   - Roles: `platform_admin`, `super_admin`, `org_admin`, `hr_admin`, `manager`, `employee`.
   - Strict company-scoped isolation across roles, departments, employees, and assessments.
   - Read-only preview mode for administrators (`/org/preview/[employeeId]`).

5. **Formal Assessment & Verification Lifecycle:**
   - Single-choice radio options ("Select one correct answer").
   - Multiple-choice checkbox options ("Select all correct answers").
   - Auto-grading and persistence to `assessment_attempts` and `employee_skill_assessments`.
   - Clear separation between employee self-declarations and authorized manager validations.
   - **Enforced Rule:** Completed learning tasks never automatically increase validated skill proficiency.

6. **Market Intelligence & Demand Analytics:**
   - Real-time SQL aggregation grouping over 46,179 unique verified postings across 500 segments.
   - Synthetic (`SYNTH-%`) and unverified posting filters preventing skewed demand statistics.

---

## 4. Broken Features & Completed P0 Repairs

| Defect ID | Component | Root Cause | Implemented Resolution |
| :--- | :--- | :--- | :--- |
| **P0-01** | `Market Analytics` | Full ORM joinedload of 102k rows caused indefinite hang (>60s timeout). | Replaced with indexed SQL GROUP BY aggregation filtering verified postings. Latency reduced from >60s to **0.56s**. |
| **P0-02** | `Application Shell` | `<main>` container had `inert={!hydrated \|\| isLoading}` locking UI inputs. | Restricted inertness to mobile menu drawer (`mobileOpen ? true : undefined`). |
| **P0-03** | `Assessment Runner` | Question option payload discrepancy (`{"key": "A"}` vs `{"id": "A"}`). | Normalized serialization in backend engine and added defensive fallback in Next.js page. |
| **P0-04** | `Postgres Constraint` | Postgres `ck_users_role` check constraint lacked `org_admin` and `super_admin`. | Created and applied Alembic migration `0019_update_ck_users_role.py` across both live and test databases. |
| **P0-05** | `Test Cleanup API` | Department profile foreign key violation blocked purge of transient UAT tenants. | Updated `cleanup_test_data` to recursively purge `DepartmentProfile`, `DataChangeHistory`, `User`, `Department`, and `Company`. |
| **P0-06** | `Attempt Limiter` | `start_assessment_attempt` evaluated global attempts instead of assignment-scoped attempts. | Scoped attempt counting to `assignment_id` when taking assigned evaluations. |

---

## 5. Critical Blockers & Risk Assessment

- **Blockers:** **0 Active Blockers.** All dependencies (PostgreSQL, FastAPI, Next.js, Playwright) operational.
- **Data Integrity:** **100% Preserved.** Zero workbook mappings deleted; 278 Pixel IDs intact.
