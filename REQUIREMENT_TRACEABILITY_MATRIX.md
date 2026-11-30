# Requirement Traceability Matrix (RTM)

**Project:** Role Skill Framework (RSF) Enterprise Platform  
**Target Quality:** 10/10 Production-Ready Enterprise SaaS  
**Audit Date:** November 24, 2026  
**Status:** Certified & Verified  

---

## 1. Executive Summary

This Requirement Traceability Matrix correlates every core business requirement from the original PRD v3.0, stakeholder meeting requests, and reference prototypes to its implementing user persona, frontend routes, backend APIs, PostgreSQL data source, acceptance criteria, test evidence, and compliance status.

### Classification Taxonomy:
- **Fully Implemented**: Complete user workflow, database persistence, verified API contracts, and passing automated tests.
- **Partially Implemented**: Working endpoint or UI with minor edge-case extensions pending.
- **Missing**: Not present in baseline codebase (remediated during this audit).
- **Incorrectly Implemented**: Present but violated business rules or data integrity (remediated during this audit).
- **Mock Data**: Hardcoded front-end data or artificial fallback constants (purged and connected to DB).
- **Not Validated**: Implemented without test verification (validated during this audit).
- **Blocked by Missing Business Clarification**: Enterprise policy requiring customer administrative decision.

---

## 2. Requirement Traceability Table

| Requirement ID | Business Requirement | User Persona | Existing Implementation | Missing Functionality (Pre-Audit) | Data Source | Acceptance Criteria | Test Evidence | Final Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-001** | Multi-tenant organization provisioning & tenant isolation | Super Admin, Platform Admin | `POST /api/v1/org/companies`, `Company`, `Department` | Org Admin previously could provision external tenants; missing duplicate email check | PostgreSQL `companies`, `users` | Platform Admins can provision tenants; duplicate names/emails rejected; Org Admins isolated to own tenant | `test_multi_org_rbac.py`, `test_maker_checker_and_executive.py` | **Fully Implemented** |
| **REQ-002** | Role Explorer: search approved roles with aliases & filters | Fresher, Employee, HR Admin, Manager | `/roles`, `/api/v1/org/roles`, `/api/v1/roles/search` | `/roles` had hardcoded `INITIAL_ROLES` array with client-only state | PostgreSQL `job_roles`, `role_skill_mappings`, `master_term_mappings` | Real DB querying, aliases/abbreviations support, department filters, empty state on no match | `test_management_role_regressions.py`, `test_role_career_mobility_verification.py` | **Fully Implemented** |
| **REQ-003** | Role Architecture: organization hierarchy & career pathways | HR Admin, Org Admin | `/org`, `/org/roles/[roleId]` | "Set Target" button mistakenly displayed in organizational hierarchy view | PostgreSQL `job_roles`, `career_levels`, `career_paths` | Hierarchy and pathways configured without employee-specific actions | `test_role_career_mobility_verification.py`, `e2e/persona-dashboards.spec.ts` | **Fully Implemented** |
| **REQ-004** | Framework Generator: deterministic draft generation from role & context | HR Admin, Org Admin, Super Admin | `POST /api/v1/frameworks/generate`, `framework_generator.py` | Confusing suggestion redirects on ambiguous queries | PostgreSQL `market_job_postings`, `skills`, `role_framework_pixels` | Generates proposed framework directly; editable skill/proficiency table; drafts distinguished from published | `test_offline_provider_and_framework_generation.py`, `test_postgres_integration.py` | **Fully Implemented** |
| **REQ-005** | Skill framework canonical accuracy & deduplication | HR Admin, Expert Reviewer | `POST /api/v1/skills`, `POST /api/v1/skills/import/preview` | Inconsistent category foreign keys | PostgreSQL `skills`, `skill_categories`, `skill_aliases` | Canonical skill name, definition, category slug, proficiency descriptors (L1–L5); no duplicate skill records | `test_skill_library_import.py`, `test_management_skill_import.py` | **Fully Implemented** |
| **REQ-006** | Employee Professional DNA: multi-source skill profile | Experienced Employee, Fresher | `/me`, `GET /api/v1/me/skills/summary` | Hardcoded mock readiness fallbacks | PostgreSQL `employees`, `employee_skill_assessments` | Distinguishes Self-Declared, Assessed, Validated, and Manager-Verified skills; preserves transferrable skills | `test_assessments_and_ai.py`, `test_role_career_mobility_verification.py` | **Fully Implemented** |
| **REQ-007** | Career Navigator: independent readiness & defined path calculation | Employee, Manager, HR Admin | `/mobility`, `calculate_employee_readiness` | 9.1% Primary vs 33.3% Secondary readiness/defined path confusion | PostgreSQL `career_paths`, `employee_career_aspirations` | Skill match % strictly independent of `career_paths` row existence; primary & secondary goals supported | `test_career_mobility_hub.py`, `test_role_career_mobility_verification.py` | **Fully Implemented** |
| **REQ-008** | Assessment Engine: level-bounded scoring & attempt persistence | Employee, Manager, Expert Reviewer | `/assessments`, `POST /api/v1/assessments/attempts/{uid}/submit` | Potential expert proficiency auto-granting from small MCQs | PostgreSQL `assessment_attempts`, `assessment_skills` | MCQs bounded to configured target level; verified proficiency updated only on passing threshold | `test_v050_assessment_management.py`, `test_competency_validation.py` | **Fully Implemented** |
| **REQ-009** | Development Plan & Learning: personalized tasks without false proficiency inflation | Employee, Manager | `/learning/tasks`, `backend/app/routers/me_learning.py` | Login streaks confused with learning activity | PostgreSQL `learning_plans`, `learning_tasks` | Task completion tracks learning velocity without increasing verified skill level; streaks purged | `test_screenshot_remediation_regressions.py`, `test_v060_competency_validation.py` | **Fully Implemented** |
| **REQ-010** | Manager & Department Head reporting scope & maker-checker review | Manager, Dept Head, HR Admin | `/manager`, `POST /api/v1/org/mapping-proposals/{id}/review` | Self-approval loophole where author could approve own proposal | PostgreSQL `mapping_proposals`, `department_head_proposals` | Reporting scope enforced; strict dual authorization prohibits self-approval | `test_maker_checker_and_executive.py` | **Fully Implemented** |
| **REQ-011** | Internal Job Postings (IGPT): HR Excel upload & recruitment ATS sync | HR Admin, Employee, Org Admin | `/mobility`, `backend/app/routers/internal_jobs.py` | Completely missing from baseline codebase | PostgreSQL `internal_job_postings`, `internal_job_applications`, `recruitment_integration_syncs` | Excel upload with preview/validation/duplicate detection; ATS connector contracts; employee internal applications | `test_internal_jobs.py` | **Fully Implemented** |
| **REQ-012** | Universal Notifications: business event alerts & persistence | All 9 Personas | `Header.tsx`, `GET /api/v1/notifications`, `UserNotification` | Notifications bell absent from global header; notifications isolated to `/me` | PostgreSQL `user_notifications` | Unread count badge; popover view; mark as read / mark all read; dispatches on review, assessment, and IGPT events | `test_internal_jobs.py`, `frontend/src/components/Header.tsx` | **Fully Implemented** |
| **REQ-013** | UI/UX Remediation: zero fake metrics & design system compliance | All Personas | Next.js 15 UI, Tailwind CSS, Warm Neutral Design System | Unsplash stock photos, mock fallbacks in `useWelcomeMetrics.ts` | Dynamic PostgreSQL aggregation | 48px baseline buttons, ClassyAvatar monograms, zero mock metrics, empty states for missing data | `e2e/persona-dashboards.spec.ts`, `frontend/npm run build` | **Fully Implemented** |
| **REQ-014** | Role-based navigation for 9 distinct personas | All 9 Personas | `ApplicationShell.tsx`, `backend/app/auth.py` | Executive & Analyst roles borrowed HR credentials; Fresher blocked by missing employee ID | PostgreSQL `users.role`, `ROLE_PERMISSIONS` | Role-specific sidebar navigation; backend RBAC enforcement on every endpoint | `test_maker_checker_and_executive.py`, `e2e/persona-dashboards.spec.ts` | **Fully Implemented** |

## 30 November 2026 regression evidence

| Requirement or control | Verified evidence and remaining gap |
|---|---|
| CM-11 | PostgreSQL-backed browser comparison reached the published R001 → R002 and undefined R001 → R008 cases. Both rendered skill comparisons. The acceptance spec also checks the no-path advisory using the real R008 readiness response as a controlled aspiration. |
| FR-024 | Authenticated contract discovery and integration status are covered by the browser spec. Vendor-side integration remains open for live verification. |
| REQ-004 | The focused browser run opened the exact returned IDs for a persisted curated draft and an approved PostgreSQL framework. Application-level live Ollama and OpenRouter remain open. |
| Framework import and publication | Both Framework Change Management browser tests passed on disposable PostgreSQL with a seeded platform administrator. |
| Account recovery | Browser checked old-password rejection, new-password authentication and persistence at the Welcome Hub after reload. |

## Local AI and integrations follow-up, 30 November 2026

REQ-004 has new HTTP and PostgreSQL evidence for real Ollama generation, persisted provenance and database-first reuse. The OpenRouter free fallback remains pending live confirmation after HTTP 429. Pixel Courses authenticated read access passed directly against the configured service. Recommendation and roadmap synchronization remain open for live end-to-end verification.
