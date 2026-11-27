# Complete Demonstration Runbook

**Project:** Role Skill Framework (RSF)  
**Target Quality:** 10/10 Executive & Operational Demo  
**Date:** November 24, 2026  

---

## 1. Demo Architecture & Prerequisites

- **Frontend URL:** `http://localhost:3000`
- **Backend API:** `http://localhost:8000/api/v1`
- **Database:** PostgreSQL (`roleskillmap`)
- **Key Demo Accounts:**
  - `superadmin@finedge.demo` (Super / Platform Admin)
  - `admin@finedge.demo` (HR Admin / Org Admin)
  - `manager@finedge.demo` (Manager)
  - `daniel@acme-demo.rsf.local` (Department Head)
  - `priya@acme-demo.rsf.local` (Experienced Employee)
  - `fresher@finedge.demo` (Fresher Journey)
  - `analyst@finedge.demo` (Workforce Analyst)

---

## 2. Step-by-Step Screen Walkthrough

### Screen 1: Welcome Hub & Personalized Greetings (`/welcome`)
- **WHY:** Centralized command center tailored to the authenticated persona.
- **WHAT:** Displays dynamic time-of-day greetings, contextual KPIs (Headcount, Framework Compliance, Critical Gaps, Active Assessments), and persona-specific action cards.
- **WHO:** All 9 personas.
- **HOW:** `useWelcomeMetrics.ts` aggregates live PostgreSQL records without hardcoded constants.
- **PROVE:** Greeting updates based on local time and role; KPIs reflect live database counts.

### Screen 2: Role Explorer & Directory (`/roles`)
- **WHY:** Canonical search directory for approved organization roles.
- **WHAT:** Filter by department, keyword search, active skill counts, and direct links to role frameworks.
- **WHO:** Freshers, Employees, Managers, HR Admins.
- **HOW:** Connected to `GET /api/v1/org/roles`.
- **PROVE:** Search for ".NET Developer", "Internal Auditor", or "BI Analyst" to display approved roles or click "AI Draft Profile" to synthesize drafts.

### Screen 3: Role Architecture & Organization Portal (`/org`)
- **WHY:** Define organizational hierarchy, manage role levels, and govern career pathways.
- **WHAT:** 4 tabs: Organisations, Role Architecture Directory, Departments, and Career Levels. Free of employee-specific target actions.
- **WHO:** Org Admins, HR Admins.
- **HOW:** Manages `companies`, `departments`, `career_levels`, and `career_paths`.
- **PROVE:** Click a role to view detailed skill mappings and archived competencies.

### Screen 4: Framework Generator (`/frameworks/[pixelId]`)
- **WHY:** Author and review comprehensive 5-level skill matrices.
- **WHAT:** Displays skill definition, category, required level (L1–L5), behavioral descriptors, and assessment criteria. Allows draft editing and version publishing.
- **WHO:** HR Admins, Subject Matter Experts.
- **HOW:** Backed by `role_skill_mappings` and `skills`.
- **PROVE:** Edit required proficiency, review the draft diff panel, and publish a new framework version.

### Screen 5: Employee Professional DNA (`/me`)
- **WHY:** Transparent record of an employee's verified and declared skills.
- **WHAT:** Displays verified skills (with assessment/manager provenance), self-declared skills, and identified skill gaps against current job role.
- **WHO:** Employees, Managers.
- **HOW:** Queries `GET /api/v1/me/skills/summary`.
- **PROVE:** View proficiency badges; schedule development meetings with managers.

### Screen 6: Career Navigator & Mobility Engine (`/mobility`)
- **WHY:** Strategic talent progression and mobility matching.
- **WHAT:** 5 tabs:
  1. **My Career Options:** Primary & Secondary target comparison, skill overlap %, and readiness bands.
  2. **Path Comparator:** Direct role-to-role gap comparison and move difficulty classification.
  3. **Internal Vacancies (IGPT):** Open internal requisitions, skill-match readiness scores, and internal application execution.
  4. **Team Mobility:** Manager review of direct report aspirations.
  5. **Governance Queue:** Formal career move approvals.
- **HOW:** Computes `calculate_employee_readiness` based on verified proficiencies.
- **PROVE:** Explain the 9.1% (Defined Path) vs 33.3% (No Defined Path) independence; submit an internal vacancy application.

### Screen 7: Internal Job Postings (IGPT) (`/mobility` -> Tab 3)
- **WHY:** Ingest internal requisitions via HR Excel or recruitment ATS.
- **WHAT:** Download template, upload spreadsheet with validation/duplicate preview, confirm publishing. Employees compare skills and apply.
- **WHO:** HR Admins (ingestion), Employees (application).
- **HOW:** Backed by `internal_job_postings` and `internal_job_applications`.
- **PROVE:** Upload `Internal_Job_Postings_Template.csv`, observe duplicate detection, view published vacancy, and apply as an employee.

### Screen 8: Skill Assessment Center (`/assessments`)
- **WHY:** Objective, verified proficiency benchmarking.
- **WHAT:** Level-bounded MCQ assessments with passing criteria (80%), attempt persistence, and verified skill updates.
- **WHO:** Employees, Expert Evaluators.
- **HOW:** Deterministic scoring engine in `assessment_engine.py`.
- **PROVE:** Complete an assessment; verify that score updates database without granting unearned expert proficiency.

### Screen 9: Development Plans (`/learning/tasks`)
- **WHY:** Personalized growth roadmaps derived from actual skill gaps.
- **WHAT:** Actionable learning tasks with statuses (Scheduled, In Progress, Completed), duration logging, and learning notes.
- **WHO:** Employees, Managers.
- **HOW:** Backed by `learning_tasks`.
- **PROVE:** Complete a learning task; observe learning velocity increment without false skill level inflation.

### Screen 10: Universal Header & Notifications (`Header.tsx`)
- **WHY:** Real-time visibility into governance reviews, job alerts, and assessment results.
- **WHAT:** Universal Bell icon with unread badge, popover drawer, and mark-as-read controls.
- **WHO:** All personas.
- **HOW:** Real-time polling against `GET /api/v1/notifications`.
- **PROVE:** Click notification bell to view alerts and navigate directly to target action URLs.

