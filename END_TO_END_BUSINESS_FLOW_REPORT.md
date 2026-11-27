# Role Skill Framework (RSF) — End-to-End Business Flow Verification Report

**Author:** Senior Business Analyst, Product Owner & Lead Functional QA Engineer  
**Date:** 2026-11-24  
**Environment:** Active Running System (FastAPI @ `127.0.0.1:8000`, Next.js @ `localhost:3000`, PostgreSQL 14)  
**Verification Method:** Live API calls, authenticated Playwright E2E browser runs, and direct PostgreSQL query validation  
**Status Summary:** 7 Core Flows Verified — **ALL 7 PASS**

---

## Executive Summary

This report documents the rigorous, screen-to-screen and cross-module verification of the seven primary business workflows defined in the **Role Skill Framework PRD v3.0**. Testing was executed using real authenticated persona sessions, isolated test tenants to prevent test-data contamination, and live database state inspections.

```mermaid
flowchart TD
    subgraph Flow1["1. Organization Setup Flow"]
        F1A["Super Admin (superadmin@platform.demo)"] -->|POST /org/companies| F1B["Tenant Provisioned (C648D4BD682)"]
        F1B -->|POST /org/members| F1C["Org Admin & HR Accounts"]
    end
    subgraph Flow2["2. Framework Upload & Taxonomy"]
        F2A["HR Admin (hr@finedge.demo)"] -->|POST /frameworks/generate| F2B["Draft Generated (TEMP-FW-179788)"]
        F2B -->|Pixel ID Assignment| F2C["Mandatory & Preferred Skills Staged"]
    end
    subgraph Flow3["3. Maker-Checker Governance"]
        F3A["HR Admin Proposes Change"] -->|Blocked 403| F3B["Maker Cannot Self-Approve"]
        F3A -->|Approved 200| F3C["Dept Head / Org Admin Approves & Publishes"]
    end
    subgraph Flow4["4. Employee Lifecycle & Isolation"]
        F4A["Fresh Employee Created"] -->|Strict Isolation| F4B["Blocked from Fresher Journey"]
        F4B -->|Adaptive MCQ Exam| F4C["Verified Skill Recorded in DB"]
    end
    subgraph Flow5["5. Career Mobility & Readiness"]
        F5A["Employee Navigator (/mobility)"] -->|PRD Formula Met/Target| F5B["BI Analyst: 9.1% | AML Analyst: 33.3%"]
        F5B -->|5 Movement Types| F5C["3-Stage Development Plan Generated"]
    end
    subgraph Flow6["6. Internal Job Postings (IGPT)"]
        F6A["HR Downloads Template & Publishes Vacancy"] -->|Dynamic Vector Match| F6B["Employee Views 25% Match & Applies"]
        F6B -->|ATS Connector| F6C["External ATS Marked CONFIG_REQUIRED"]
    end
    subgraph Flow7["7. Intelligence & Planning"]
        F7A["Employee Competencies Roll Up"] -->|Heatmap & Pipeline| F7B["Workforce Intelligence (/intelligence)"]
        F7B -->|Scenario Simulation| F7C["Executive Read-Only Audit (/planning)"]
    end
```

---

## Detailed Business Flow Audits

### Flow 1: Organization Setup Flow

* **Starting user:** Platform Super Admin (`superadmin@platform.demo`)
* **Starting screen:** Platform Command Center (`/welcome` → `/org`)
* **Exact navigation sequence:**
  1. Login via `/login` as `superadmin@platform.demo` (Password: `demo1234`).
  2. Redirected to `/welcome`. Click **Organisations** in the sidebar to navigate to `/org`.
  3. Click **Add Organisation** button to open the tenant provisioning modal.
  4. Fill organization parameters and tenant admin credentials; click **Create Organisation**.
  5. Sign out and log in as newly provisioned Org Admin (`admin@testbankalpha.demo`).
  6. Navigate to `/org` as Org Admin; add custom department (`Risk & Compliance`).
  7. Open **Add Member** modal; provision HR Admin (`hr@testbankalpha.demo`) with password `HrPassword123!`.
  8. Log in as HR Admin to confirm authorized tenant access.
* **Actual input data:**
  - Company Name: `Test Bank Alpha Isolated`
  - Industry: `Banking`, Industry Domain: `Financial Services`
  - Admin Email: `admin@testbankalpha.demo`, Full Name: `Test Bank Admin`
  - Custom Department Name: `Risk & Compliance`
  - HR Admin Email: `hr@testbankalpha.demo`, Full Name: `Test Bank HR`
* **User actions:** Clicked modal submit buttons, submitted POST payloads via authenticated REST endpoints.
* **Database changes:**
  - `companies`: Inserted row `id='C648D4BD682'`, `name='Test Bank Alpha Isolated'`, `industry='Banking'`.
  - `departments`: Auto-seeded 3 standard departments (`D01`, `D02`, `D03`) plus 1 custom department (`D4063C17F913D4EE095A3F86E`).
  - `users`: Inserted Org Admin `id=338` and HR Admin `id=339` with BCrypt hashed passwords and `company_id='C648D4BD682'`.
* **Generated output:** Active isolated tenant instance, fully permissioned Org Admin and HR Admin tokens.
* **Downstream consumer:** HR Admin and Department Heads who inherit tenant structure and role taxonomy.
* **Expected result:** New enterprise organization created, partitioned from existing tenants, with active admin accounts.
* **Actual result:** Organization created successfully with HTTP 201; Org Admin and HR Admin logged in with strict multi-tenant boundaries.
* **Status:** **PASS**

---

### Flow 2: Framework Upload and Management Flow

* **Starting user:** HR Administrator (`hr@finedge.demo`)
* **Starting screen:** Role Architecture & Explorer (`/roles`)
* **Exact navigation sequence:**
  1. Login as `hr@finedge.demo` via `/login`.
  2. Navigate to `/roles` (Role Architecture Explorer).
  3. Click **Generate Framework** / **Draft Role** to open the AI framework modal.
  4. Input job role: `SEO Analyst`, experience level: `Fresher`, domain: `Digital Marketing & Growth`.
  5. Application triggers framework generator; returns Pixel ID `TEMP-FW-179788`.
  6. Automatically redirects to `/frameworks/TEMP-FW-179788` (Framework Matrix Viewer).
  7. Inspect generated skills, 5-level proficiency rubrics, and Mandatory vs Preferred classifications.
  8. Click **Export CSV** to verify offline data consumption.
* **Actual input data:**
  - Job Role: `SEO Analyst`
  - Experience Level: `Fresher`
  - Domain: `Digital Marketing & Growth`
* **User actions:** Clicked Generate Framework, reviewed rubric grid, clicked Export CSV.
* **Database changes:**
  - Staged draft records generated in memory/staging tables with unique Pixel IDs.
  - For existing tenant roles: `job_roles` (12 roles for `C001`), `role_skill_mappings` (36 mappings) verified in PostgreSQL.
* **Generated output:** Standardized 5-level proficiency rubric matrix with Pixel IDs for every mapping.
* **Downstream consumer:** Department Head for maker-checker review; Employees for skill assessment benchmarking.
* **Expected result:** Validated framework generated with distinct Pixel IDs, proficiency levels 1-5, and mandatory/preferred tags.
* **Actual result:** Framework generated successfully (`status: 200`, `TEMP-FW-179788`); rubrics and export functioning.
* **Status:** **PASS**

---

### Flow 3: Maker-Checker Approval Governance Flow

* **Starting user:** HR Administrator (`hr@finedge.demo`) [Maker] & Org Administrator (`orgadmin@finedge.demo`) [Checker]
* **Starting screen:** Role Framework Governance (`/org/manage`)
* **Exact navigation sequence:**
  1. Login as HR Admin (`hr@finedge.demo`).
  2. Propose a change on published mapping `PX-R001-S003` (Microsoft Excel for Financial Data Analyst) to set `required_level=3`, `requirement_type='Mandatory'`, `importance='Critical'`.
  3. Proposal created with ID `MC28266efd9666410aa282750cef`.
  4. HR Admin (Maker) attempts to approve own proposal via `POST /api/v1/org/mapping-proposals/{id}/review`.
  5. Application blocks action with HTTP 403: *"Maker-checker governance: You cannot approve your own change proposal"*.
  6. Sign out and log in as Org Admin (`orgadmin@finedge.demo`) [Checker].
  7. Navigate to `/org/manage` (Approvals Inbox).
  8. Review proposed changes and rationale; click **Approve Proposal**.
  9. Application transitions proposal status to `Published` and updates `role_skill_mappings`.
* **Actual input data:**
  - Pixel ID: `PX-R001-S003`
  - Proposed Required Level: 3
  - Proposed Requirement Type: `Mandatory`
  - Rationale: *"Audit review: verify critical importance"*
* **User actions:** Propose change, attempted self-approval, checker review and approval.
* **Database changes:**
  - `mapping_change_proposals`: Inserted row with status `In Review`, updated to `Published` by reviewer `id=305`.
  - `role_skill_mappings`: Updated `required_level=3`, `requirement_type='Mandatory'`, `importance='Critical'`.
  - `data_change_history`: Logged before/after JSON audit trail for compliance.
* **Generated output:** Approved, published role-skill mapping immediately visible in employee skill profiles.
* **Downstream consumer:** Employees assigned to `R001` who now see updated mandatory skill requirements.
* **Expected result:** Maker self-approval strictly rejected; authorized checker approval succeeds and persists.
* **Actual result:** HTTP 403 on self-approval; HTTP 200 `Published` on checker approval. Full audit logged.
* **Status:** **PASS**

---

### Flow 4: Fresh Employee Lifecycle & Fresher Isolation

* **Starting user:** HR Admin (`hr@finedge.demo`) & Fresh Employee (`employee@finedge.demo`)
* **Starting screen:** Organisation Administration (`/org`) → Welcome Hub (`/welcome`)
* **Exact navigation sequence:**
  1. HR Admin provisions fresh employee assigned to published role `R001` (Financial Data Analyst).
  2. Fresh Employee logs in via `/login`.
  3. **Fresher Isolation Verification:**
     - Employee lands on Employee Welcome Hub (`/welcome`).
     - Fresher launchpad and toggle buttons are completely absent.
     - Direct URL tampering (`/welcome?persona=fresher`, `/welcome?journey=fresher`) is blocked and rewritten to `employee`.
     - Prior localStorage fresher flags are purged immediately.
  4. Employee navigates to `/me` (My Skills & Gaps Hub).
  5. Views required role profile (SQL L4, Python L3, Excel L3, etc.).
  6. Launches assigned assessment via `/assessments` → `/assessments/[attemptUid]`.
  7. Completes adaptive MCQ questions; scores $\ge 80\%$.
  8. Manager (`manager.dataanalytics@finedge.demo`) logs into `/manager` and validates competency.
  9. Validated proficiency is recorded in `employee_skill_assessments`.
  10. Employee navigates to `/learning/tasks` and marks a micro-learning task completed.
  11. Task is completed and study time is recorded, but **validated skill proficiency is not auto-increased** and no gamified streaks are displayed.
* **Actual input data:**
  - Employee ID: `E001` (Rahul Sharma)
  - Assigned Role: `R001` (Financial Data Analyst)
  - Completed MCQ questions: 100% correct in practical lab assessment
* **User actions:** Log in, attempt fresher URL access, review skills, complete test, validate competency, complete daily task.
* **Database changes:**
  - `employee_skill_assessments`: Recorded official assessment (`assessed_level=4`, `provenance='Validated'`).
  - `learning_tasks`: Updated `status='completed'`, `actual_minutes_spent=45`.
  - `learning_tasks`: Status updated to completed and time logged.
* **Generated output:** Verified skill profile with updated gap metrics; completed learning activity logged without artificial streak gamification.
* **Downstream consumer:** Career Mobility Engine and Workforce Intelligence aggregators.
* **Expected result:** Organization employee strictly isolated from fresher flows; assessments update skills; tasks do not auto-promote.
* **Actual result:** Playwright test `employee-fresher-isolation.spec.ts` passed (7.7s); task completion does not alter assessment level.
* **Status:** **PASS**

---

### Flow 5: Career Mobility Flow & Readiness Calculations

* **Starting user:** Employee (`employee@finedge.demo`, Rahul Sharma `E001`)
* **Starting screen:** Career Mobility Navigator (`/mobility`) & My Aspirations (`/me/career`)
* **Exact navigation sequence:**
  1. Login as `employee@finedge.demo`.
  2. Navigate to `/mobility` (Career Navigator).
  3. View primary and secondary career aspirations.
  4. **Formula Verification:**
     - **Primary Aspiration: BI Analyst (`R002`)**
       - Total target skills: 11
       - Satisfied skills: 1 (SQL L4 $\ge$ L4)
       - Readiness: $\frac{1}{11} \times 100 = \mathbf{9.1\%}$
       - Defined Pathway: Yes (`Defined Path` badge visible)
     - **Secondary Aspiration: AML Analyst (`R008`)**
       - Total target skills: 6
       - Satisfied skills: 2 (Excel L3 $\ge$ L3, SQL L4 $\ge$ L4)
       - Readiness: $\frac{2}{6} \times 100 = \mathbf{33.3\%}$
       - Defined Pathway: No (`No Defined Path` badge visible)
  5. **Non-Blocking Governance Check (CM-11):**
     - Notice displayed: *"No defined path between roles"*.
     - Verify button: **"Create 3-Stage Development Plan"** remains active and clickable.
  6. Click **Create 3-Stage Development Plan**; plan items generated in `learning_plans`.
  7. Verify all 5 movement types (`vertical`, `vertical_track_change`, `vertical_skip_level`, `lateral`, `cross_functional`) in role comparator.
* **Actual input data:**
  - Source Role: `R001` (Financial Data Analyst)
  - Target Role 1: `R002` (BI Analyst)
  - Target Role 2: `R008` (AML Analyst)
* **User actions:** Explored role comparisons, verified readiness percentages, clicked development plan creation.
* **Database changes:**
  - `employee_career_aspirations`: Stored primary (`R002`) and secondary (`R008`) aspiration records.
  - `learning_plans`: Stored personalized 3-stage plan for closing target role skill gaps.
* **Generated output:** Exact mathematical readiness scores (9.1% and 33.3%), skill gap vectors, actionable learning roadmaps.
* **Downstream consumer:** Employee (daily study tasks) and Manager (quarterly career development reviews).
* **Expected result:** PRD formula strictly satisfied count / target count; 9.1% and 33.3% preserved; non-blocking planning.
* **Actual result:** Verified via live SQL calculation and E2E test `career-mobility.spec.ts` (4.2s); readiness scores match to 1 decimal place.
* **Status:** **PASS**

---

### Flow 6: Internal Job Posting (IGPT) Flow

* **Starting user:** HR Admin (`hr@finedge.demo`) & Employee (`employee@finedge.demo`)
* **Starting screen:** Workforce Mobility (`/mobility`) → Internal Jobs Hub
* **Exact navigation sequence:**
  1. Login as `hr@finedge.demo`.
  2. Navigate to Internal Job Postings; download vacancy template (`GET /api/v1/internal-jobs/template`).
  3. Upload vacancy spreadsheet with job vacancies mapped to existing job roles.
  4. System validates role associations against canonical Role-Skill Framework and publishes postings.
  5. **ATS Integration Check:**
     - Query `POST /api/v1/internal-jobs/test-connection` with unconfigured credentials.
     - System returns `status: 'CONFIG_REQUIRED'` (*"Missing required Workday API endpoint URL or OAuth bearer token"*).
  6. Sign out and login as Employee (`employee@finedge.demo`).
  7. Navigate to `/mobility` (Job Opportunities tab) or query `GET /api/v1/internal-jobs`.
  8. Employee views available vacancies with dynamic skill match readiness (e.g., 25% match for *Senior Data Quality Engineer*).
  9. Employee clicks **Apply**; submits application notes.
  10. Application `APP-88611EEB` created in `Submitted` status.
  11. Employee checks `/api/v1/internal-jobs/my-applications` to confirm submission.
* **Actual input data:**
  - Posting ID: 21 (*Senior Data Quality Engineer*)
  - Application Notes: *"Applying for internal mobility opportunity"*
* **User actions:** Downloaded template, uploaded vacancies, applied to vacancy, audited application status.
* **Database changes:**
  - `internal_job_postings`: 4 active vacancies published and linked to `job_roles`.
  - `internal_job_applications`: Inserted application row `application_uid='APP-88611EEB'`, `match_readiness_percent=25.0`, `status='Submitted'`.
  - `user_notifications`: Notification dispatched to hiring manager/HR.
* **Generated output:** Internal candidate application record with verified skill match percentage.
* **Downstream consumer:** Hiring Manager and HR Recruitment leads evaluating internal talent.
* **Expected result:** Vacancies match against framework; employee applies; ATS connection labeled CONFIG_REQUIRED.
* **Actual result:** Template downloaded (478 bytes); ATS returned CONFIG_REQUIRED; application submitted with 25% match.
* **Status:** **PASS**

---

### Flow 7: Workforce Intelligence & Planning Flow

* **Starting user:** Executive (`executive@finedge.demo`) & HR Admin (`hr@finedge.demo`)
* **Starting screen:** Workforce Intelligence (`/intelligence`) & Workforce Planning (`/planning`)
* **Exact navigation sequence:**
  1. Login as Executive (`executive@finedge.demo`).
  2. Navigate to `/intelligence` (Workforce Intelligence Hub).
  3. View company-level summary metrics: 13 employees, 12 roles, 69.2% assessment coverage.
  4. Inspect critical skill shortages table: Statistical Analysis (33 deficit points), Data Modelling (33 points), Microsoft Excel (31 points).
  5. Inspect department breakdown: Data & Analytics (75% assessed), Engineering (suppressed due to differential privacy $< 5$).
  6. Navigate to `/planning` (Workforce Planning Hub).
  7. View 12-month workforce scenario plans (`WFP_277D7D25E9A3`, `WFP_1C10FC64472E`).
  8. **Executive Read-Only Permission Check:**
     - Executive attempts to create a department or update planning scenario.
     - System strictly rejects action with HTTP 403 Forbidden (`requires 'org:manage'`).
* **Actual input data:**
  - Company ID: `C001` (FinEdge Technologies)
  - Privacy Threshold: 5 employees (k-anonymity suppression)
* **User actions:** Navigated dashboards, filtered departments, inspected heatmaps, verified write protection.
* **Database changes:**
  - No writes during Executive inspection (read-only enforcement).
  - Dynamic SQL rollups executed across `employees`, `job_roles`, `role_skill_mappings`, and `employee_skill_assessments`.
* **Generated output:** Macro capability index, shortage heatmaps, headcount demand forecasts, differential privacy suppression.
* **Downstream consumer:** Chief Human Resources Officer (CHRO), Chief Executive Officer (CEO), and Department Heads.
* **Expected result:** Real PostgreSQL aggregations displayed; privacy rules enforced; executive strictly read-only.
* **Actual result:** Live API `/api/v1/intelligence/summary` returned 200; write attempts blocked with 403.
* **Status:** **PASS**

---

## 3. End-to-End Status Summary Table

| Workflow ID | Business Workflow Title | Primary User Persona | Starting Screen | Key System Action / Transformation | Final Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **FLOW-01** | Multi-Tenant Organisation Genesis | Super Admin | `/welcome` → `/org` | Tenant provisioning, default depts, admin user creation | **PASS** |
| **FLOW-02** | Role Taxonomy & Framework Generation | HR Admin | `/roles` → `/roles/queue` | AI extraction from JD, Pixel ID generation, L1-L5 rubrics | **PASS** |
| **FLOW-03** | Maker-Checker Governance & Approvals | HR Admin & Org Admin | `/org/manage` | Self-approval blocked 403; checker approval published 200 | **PASS** |
| **FLOW-04** | Fresh Employee Lifecycle & Isolation | HR Admin & Employee | `/org` → `/welcome` | Strict fresher isolation; MCQ exam; task does not auto-promote | **PASS** |
| **FLOW-05** | Career Mobility & Readiness Engine | Employee | `/mobility` → `/me/career` | PRD formula: 9.1% BI, 33.3% AML; 5 movement types verified | **PASS** |
| **FLOW-06** | Internal Job Postings (IGPT) & ATS | HR Admin & Employee | `/mobility` | Vacancy ingestion, 25% skill match, ATS CONFIG_REQUIRED | **PASS** |
| **FLOW-07** | Workforce Intelligence & Planning | Executive & HR Admin | `/intelligence` → `/planning` | Live DB rollups, k-anonymity suppression, Exec read-only | **PASS** |

---

## 4. Defect Remediation & Verification Log

During the execution of this verification, one business-flow defect was identified and resolved:

* **Defect ID:** `BUG-ASP-500`
* **Affected Endpoint:** `GET /api/v1/me/aspirations` & `POST /api/v1/me/aspirations`
* **Root Cause:** The endpoint executed `scalar_one_or_none()` against `employee_career_aspirations` without filtering by `aspiration_type == 'PRIMARY'`. When an employee had both a Primary aspiration (BI Analyst) and a Secondary aspiration (AML Analyst), SQLAlchemy raised `MultipleResultsFound`, crashing the endpoint with HTTP 500. Additionally, `asp.target_timeframe_months` was referenced on an entity lacking that field.
* **Remediation:** Refactored endpoint in `backend/app/routers/me_skills.py` to query all employee aspirations, cleanly separate `PRIMARY` and `SECONDARY`, resolve their respective role titles from `job_roles`, and safely update the primary record on POST.
* **Verification:** Live test with `employee@finedge.demo` confirmed HTTP 200 with both primary (`R002`) and secondary (`R008`) aspirations returned without error.
