# HR Employee-to-Internal-Vacancy Matching Verification Report

**Date of Verification:** 25 November 2026  
**Requirement Status:** **Requirement 12 — Reopened & Marked PASS (Verified End-to-End in Live Browser)**  
**Environment:** FastAPI Backend (`http://127.0.0.1:8000`) · Next.js 15.5.29 (`http://localhost:3000`) · PostgreSQL (`roleskillmap`)  

---

## 1. Confirmed Defect Summary & Root Cause

When HR Admin selected an employee from **Employees & Skills** (`/org` or `/org/gaps/[employeeId]/[roleId]`) and clicked **Match Internal Vacancies**, the application navigated to:

```text
/mobility?tab=matching&employee_id=E_GATE_dd0629
```

Before remediation, the destination rendered HR Admin's personal employee self-service view (`My Career Options`, HR Admin's own role/aspirations, `Set Aspiration`, and `Add Target Role`) instead of the selected employee's vacancy matching results.

**Root Causes Identified:**
1. `frontend/src/app/mobility/page.tsx` only supported tabs `"options" | "comparator" | "team" | "governance"`, ignored URL query parameters (`tab=matching`, `employee_id`, `return_to`), had no `<Suspense>` boundary for Next.js `useSearchParams()`, and fell back to `"options"` before `useAuth()` finished hydrating.
2. `backend/app/routers/internal_jobs.py::explore_internal_job_framework` ignored optional `employee_id` query parameters and only evaluated `current_user.employee_id` (`None` for HR Admin), preventing HR Admins and Managers from comparing a selected employee's actual proficiency against a vacancy's required proficiency.
3. `backend/app/services/internal_talent_matching.py` returned matching percentages and category counts but needed the employee's validated skills, full vacancy `required_skills` breakdown, and candidate-scoped `skill_comparison` rows in `/explore`.

---

## 2. Implemented Remediation (Reusing Single Unified Engine)

No duplicate matching engine or parallel module was created. All calculations reuse `backend/app/services/internal_talent_matching.py` and `latest_verified_by_skill`.

| Layer | File Changed | Key Behaviour Implemented |
| :--- | :--- | :--- |
| **Backend Service** | `backend/app/services/internal_talent_matching.py` | Extended `match_employee_to_vacancies` to return selected `employee` details + `validated_skills` and per-vacancy `required_skills`, `matched_skills`, `proficiency_gaps`, `missing_skills`, and `unassessed_skills`. Extended `get_vacancy_framework_with_employee_gaps` to support target `employee_id` and return candidate `employee` summary + `employee_match.skill_comparison` (vacancy required level vs employee actual level, provenance, gap, and status). |
| **Backend Router & Security** | `backend/app/routers/internal_jobs.py` | Enforced strict RBAC & tenant isolation on `GET /api/v1/internal-jobs/match/employee/{employee_id}` and `GET /api/v1/internal-jobs/{posting_id}/explore?employee_id=...`: `403` for cross-tenant `company_id`, unauthorized roles, or managers outside direct reports; `404` for nonexistent `employee_id` or unavailable/unpublished posting; `400` for empty `employee_id`. Zero personal career aspirations required. |
| **Frontend API Client** | `frontend/src/lib/api.ts` | Added typed `api.internalJobs.matchEmployee(employeeId)` and `api.internalJobs.explore(postingId, employeeId)` contracts (`EmployeeVacancyMatchOut`, `VacancyExploreOut`). |
| **Matching Workspace UI** | `frontend/src/components/mobility/InternalTalentMatchingView.tsx` | Displays `Back to Employee Profile` & `Employees & Skills` navigation, employee switcher (`#matching-employee-select`), selected employee card (name, current role, department, availability, validated skills), published vacancy cards (job title, department, matching %, required/matched/missing/unassessed skills, `Explore` button), Explore proficiency comparison modal, and explicit `403` / `404` / empty states. |
| **Mobility Hub Router** | `frontend/src/app/mobility/page.tsx` | Added `"matching"` tab wrapped in `<Suspense>`, hydrated `tab`, `employee_id`, and validated `return_to` query params, guarded role fallback on `!authLoading && user` so browser refresh preserves context, and hid `My Career Options` / `Set Aspiration` / `Propose Move` / `Add Target Role` when matching an employee profile. Preserved normal employee mobility behaviour. |
| **Entry Points** | `org/page.tsx`, `org/gaps/[employeeId]/[roleId]/page.tsx`, `org/preview/[employeeId]/page.tsx`, `manager/page.tsx` | Passed `&return_to=...` and exposed `Match Internal Vacancies` directly on Employee Directory rows, Gap Analysis profile pages, Employee Preview, and Manager team cards. |

---

## 3. Published Internal Vacancy & Candidate Database Verification (`C001`)

Verified against live PostgreSQL (`roleskillmap`):
- **Total Published & Approved `C001` Internal Vacancies:** **7** (`>= 5` requirement exceeded):
  1. `IJP-UAT-R008-01` — *AML Compliance Specialist* (`Risk & Compliance`, role `R008`)
  2. `IJP-UAT-R010-01` — *Senior Product Analyst* (`Product & Operations`, role `R010`)
  3. `IJP-UAT-R003-01` — *Credit Risk Analyst* (`Data & Analytics`, role `R003`)
  4. `IJP-UAT-R002-01` — *Senior BI Analyst* (`Data & Analytics`, role `R002`)
  5. `IJP-WP-6125D6EE` — *Financial Data Analyst* (`Data & Analytics`, role `R001`)
  6. `IJP-TEST-MATCH-01` — *Senior Financial Analyst* (`Analytics`, role `R001`)
  7. `IJP-UAT-R004-01` — *Backend Platform Engineer* (`Technology & Engineering`, role `R004`)
- **Primary Test Employee (`E_GATE_dd0629` — `Gate Tester dd0629`):**
  - Current Role: `Financial Data Analyst` (`R001`), Department: `Data & Analytics` (`D001`), Validated Skill: `SQL (L4 — Validated)`, zero recorded aspirations.
  - Matched across all 7 vacancies cleanly (`16.7%` on AML Compliance Specialist down to `0.0%` on Backend Platform Engineer).
- **Employee Switching (`E001` — `Rahul Sharma (Demo)`):**
  - 4 validated skills (`LIBOR Rate Reporting L3`, `Microsoft Excel L3`, `Python L3`, `SQL L4`); recomputes vacancy matches dynamically (`33.3%` AML Compliance Specialist, `22.2%` Credit Risk Analyst, `16.7%` Financial Data Analyst).
- **Cross-Tenant Boundary (`E003` — `Maya Patel (Demo)`, `C002` MediCore):**
  - Strictly rejected (`HTTP 403`) when accessed by FinEdge (`C001`) HR Admin.

---

## 4. Automated Test & Build Verification Results

| Check | Command | Scope & Outcome |
| :--- | :--- | :--- |
| **TypeScript Check** | `cd frontend && npx tsc --noEmit` | **PASS** — 0 type errors across frontend. |
| **Production Build** | `cd frontend && npm run build` | **PASS** — Exit code 0; `44/44` static pages built cleanly with `<Suspense>` on `/mobility`. |
| **Targeted Backend Suite** | `pytest tests/test_final_stakeholder_workflow.py tests/test_internal_jobs.py tests/test_career_mobility_hub.py tests/test_role_career_mobility_verification.py -v` | **18 passed, 0 failed** (`test_hr_employee_vacancy_matching_navigation_contract` verifies `match/employee`, `explore?employee_id=...`, aspiration-free employee support, missing `404`, employee switching, RBAC `403`, and cross-tenant `403`). |
| **Full Backend Regression** | `pytest tests/ -q` | **560 passed, 3 skipped, 0 failed** (the 3 skipped tests are live external LLM/Ollama provider checks gated by live service flags). |
| **HR Matching Browser E2E** | `npx playwright test e2e/hr-employee-vacancy-matching.spec.ts --reporter=list` | **2 passed, 0 failed** (`HR Admin navigates from Employees & Skills through matching, explore, refresh, switch, cross-tenant rejection, and back navigation` + `Employee login preserves standard My Career Options and aspiration controls`). |
| **Existing Mobility & Stakeholder E2E** | `npx playwright test e2e/career-mobility.spec.ts e2e/stakeholder-feedback-closure.spec.ts e2e/final-acceptance-verification.spec.ts e2e/final-journey-acceptance.spec.ts e2e/workforce-succession-stakeholder.spec.ts --reporter=list` | **20 passed, 0 failed** across all 9 personas and connected workflows. |

---

## 5. Before-and-After Visual Verification Evidence

- **Before Fix (Bug Reproduction):** [hr-matching-before-bug.png](file:///Users/JAI/rsf/docs/audit-evidence/hr-matching-before-bug.png) — `/mobility?tab=matching&employee_id=E_GATE_dd0629` logged in as `FinEdge HR Admin (Demo)` erroneously rendered `My Career Options`, HR Admin's personal target role card, `Set Aspiration`, and `Add Target Role`.
- **After Fix (Selected Employee Matching List):** [hr-matching-after-fixed.png](file:///Users/JAI/rsf/docs/audit-evidence/hr-matching-after-fixed.png) — Renders `Internal Talent Matching` tab active, `Gate Tester dd0629` summary card (`Financial Data Analyst`, `Data & Analytics`, validated `SQL L4`), 7 published internal vacancies with full skill breakdowns, and zero personal career option controls.
- **After Fix (Explore Proficiency Comparison Modal):** [hr-matching-explore-comparison.png](file:///Users/JAI/rsf/docs/audit-evidence/hr-matching-explore-comparison.png) — Clicking `Explore` renders vacancy required proficiency alongside `Gate Tester dd0629`'s actual proficiency (`SQL L4 Validated`, unassessed negative gaps, status).
- **After Fix (Switched Employee):** [hr-matching-switched-employee.png](file:///Users/JAI/rsf/docs/audit-evidence/hr-matching-switched-employee.png) — Switching to `Rahul Sharma (Demo) (E001)` immediately recomputes validated skills and vacancy match percentages (`33.3%`, `22.2%`, `16.7%`).
- **After Fix (Cross-Tenant Rejection):** [hr-matching-cross-tenant-rejected.png](file:///Users/JAI/rsf/docs/audit-evidence/hr-matching-cross-tenant-rejected.png) — Accessing cross-tenant employee `E003` displays `Access Rejected — Tenant Isolation / Authorization Policy` with zero data leakage.

---

## 6. Requirement 12 Closure Verdict

- **Requirement 12 (HR Employee-to-Internal-Vacancy Matching Navigation & Cross-Tenant Isolation):** **Reopened → VERIFIED & MARKED PASS** (after live browser E2E execution across `/org` → `E_GATE_dd0629` → `/mobility?tab=matching&employee_id=E_GATE_dd0629` → `>= 5` vacancies → `Explore` → reload persistence → employee switch → cross-tenant `E003` rejection → `Back to Employee Profile`).

