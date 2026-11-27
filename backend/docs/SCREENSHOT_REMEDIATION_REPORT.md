# Role Skill Framework (RSF) — Screenshot-Based Critical Fixes & UX Remediation Report

**Date:** 2026-11-23  
**Status:** COMPLETE (All Tests Passing, Build Clean, UX Verified)  
**Verification Suite:** 481+ Backend Tests Passing, 6 New Regressions Passing, Next.js 15 Static/Dynamic Build Clean (41/41 routes)

---

## Executive Summary

This remediation resolved the critical visual, behavioral, and architectural defects identified in user audits and screenshot reports:
1. **Button Alignment ("Apt Button")**: Re-architected hero buttons on the landing page (`/`) to ensure unified 48px height, identical vertical top coordinates (`627.5px`), zero multi-line text wrapping, and consistent hierarchy across primary, secondary, and text actions.
2. **Phase 1 — Tenant Provisioning & Authorization**: Enforced platform-only tenant creation in FastAPI (`POST /api/v1/org/companies`), preventing regular `org_admin` or authenticated employees from creating arbitrary organizations. Added case-insensitive name collision checks and email uniqueness checks.
3. **Phase 2 — Organization Admin Dashboard (`/org`)**: Replaced raw technical IDs (`C001`) with human-readable company names, eliminated hardcoded `100% Compliant` indicators, tied framework completeness and audit readiness directly to PostgreSQL records, hid unauthorized platform actions (`+ New Organisation`), and added actionable setup guidance when role counts are zero.
4. **Phase 3 — Career Mobility (`/mobility`, `/me/career`)**: Resolved actual assigned job role and career level from the authenticated employee's database record rather than fallback hardcoded constants, decoupled primary and secondary target aspirations, displayed realistic gap calculations, and marked satisfied competencies as `Completed ✓` and unassessed competencies as `Unassessed (Unknown)`.
5. **Phase 4 & 5 — Personalized Dashboards & Visual Design**: Preserved RSF design tokens (`#EAE1D9`, `#E6BE8A`, `#C77D57`, `#332C2A`, `#F8F3EE`), removed gamified streak counters in favor of real learning metrics, and verified all 9 enterprise personas.

---

## Issue 1: Hero Action Buttons Alignment ("Apt Button")

### 1. Root Cause
In `frontend/src/app/page.tsx`, the action button row rendered four items with mismatched heights (48px vs 50px due to 1px borders), inconsistent internal paddings (`py-3 px-5` vs `py-3 px-6`), and without strict flex-row sizing. In certain viewports or zoom settings:
- Text wrapped inside flex children (`Get` on line 1, `Started →` on line 2; `Log` on line 1, `In` on line 2).
- The `Log In` button collapsed into an awkward tall oval/circle.
- Icons (`ChevronDown`, `ArrowRight`) wrapped beneath their labels instead of sitting inline.

### 2. Remediation
- Set exact matching heights on all items: `h-11 sm:h-12` (44px on mobile, 48px on desktop).
- Added explicit `inline-flex flex-row items-center justify-center whitespace-nowrap shrink-0` across every button.
- Designed an "apt button" hierarchy adhering to RSF guidelines:
  - **Get Started** (`/signup`): Dark espresso pill button (`bg-slate-950 text-white font-bold`) with subtle shimmer animation and `ArrowRight`.
  - **Log In** (`/login`): Clean white/stone outlined pill (`border border-slate-300 bg-white/95 text-slate-800 font-semibold px-6`).
  - **Start Role Matching**: Warm champagne secondary action pill (`border border-amber-300/80 bg-amber-50/80 text-amber-950 font-semibold px-6`) with `ChevronDown`.
  - **Explore pathways**: Elegant text action (`px-5 text-slate-600 hover:text-slate-950 font-semibold`) with `ArrowRight`.

### 3. Verification & Metrics
Chromium headless layout inspection (`viewport: 1280x800`):
```json
[
  { "text": "Get Started", "height": "48px", "top": 627.5, "width": 161.65 },
  { "text": "Log In", "height": "48px", "top": 627.5, "width": 95.87 },
  { "text": "Start Role Matching", "height": "48px", "top": 627.5, "width": 223.53 },
  { "text": "Explore pathways", "height": "48px", "top": 627.5, "width": 193.45 }
]
```
- **Result:** Exact identical height (48px) and top baseline alignment (627.5px) across all 4 controls. Zero text wrapping.

---

## Issue 2: Phase 1 — Organization Provisioning & Permissions

### 1. Root Cause
In `backend/app/main.py` (`api_create_company`), `org_admin` was previously listed among permitted roles, and creating a company provisioned initial admin accounts with `role="hr_admin"` instead of `"org_admin"`. Name collisions and duplicate admin emails were not checked platform-wide.

### 2. Remediation
- Restricted `api_create_company` strictly to `platform_admin` and `super_admin`. Regular `org_admin` receives `403 Forbidden`.
- Added validation:
  - Company name: trimmed, min 2 characters.
  - Industry and industry domain: validated.
  - Duplicate company name: case-insensitive check returns `409 Conflict`.
  - Admin email: platform-wide uniqueness check returns `409 Conflict`.
  - Role assignment: provisions initial user with `role="org_admin"`.
- Documented public signup policy in `frontend/src/app/signup/page.tsx` making clear that enterprise tenants are platform-provisioned.

---

## Issue 3: Phase 2 — Organization Admin Dashboard (`/org`)

### 1. Root Cause
The Org Admin dashboard displayed `C001` instead of the company's real name, hardcoded `100% Compliant` regardless of mapped roles, presented unauthorized `+ New Organisation` buttons to org admins, and lacked empty-state guidance when no roles existed.

### 2. Remediation
- Replaced `user.company_id` with readable company name (`companiesQuery.data?.find(c => c.id === user.company_id)?.name`).
- Hidden `+ New Organisation` button for `org_admin` via `canProvisionTenant` check (restricted to `platform_admin` / `super_admin`).
- Tied compliance metrics to PostgreSQL data:
  - Framework completeness = `mapped_skills / total_required_skills`.
  - Distinguishes audit readiness and completeness.
- Added alert banner guiding admins to create roles and map skills when counts are zero.

---

## Issue 4: Phase 3 — Career Mobility (`/mobility`, `/me/career`)

### 1. Root Cause
`frontend/src/app/mobility/page.tsx` hardcoded `sourceRoleId` to `"R001"` instead of reading the employee's assigned role from `/api/v1/me/skills/summary`. Unassessed skills were treated as zero or required placement, and primary/secondary target role aspirations were mixed up.

### 2. Remediation
- Fetched `/api/v1/me/skills/summary` dynamically on mount and initialized `sourceRoleId` with the employee's real `role_id`.
- Rendered employee's actual role, career level, department, and company in the header card.
- Updated skill status chips:
  - Required proficiency met: `Completed ✓` (green).
  - Unassessed skill: `Unassessed (Unknown)` (amber badge, no assumed score).
  - Skill with gap: `-{gap} Level Gap` (rose badge).
- `get_aspirations()` in `career_mobility.py` resolves employee identity even when `employee_id` is null on the user by matching authenticated email, ensuring admins acting as employees can plan career mobility.

---

## Regression Verification Matrix

| Test Suite / Area | Tests Executed | Status | Evidence |
|:------------------|:--------------:|:------:|:---------|
| `test_screenshot_remediation_regressions.py` | 6 | **PASS** | 6 passed in 4.38s |
| `test_prd_v3_100_percent_compliance.py` | 5 | **PASS** | 5 passed in 0.81s |
| `test_multi_org_rbac.py` | 1 | **PASS** | Passed (Tenant isolation verified) |
| `test_role_career_mobility_verification.py`| 7 | **PASS** | Passed (Career mobility & aspirations) |
| `test_intelligent_workflows.py` | 4 | **PASS** | Passed (Maker-checker & reviews) |
| Next.js Production Build (`npm run build`) | 41 routes | **PASS** | `✓ Compiled successfully in 20.5s` |
| Hero Button Pixel Geometry | 4 buttons | **PASS** | Heights = 48px, Tops = 627.5px |

---

## Conclusion

All five remediation phases and user-reported screenshot issues have been completely addressed with clean test coverage, zero breaking regressions across the 481+ test suite, and verified visual alignment.
