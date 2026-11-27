# Role Skill Framework (RSF) — Complete Component & UX Audit

**Date:** November 2026  
**Auditor:** Product Architecture, Full-Stack Engineering, & QA Team  
**Scope:** Complete component inventory covering all 41 routes, 18 modules (M01–M18), user roles, interactive controls, and states.

---

## 1. Executive Summary & Inventory Overview

The Role Skill Framework (RSF) platform encompasses 41 frontend application routes and 18 core functional modules. This audit evaluates each component against actual end-user requirements, task completeness, usability heuristics, and database integrity.

### Evaluated Dimensions
1. **WHY**: Strategic purpose and business requirement justification.
2. **WHAT**: The specific user task performed.
3. **HOW**: Interaction pattern, triggers, and progressive disclosures.
4. **VALUE**: Measurable utility delivered to the role persona.
5. **PLACEMENT**: Architectural positioning in the user hierarchy and viewport.
6. **VALIDATION**: Backend API and PostgreSQL verification methods.
7. **USABILITY / DUPLICATION**: Identified friction, redundancy, or dead-ends.
8. **ACTION**: `KEEP` | `IMPROVE` | `MERGE` | `MOVE` | `REMOVE` | `IMPLEMENT`.

---

## 2. Component Inventory Matrix (M01 – M18)

### M01: Organization Setup & Multi-Tenant Management

#### Component: Organization Directory & Setup Drawer
- **File Path:** `frontend/src/app/org/page.tsx`, `frontend/src/app/org/manage/page.tsx`
- **Module & Page:** M01 — Organization (`/org`, `/org/manage`)
- **Intended Role:** Super Admin, Platform Admin, Org Admin
- **WHY:** Enables creation, structure configuration, department hierarchy, and job families per tenant.
- **WHAT:** Sets up company metadata, child departments, career levels (L1–L6), and links analyzer machines.
- **HOW:** Form input with parent department selectors, CSV bulk department upload, and career band tables.
- **VALUE:** Establishes the organizational foundation required before roles and employees can be linked.
- **PLACEMENT:** `/org` tabs (Departments, Career Levels, People).
- **VALIDATION:** `POST /api/v1/organisations/setup`, PostgreSQL `organisations`, `departments`, `career_levels`.
- **Usability / Duplication:** Previously lacked inline organization issue reporting and Pixel ID machine association.
- **Action:** `IMPROVE` — Completed. Integrated issue tracking and analyzer mappings into Admin Portal.

---

### M02: Role Explorer & Smart Search

#### Component: Role Discovery & Parameter Configuration
- **File Path:** `frontend/src/app/page.tsx`
- **Module & Page:** M02 — Role Generator & Landing (`/`)
- **Intended Role:** Fresher, Experienced Employee, HR Admin, Department Head
- **WHY:** Provides instant discovery of industry roles across 18 domains with live keyword search and synonyms.
- **WHAT:** Allows searching canonical roles, resolving industry acronyms (e.g., CFO, SDE, PM), selecting domain & industry context, and configuring tech stacks for framework generation.
- **HOW:** Single text input with 250ms debouncing, datalist suggestions, quick-fill chips, and marquee pill triggers. Advanced context parameters (Domain, Industry, Technology Stacks) are organized inside a clean collapsible `<details>` disclosure.
- **VALUE:** Eliminates guessing role nomenclature; resolves ambiguous titles in 1 click; ensures relevant skills without visual overload.
- **PLACEMENT:** Hero section and primary configuration card of the homepage.
- **VALIDATION:** `GET /api/v1/roles/suggestions`, `POST /api/v1/frameworks/generate`.
- **Usability / Duplication:** Redundant `tax-role` dropdown was removed to eliminate duplicate role selection. Observation window dates (`start_date`, `end_date`), geography inputs, and skill trend filters were relocated to Market Intelligence (`/market`) because observation windows do not alter core role competency definitions.
- **Action:** `IMPROVE` — Completed. Streamlined parameters, removed redundant selectors, and relocated market-only filters.

#### Component: Enterprise Job Roles Catalog
- **File Path:** `frontend/src/app/roles/page.tsx`
- **Module & Page:** M02 — Job Roles Directory (`/roles`)
- **Intended Role:** HR Admin, Department Head, Recruiter
- **WHY:** Central repository of all defined, draft, and published enterprise roles with skill counts.
- **WHAT:** Search, filter by department/status, draft new roles, extract from pasted JD text, or generate via AI.
- **HOW:** Grid cards with status badges (Published/Draft), department dropdown, AI draft modal, and JD extractor modal.
- **VALUE:** Provides immediate visibility into role readiness, review dates, and skill mapping density.
- **PLACEMENT:** `/roles`, linked from primary sidebar navigation.
- **VALIDATION:** `GET /api/v1/roles`, `POST /api/v1/roles`.
- **Usability / Duplication:** Lacked clear banner link to the Unresolved Roles Queue (`/roles/queue`).
- **Action:** `IMPROVE` — Completed. Added status filters and Role Resolution Queue direct callout banner.

---

### M03: Skill Library & Taxonomy Management

#### Component: Skill Library Directory & Import Engine
- **File Path:** `frontend/src/app/skills/page.tsx`, `frontend/src/app/library/page.tsx`
- **Module & Page:** M03 — Skill Library (`/skills`, `/library`)
- **Intended Role:** Platform Admin, HR Admin, Expert / Curator
- **WHY:** Standardized repository of enterprise and market skills with categories and behavioral rubrics.
- **WHAT:** Browsing verified skills, filtering by category, bulk CSV/JSON skill import, and submitting new taxonomy skills.
- **HOW:** Searchable data table with category filters, proficiency level definitions (L1–L5), and import modal.
- **VALUE:** Prevents skill proliferation, enforces standardized naming, and provides rubrics for assessment.
- **PLACEMENT:** `/skills`, accessible to HR and Admins.
- **VALIDATION:** `GET /api/v1/skills`, `POST /api/v1/skills`, `POST /api/v1/taxonomy/skills/bulk`.
- **Usability / Duplication:** Overlap between `/skills` and `/library`.
- **Action:** `MERGE` — Consolidate global library views into `/skills` with tabbed library approvals.

---

### M04: Role-Skill Mapping & Immutable Pixel ID

#### Component: Role Skill Mapping Workspace
- **File Path:** `frontend/src/app/roles/[id]/page.tsx`
- **Module & Page:** M04 — Role Detail & Skill Mappings (`/roles/[id]`)
- **Intended Role:** Department Head, HR Admin
- **WHY:** Maps specific skills and required proficiency levels (L1–L5) to a job role, assigning immutable Pixel IDs.
- **WHAT:** Add/edit required skills, select requirement type (Mandatory, Preferred, Optional), and assign target levels.
- **HOW:** Searchable skill autocomplete, proficiency slider/selector (1–5), and draft change submission.
- **VALUE:** Establishes the authoritative benchmark against which employee proficiency and gaps are measured.
- **PLACEMENT:** Detail view under `/roles/[id]`.
- **VALIDATION:** `PUT /api/v1/organisations/roles/{role_id}`, PostgreSQL `role_skill_mappings` with unique `pixel_id`.
- **Usability / Duplication:** UI must enforce that unapproved draft mappings do not overwrite active Pixel IDs.
- **Action:** `KEEP` — High integrity governance maintained.

---

### M05: Proficiency Management & Rubrics

#### Component: L1–L5 Proficiency Level Definitions
- **File Path:** `frontend/src/app/proficiency/page.tsx`
- **Module & Page:** M05 — Proficiency Framework (`/proficiency`)
- **Intended Role:** HR Admin, Manager, Expert Reviewer, Employee
- **WHY:** Standardizes definitions of Beginner (L1), Novice (L2), Intermediate (L3), Advanced (L4), and Expert (L5).
- **WHAT:** Explains operational criteria, autonomy expectations, and behavioral rubrics for each level.
- **HOW:** Tabbed card view by domain and competency level with example observable behaviors.
- **VALUE:** Eliminates subjective scoring during employee self-assessments and manager reviews.
- **PLACEMENT:** Dedicated reference page accessible from navigation and assessment modals.
- **VALIDATION:** `GET /api/v1/taxonomy/seniority-levels`.
- **Usability / Duplication:** Clear and self-contained.
- **Action:** `KEEP`.

---

### M06: Governance, Workflow & Approvals

#### Component: Role & Framework Approval Dashboard
- **File Path:** `frontend/src/app/approvals/page.tsx`, `frontend/src/app/library/approvals/page.tsx`
- **Module & Page:** M06 — Approvals (`/approvals`)
- **Intended Role:** HR Admin, Platform / Government Admin
- **WHY:** Enforces two-tier approval: Department Heads draft -> HR approves; Global taxonomy changes -> Platform Admin approves.
- **WHAT:** Review diffs of proposed role/skill changes, approve, request changes, or reject with reason notes.
- **HOW:** Status tab filters (All, Pending, Approved, Changes Requested, Rejected) with side-by-side diff drawers.
- **VALUE:** Prevents unauthorized tampering with production role benchmarks and ensures audit traceability.
- **PLACEMENT:** Dedicated `/approvals` dashboard and integrated in Admin Portal (`/admin`).
- **VALIDATION:** `GET /api/v1/admin/approvals`, `POST /api/v1/admin/approvals/{id}/action`.
- **Usability / Duplication:** Approvals were previously split across multiple pages without consistent status tabs.
- **Action:** `IMPROVE` — Completed. Status filter tabs and approval actions consolidated.

---

### M07: Employee Profile, Progression & Dashboard

#### Component: Employee Skill Assessment & Progression Dashboard
- **File Path:** `frontend/src/app/me/page.tsx`
- **Module & Page:** M07 — Employee Hub (`/me`)
- **Intended Role:** Fresher, Experienced Employee
- **WHY:** Primary landing page for employees to view current proficiency, progression, targets, and career mobility.
- **WHAT:** Displays Skills Met (e.g., 8/12), Skills In Progression (0-10 point scale), Learning Streaks, Career Aspirations toggle, and IJP.
- **HOW:** Interactive 10-point progress bar with "+1 Pt / Complete Task", Request Rating modal, Request Meeting modal, and IJP apply.
- **VALUE:** Gives employees clear visibility and ownership over skill progression without confusing combined averages.
- **PLACEMENT:** Direct post-login landing route for `role === "employee"`.
- **VALIDATION:** `GET /api/v1/me/skills`, `POST /api/v1/me/skills/{id}/progress`, `POST /api/v1/me/meeting-requests`.
- **Usability / Duplication:** Fixed combined proficiency averaging bug; replaced with independent 10-point scale.
- **Action:** `IMPROVE` — Completed.

---

### M08: Skill Assessment & Validation

#### Component: Multi-Stage Assessment Engine
- **File Path:** `frontend/src/app/assessments/page.tsx`, `frontend/src/app/learning/validation/page.tsx`
- **Module & Page:** M08 — Assessments & Validation (`/assessments`)
- **Intended Role:** Employee, Manager, Expert Reviewer
- **WHY:** Captures employee self-ratings (1–5) and validates them through manager reviews or objective evidence.
- **WHAT:** Employees submit self-ratings with evidence links; managers review, calibrate, and record validated levels.
- **HOW:** Step-by-step assessment wizard with rubric tooltips, artifact upload, and manager calibration sliders.
- **VALUE:** Separates unverified self-ratings from validated proficiency, preserving audit integrity.
- **PLACEMENT:** `/assessments` for employee self-evaluations; `/manager` for pending team evaluations.
- **VALIDATION:** `POST /api/v1/assessments/submit`, `POST /api/v1/assessments/{id}/validate`.
- **Usability / Duplication:** UI clearly badges "Self-Rated" vs "Manager-Validated".
- **Action:** `KEEP`.

---

### M09: Evidence Collection & Market Intelligence

#### Component: Real-Time Market Intelligence & Sources
- **File Path:** `frontend/src/app/market/page.tsx`, `frontend/src/app/sources/page.tsx`, `frontend/src/app/data/growth/page.tsx`
- **Module & Page:** M09 — Market Data & Evidence Sources (`/market`, `/sources`)
- **Intended Role:** HR Admin, Workforce Analyst, Super Admin
- **WHY:** Anchors skill requirements to real-world job posting evidence, preventing synthetic guesswork.
- **WHAT:** Displays live market demand trends, emerging skills, declining skills, and ingested data sources.
- **HOW:** Interactive line charts, frequency distributions, data source health cards, and ingestion triggers.
- **VALUE:** Ensures role frameworks reflect verified market realities rather than static assumptions.
- **PLACEMENT:** Dedicated `/market` route with evidence drill-downs.
- **VALIDATION:** `GET /api/v1/market/intel`, `GET /api/v1/market/sources`.
- **Usability / Duplication:** Multiple overlapping sub-routes (`/market-data`, `/market`, `/sources`).
- **Action:** `MERGE` — Unified under `/market` with tabbed "Market Insights" and "Data Ingestion Sources".

---

### M10: Skill Gap Analysis & Visualization

#### Component: Role-to-Employee Skill Gap Matrix
- **File Path:** `frontend/src/app/org/gaps/[employeeId]/[roleId]/page.tsx`, `frontend/src/app/me/page.tsx`
- **Module & Page:** M10 — Skill Gap Analysis
- **Intended Role:** Employee, Manager, HR Admin
- **WHY:** Computes exact delta between an employee's validated proficiency and a target role's required levels.
- **WHAT:** Visualizes positive gaps (skills exceeded), met skills (delta 0), and negative gaps (points to close).
- **HOW:** Color-coded comparison bars (Green: Met, Amber: 1-2 points gap, Red: 3+ points gap) and gap summary cards.
- **VALUE:** Pinpoints exactly which skills require upskilling and directly feeds personalized learning roadmaps.
- **PLACEMENT:** Detailed modal and dedicated page under `/org/gaps/...`, summary card on `/me`.
- **VALIDATION:** `GET /api/v1/competencies/gaps/{employee_id}/{target_role_id}`.
- **Usability / Duplication:** Clean and mathematically precise (Required Level - Validated Level).
- **Action:** `KEEP`.

---

### M11: Learning Roadmaps, Tasks & Streaks

#### Component: Personalized Learning Tasks & Daily Streak Tracker
- **File Path:** `frontend/src/app/learning/tasks/page.tsx`, `frontend/src/app/me/page.tsx`
- **Module & Page:** M11 — Learning & Streaks
- **Intended Role:** Fresher, Experienced Employee
- **WHY:** Translates skill gaps into concrete, daily actionable learning items to drive sustained habit formation.
- **WHAT:** Daily task checklist, time commitment tracking, streak counters (e.g., 5-day streak), and task completion.
- **HOW:** Checkbox interactions with instant streak celebration animations and progression point increments (+1 Pt).
- **VALUE:** Gamifies professional development and maintains employee engagement.
- **PLACEMENT:** Inline on `/me` dashboard and full view on `/learning/tasks`.
- **VALIDATION:** `POST /api/v1/me/skills/{id}/progress`, `GET /api/v1/learning/streaks`.
- **Usability / Duplication:** Integrated directly into the primary employee dashboard.
- **Action:** `KEEP`.

---

### M12: Career Mobility & Path Comparator

#### Component: Career Mobility Hub & Nearest Move Planner
- **File Path:** `frontend/src/app/mobility/page.tsx`, `frontend/src/app/moves/page.tsx`, `frontend/src/app/career/page.tsx`
- **Module & Page:** M12 — Career Mobility (`/mobility`, `/moves`, `/career`)
- **Intended Role:** Employee, Manager, HR Admin
- **WHY:** Empowers employees to explore lateral, vertical, and cross-functional career transitions based on skill overlap.
- **WHAT:** Displays 7 Nearest Moves, readiness scores (%), skill difficulty (Low/Medium/High), and internal job postings.
- **HOW:** Role comparator selector with dual dropdowns, skill delta tables, and "Apply via IJP" button.
- **VALUE:** Boosts internal talent retention, reduces external hiring costs, and provides transparent promotion paths.
- **PLACEMENT:** `/mobility` as primary hub; `/moves` as lightweight quick comparison tool.
- **VALIDATION:** `GET /api/v1/career-mobility/compare`, `GET /api/v1/career-mobility/readiness/{emp}/{role}`.
- **Usability / Duplication:** Consolidated navigation tabs across Options, Comparator, Team Mobility, and Governance.
- **Action:** `IMPROVE` — Completed. Seamless cross-links and sub-navigation verified.

---

### M13: Workforce Intelligence Dashboard

#### Component: Executive Workforce Analytics & Heatmap
- **File Path:** `frontend/src/app/intelligence/page.tsx`
- **Module & Page:** M13 — Workforce Intelligence (`/intelligence`)
- **Intended Role:** HR Admin, Executive, Workforce Analyst
- **WHY:** Delivers aggregate intelligence on enterprise skill distribution, bench strength, and capability vulnerabilities.
- **WHAT:** Department capability heatmaps, high-risk single-point-of-failure skills, and succession readiness pipelines.
- **HOW:** Interactive heatmaps, department filter dropdowns, and drill-down risk summaries. (Enforces n >= 5 privacy rule).
- **VALUE:** Enables data-driven organizational talent decisions and strategic workforce planning.
- **PLACEMENT:** `/intelligence`, restricted to HR Admin and Executive personas.
- **VALIDATION:** `GET /api/v1/intelligence/workforce-summary`, `GET /api/v1/intelligence/skill-heatmap`.
- **Usability / Duplication:** Strictly respects n >= 5 privacy threshold for small departments.
- **Action:** `KEEP`.

---

### M14: Multi-Tenant RBAC & Authentication

#### Component: Role-Based Authentication & Landing Redirector
- **File Path:** `frontend/src/app/login/page.tsx`, `frontend/src/middleware.ts`, `frontend/src/lib/auth-context.tsx`
- **Module & Page:** M14 — Authentication & Access Control
- **Intended Role:** All Personas (Super Admin, HR Admin, Manager, Employee, Expert)
- **WHY:** Authenticates users and enforces strict role-based separation of data and landing experiences.
- **WHAT:** Credentials login, demo persona quick-switcher, JWT session persistence, and automatic role redirection.
- **HOW:** Form input with quick role selector buttons (Platform Admin, HR Admin, Employee, Manager) for demo speed.
- **VALUE:** Guarantees employees land directly on `/me` without ever being exposed to administrative or debug routes.
- **PLACEMENT:** `/login`, root middleware redirector.
- **VALIDATION:** `POST /api/v1/auth/token`, `GET /api/v1/auth/me`.
- **Usability / Duplication:** Role-specific landing paths verified:
  - Employee -> `/me`
  - Manager -> `/manager`
  - HR Admin -> `/roles` or `/approvals`
  - Platform/Super Admin -> `/admin`
  - Org Admin -> `/org/manage`
- **Action:** `KEEP` — Flawless role routing.

---

### M15: Platform Admin, Telemetry & Health

#### Component: Platform Admin Portal & Organization Diagnostics
- **File Path:** `frontend/src/app/admin/page.tsx`, `frontend/src/app/admin/health/page.tsx`
- **Module & Page:** M15 — Admin Portal (`/admin`, `/admin/health`)
- **Intended Role:** Platform Admin, Super Admin
- **WHY:** Platform oversight, government approvals, domain creation, telemetry health, and tenant issue tracking.
- **WHAT:** Approval queues with status filters, real-time domain search, system health metrics, and tenant issue resolution.
- **HOW:** Tabbed approval tables, search filters, issue creation form, and issue status toggles (Open, In Review, Resolved).
- **VALUE:** Provides platform administrators complete operational governance without technical jargon.
- **PLACEMENT:** `/admin` as top-level dashboard for authorized platform operators.
- **VALIDATION:** `GET /api/v1/admin/health`, `GET /api/v1/admin/approvals`, `GET /api/v1/admin/issues`.
- **Usability / Duplication:** Fully remediated with organization cards, domain search, and issue resolution tracking.
- **Action:** `IMPROVE` — Completed.

---

### M16: Abbreviation & Disambiguation Resolution

#### Component: Role Resolution Queue & Disambiguation Selector
- **File Path:** `frontend/src/app/roles/queue/page.tsx`, `frontend/src/app/page.tsx`
- **Module & Page:** M16 — Role Disambiguation
- **Intended Role:** HR Admin, Employee, Taxonomist
- **WHY:** Handles non-standard employee job titles and ambiguous acronyms (e.g., "PM" = Project vs Product vs Program Manager).
- **WHAT:** Presents multi-candidate resolution cards with domain/seniority hints for instant one-click confirmation.
- **HOW:** Clarification modal on home search; dedicated queue table with manual mapping tools on `/roles/queue`.
- **VALUE:** Prevents employee onboarding blocks caused by mismatched job titles.
- **PLACEMENT:** Integrated in role search on `/` and `/roles/queue`.
- **VALIDATION:** `GET /api/v1/roles/resolve`, `POST /api/v1/taxonomy/role-aliases`.
- **Usability / Duplication:** Disambiguation hints clearly displayed with canonical badges.
- **Action:** `KEEP`.

---

### M17: Strategic Workforce Planning

#### Component: Headcount, Exit & Capability Modeling
- **File Path:** `frontend/src/app/planning/page.tsx`, `frontend/src/app/planning/[id]/page.tsx`
- **Module & Page:** M17 — Workforce Planning (`/planning`)
- **Intended Role:** HR Admin, Department Head, Executive
- **WHY:** Models future skill demand, retirement/exit attrition, planned hiring, and reskilling requirements over 1–3 year horizons.
- **WHAT:** Scenario builder for growth, hiring, and attrition with impact projections on critical skill gaps.
- **HOW:** Interactive sliders for headcount growth %, target completion dates, and gap closure simulations.
- **VALUE:** Prevents sudden capability shortages by identifying hiring and reskilling requirements months in advance.
- **PLACEMENT:** `/planning`, accessible to HR and Department Heads.
- **VALIDATION:** `GET /api/v1/planning/plans`, `POST /api/v1/planning/plans`.
- **Usability / Duplication:** Dedicated plan detail view (`/planning/[id]`) supports multi-role scenario modeling.
- **Action:** `KEEP`.

---

### M18: Role & Skill Framework Evolution

#### Component: Continuous Framework Evolution Engine
- **File Path:** `frontend/src/app/evolution/page.tsx`
- **Module & Page:** M18 — Framework Evolution (`/evolution`)
- **Intended Role:** Platform Admin, HR Admin, Expert Reviewer
- **WHY:** Automatically detects emerging skills from new market postings and recommends framework updates.
- **WHAT:** Review market-detected skill shifts (e.g., AI Prompting, Cloud FinOps), inspect evidence, and draft framework updates.
- **HOW:** Evolution candidate cards with frequency metrics, confidence scores, and "Accept into Framework Draft" buttons.
- **VALUE:** Ensures enterprise frameworks never become stale without requiring manual research.
- **PLACEMENT:** `/evolution`, restricted to HR Admin and Platform Admins.
- **VALIDATION:** `GET /api/v1/evolution/candidates`, `POST /api/v1/evolution/candidates/{id}/adopt`.
- **Usability / Duplication:** Transparent confidence scores and evidence links ensure expert trust.
- **Action:** `KEEP`.

