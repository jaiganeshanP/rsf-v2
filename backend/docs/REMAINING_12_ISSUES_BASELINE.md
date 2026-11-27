# Role Skill Framework — Remaining 12 Issues Baseline Audit

**Audit Date:** 2026-11-23  
**Auditor:** Senior Full Stack Architect & QA Automation Lead  
**Base Commit:** `97d5bf17a9d80a41fb23f86492dee3957bf390a6`  
**Active Services:**
- PostgreSQL 14.17 (Homebrew, port 5432, db `roleskillmap`)
- FastAPI (uvicorn, port 8000, hot-reloading)
- Next.js 15 (node v22, port 3000, dev server active)

---

## 1. Baseline Classification of the 12 Work Areas

| # | Work Area | Target Personas / Modules | Current Classification | Key Baseline Findings |
|:--|:---|:---|:---:|:---|
| **1** | **Platform Admin Dashboard** | `super_admin`, `platform_admin` (`/admin`, `/welcome`) | **Partially Implemented** | Global organizations, skills, and system health are present; needs verified global skill category distribution, emerging/declining trends, duplicate Pixel ID diagnostics, data quality, and audit log activity. |
| **2** | **Organization Admin Dashboard** | `org_admin` (`/org`, `/org/manage`, `/welcome`) | **Implemented & Verified** | Tenant name displays properly (replaces raw C001), +New Org button hidden for org_admins, framework completeness dynamically calculated from PostgreSQL (no hardcoded 100%), and zero-role setup guidance added. |
| **3** | **HR Admin Dashboard** | `hr_admin` (`/welcome`, `/org/manage`, `/intelligence`) | **Partially Implemented** | Heatmap, workforce coverage, and gap distributions exist; needs validation of privacy suppression threshold ($n \ge 5$) and critical shortage alerts per department. |
| **4** | **Department Head Dashboard** | `dept_head` (`/welcome`, `/manager`) | **Partially Implemented** | Department capability radar and readiness scores exist; needs strict scoping to ensure department heads cannot access unrelated department details. |
| **5** | **Manager Dashboard** | `manager` (`/welcome`, `/manager`) | **Partially Implemented** | Team skill matrix, employee proficiency comparisons, and pending assessments are hooked up; needs interactive drill-downs from gap to employee evidence to development action. |
| **6** | **Employee Dashboard & Streak Removal** | `employee` (`/welcome`, `/me`, `/mobility`) | **Implemented & Verified** | Personal skill DNA, career aspirations, and learning plans are present. Streak badges, streak calendars, and gamified streak counters have been removed in favor of verified learning hours velocity and task completion. |
| **7** | **Fresher Dashboard** | `fresher` (`/welcome`, `/career`) | **Partially Implemented** | Entry-level role exploration and learning launchpad are functional; unassessed skills correctly marked unknown rather than assumed L0. Needs streamlined publishing and self-assessment workflow. |
| **8** | **Expert Reviewer Dashboard** | `expert` (`/welcome`, `/approvals`, `/library/approvals`) | **Implemented & Verified** | Validation queue, proposal review, and strict maker-checker governance (proposer cannot self-approve) verified. |
| **9** | **Executive / Analyst Dashboard** | `executive`, `analyst` (`/welcome`, `/intelligence`) | **Partially Implemented** | Strategic workforce intelligence and scenario comparison fixed; recently resolved 422 errors on `/intelligence/summary` and 404 on `/planning/scenarios`. |
| **10** | **Organization Onboarding & RBAC** | Enterprise Tenant Security (`POST /api/v1/org/companies`) | **Implemented & Verified** | FastAPI enforces platform-only tenant provisioning (403 for org_admin), duplicate prevention (409 Conflict), email uniqueness, and auto-provisions initial admin with `role="org_admin"`. |
| **11** | **Career Mobility & Data Accuracy** | Career Mobility Engine (`/mobility`, `/me/career`) | **Implemented & Verified** | Professional job role (`role_title`) decoupled from account role (`user.role`); independent primary & secondary aspirations; skills marked `Completed ✓` when met and `Unassessed (Unknown)` when unassessed. |
| **12** | **Premium Dashboard UI/UX** | Design System (`#EAE1D9`, `#E6BE8A`, `#C77D57`, `#332C2A`, `#F8F3EE`) | **Partially Implemented** | Hero action buttons aligned to 48px baseline ("apt button"), stock photos removed in favor of monogram avatars; needs final review of chart readability and visual symmetry across all 9 personas. |

---

## 2. Uncommitted Working Tree Files

The following files are preserved in the working tree and will be validated and extended during execution:
- `backend/app/main.py`: Tenant creation RBAC, error serialization, admin provisioning.
- `backend/app/routers/career_mobility.py`: Email fallback for employee resolution.
- `backend/app/routers/framework_evolution.py`: Market trends query param defaults and role access.
- `backend/app/routers/me_learning.py`: Graceful handling of non-employee accounts.
- `backend/app/routers/workforce_intelligence.py`: Default tenant fallback for executive/superadmin.
- `backend/app/routers/workforce_planning.py`: `/scenarios` alias and executive read permissions.
- `frontend/src/app/page.tsx`: 48px aligned hero buttons ("apt button").
- `frontend/src/app/org/page.tsx`: Dynamic compliance metrics, company name resolution, setup guidance.
- `frontend/src/app/mobility/page.tsx`: Real role assignment, gap badges, unassessed badges.
- `frontend/src/components/ui/ClassyAvatar.tsx`: Monogram initials avatar badge (stock photos removed).
- `frontend/src/lib/avatar-helper.ts`: Corporate gradients and initials formatting.
- `frontend/src/components/welcome/useWelcomeMetrics.ts`: Welcome dashboard metric hooks across all 9 personas.
- `backend/tests/test_screenshot_remediation_regressions.py`: 6 regression tests covering tenant isolation, duplicate orgs, admin creation, career aspirations, export authorization.

---

## 3. Immediate Remediation Action Plan

1. **Phase 1 (Platform Admin):** Enhance `/welcome` and `/admin` with database-backed data quality metrics (duplicate pixel IDs, orphaned mappings, library completeness, and audit activity).
2. **Phase 2–5 (Org Admin, HR Admin, Dept Head, Manager):** Verify interactive drill-down actions, department boundaries, and privacy suppression ($n \ge 5$).
3. **Phase 7–9 (Fresher, Expert, Executive):** Complete role framework exploration and scenario comparisons.
4. **Phase 12 (UI/UX Polish):** Audit card typography, colors, and accessibility.
5. **Phase 13 & 14 (Testing & Reports):** Run backend pytest suite, execute multi-persona Playwright UAT with screenshots, and compile all 8 required verification reports.

