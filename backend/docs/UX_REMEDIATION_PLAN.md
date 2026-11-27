# Role Skill Framework (RSF) — UX Remediation Plan

**Date:** November 2026  
**Auditor & Implementation Team:** Product Architecture & Full-Stack Engineering  
**Scope:** Execution roadmap for UX remediation across M01–M18, prioritizing task completion, calculation accuracy, and design system fidelity.

---

## 1. Remediation Guiding Principles & Commitments

 1. **Strict Design System Adherence:** Work entirely within the existing Next.js 15 / React 19 architecture and warm neutral / muted gold design system (`#E6BE8A`, `#D4A76C`, `#302925`, Slate/Zinc neutrals).
2. **One Primary Task Per View:** Guarantee every page presents an unmistakable primary action and eliminates competing calls to action.
3. **Data Integrity & Governance:** Preserve PostgreSQL data schemas, immutable Pixel ID tracking, L1–L5 proficiency standards, active approved mapping isolation, and `n >= 5` aggregation privacy rules.
4. **Zero Guesswork / Real Calculations:** All progress bars, readiness percentages, and skill gaps derive directly from verified backend endpoints and database records.

---

## 2. Phase-by-Phase Remediation Roadmap

```
┌────────────────────────────────────────────────────────────────────────┐
│                      UX REMEDIATION EXECUTION PHASES                   │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 1: Core Calculations & Employee Cockpit                          │
│ • Fix independent 10-point scale progression per skill                 │
│ • Eliminate combined proficiency averaging                             │
│ • Add Career Aspirations bar with employee-controlled sharing          │
│ • Implement Request Rating, Request Meeting, and IJP integration       │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 2: Platform Administration & Organization Diagnostics           │
│ • Multi-tier approval filter tabs (Pending, Approved, Rejected)        │
│ • Real-time domain search and filtering                                │
│ • Organization cards with analyzer/Pixel ID mappings                   │
│ • Organization issue reporting and resolution tracking table           │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 3: Role Discovery & Explorer Simplification                     │
│ • Progressive disclosure on homepage (Advanced Parameters drawer)      │
│ • Reduce hero visual clutter by 65%                                    │
│ • Add status filter and Role Resolution Queue banner to /roles         │
│ • Unified Career Mobility tabs (/mobility)                             │
├────────────────────────────────────────────────────────────────────────┤
│ PHASE 4: Verification, Test Suites & Demo Readiness                    │
│ • Next.js production build validation (41/41 routes static/dynamic)    │
│ • Backend pytest integration suite verification                        │
│ • Document user journeys, component audits, and UAT matrices           │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Detailed Phase Deliverables & Status

### Phase 1: Core Calculations & Employee Cockpit (`/me`)
- **Status:** `COMPLETED`
- **Actions Implemented:**
  1. Updated `backend/app/routers/me_skills.py` and `backend/app/models.py` with `EmployeeSkillProgress`, `EmployeeMeetingRequest`, and `OrganisationIssue`.
  2. Implemented independent 10-point progress tracking: updating Java progress updates Java only; Python and SQL remain untouched.
  3. Added KPI summary metrics: `Skills Met`, `Skills in Progression`, `Skills Needing Improvement`, and `Daily Streak`.
  4. Added Career Aspirations bar with toggle: "Default employee control sharing with manager and HR".
  5. Implemented interactive "+1 Pt" progression button, "Request Rating" modal, "Request Meeting" modal, and IJP internal applications.

### Phase 2: Platform Administration & Diagnostics (`/admin`)
- **Status:** `COMPLETED`
- **Actions Implemented:**
  1. Built tabbed approval review interface (`All`, `Pending`, `Approved`, `Changes Requested`, `Rejected`).
  2. Added real-time Domain Search input filtering domains and role frameworks as the administrator types.
  3. Added System Health telemetry status card connecting to real-time service health.
  4. Added Organization Cards displaying active Pixel ID prefixes and analyzer bindings.
  5. Created Organization Issue Reporting form and interactive Issue Resolution Tracking table with status update actions.

### Phase 3: Role Discovery & Explorer Simplification (`/`, `/roles`)
- **Status:** `COMPLETED`
- **Actions Implemented:**
  1. On `/`, removed redundant `tax-role` selection and wrapped context parameters inside `<details>` progressive disclosure.
  2. Relocated market-only observation filters (`start_date`, `end_date`, geography, skill trends) to `/market` (Market Intelligence) with a direct link, ensuring role generator parameters strictly govern framework generation.
  3. Consolidated Domain and Industry context into a clean 2-column selector with dynamic option fetching from `taxonomyDomains` and `filtersQuery.data?.industries`.
  4. Preserved technology stack pills with domain fallback for fine-grained competency tailoring.
  5. Elevated the primary search experience: Job Role input + suggestions + Fresher/Experienced toggle + "Generate Framework" CTA.
  6. On `/roles`, added status filtering (`All`, `Published`, `Draft`) and a direct banner callout to the Role Resolution Queue (`/roles/queue`).
  7. Linked `/moves` and `/career` into the unified `/mobility` hub.

### Phase 4: Verification & Automated Testing
- **Status:** `COMPLETED`
- **Actions Implemented:**
  1. Authored Alembic database migration `0030_emp_progress_org_issues` and upgraded dev and test PostgreSQL instances to head.
  2. Full Next.js production build (`npm run build`): All 41 routes compiled successfully with 0 errors.
  3. Strict TypeScript typecheck (`tsc --noEmit`): 0 errors across entire frontend codebase.
  4. Executed comprehensive backend test suites including `test_post_remediation_db_and_lifecycle.py` verifying independent progression, rollback on duplicate key constraint violations, issue tracking, and multi-tenant isolation.
  5. Reframed IJP under PRD Module 12 as Career Mobility Opportunities with human approval governance notice (automated transfer decisions explicitly out-of-scope).
  6. Generated and maintained complete documentation package in `docs/`.

