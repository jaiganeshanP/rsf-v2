# Role Skill Framework (RSF) — User Journey Matrix

**Date:** November 2026  
**Auditor:** Product Architecture & QA Team  
**Scope:** In-depth audit of 9 end-user personas, evaluating the Top 5 real-world tasks per persona from login to database verification.

---

## Persona 1: Fresher (Entry-Level Employee)

**Profile:** Recent graduate or apprentice in their first professional role. Needs clear, guided milestones, basic skill development, and non-intimidating progress tracking.

### Top 5 Real-World Tasks
1. **First-Time Login & Onboarding:** Land on the employee dashboard (`/me`), understand role expectations, and view baseline skills.
2. **Review Skill Assessment:** View current proficiency (L1/L2) vs. target expectations for entry-level work.
3. **Daily Skill Progression (10-point scale):** Complete daily learning items and log "+1 Pt" progression towards level targets.
4. **Request Competency Rating:** Submit completed tasks and practical evidence to manager for formal level validation.
5. **Explore Career Mobility & Internal Job Postings:** View adjacent roles and entry-level requirements for promotion.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in at `/login`. Automatically redirected by middleware to `/me` (no exposure to admin or debug tools).
- **Task Execution:**
  - On `/me`, views clean KPI summary cards: `Skills Met (e.g., 5/10)`, `Skills in Progression (3)`, `Skills Needing Improvement (2)`, and `Daily Streak (4 Days)`.
  - Under "Skill Progression & Level Milestones", locates `Java Fundamentals` (Current: L1, Target: L2).
  - Clicks `+1 Pt / Complete Task`. A reactive toast confirms progress; progress bar advances from `4/10` to `5/10`.
  - Clicks `Request Rating` button on `Java Fundamentals`. Modal opens pre-filled with skill context. Enters GitHub PR link as evidence. Submits. Toast confirms: "Rating request submitted to manager."
  - Scrolls to "Internal Job Postings (IJP)". Sees `Junior Backend Engineer` with `80% Match`. Clicks `Apply via Internal Mobility`.
- **Friction Remediated:** Previously, freshers saw a confusing "Overall L3.5 Average" metric which averaged unrelated skills and demotivated junior staff. Fixed with independent 10-point scale progress per skill.
- **Verification Evidence:**
  - API: `POST /api/v1/me/skills/{id}/progress` -> HTTP 200 `{ "status": "success", "new_points": 5 }`.
  - DB: `SELECT * FROM employee_skill_progress WHERE employee_id = 'EMP-001' AND skill_id = 'SK-JAVA'` -> `progress_points = 5`.

---

## Persona 2: Experienced Employee (Senior Professional)

**Profile:** 5+ years experience. Focuses on leadership rubrics, specialization mastery, career pivots, and mentoring.

### Top 5 Real-World Tasks
1. **Self-Assessment & Evidence Submission:** Benchmark existing competencies against L4/L5 rubrics and submit architectural artifacts.
2. **Career Aspiration Configuration:** Define primary (BI Analyst) and secondary (Data Architect) targets, and control visibility sharing.
3. **Role Comparison & Gap Analysis:** Run delta analysis between current role and aspirational role in `/mobility`.
4. **Request Manager Mentorship / Alignment Meeting:** Schedule a formal 1-on-1 to review promotion readiness.
5. **Internal Career Transition Application:** Identify high-fit internal job openings and apply.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Lands on `/me`.
- **Task Execution:**
  - Career Aspiration Bar shows: `Current: Financial Data Analyst` | `Primary: BI Analyst` | `Secondary: Data Analyst`.
  - Toggles sharing switch: "Default employee control sharing with manager and HR" -> Instant optimistic update and DB sync.
  - Clicks `Request Meeting` in the header bar. Chooses `Manager (Career Alignment)`, adds agenda notes: "Review Staff Engineer transition readiness". Clicks `Submit Request`.
  - Navigates to `/mobility`. Compares current role `R001` with `R002 (Staff Software Engineer)`. Sees `82% Skill Overlap`, 3 points to close, and difficulty rated `Low`.
- **Friction Remediated:** Previously lacked aspiration sharing privacy controls; employees feared managers seeing pivot aspirations prematurely. Now respects employee-controlled sharing defaults.
- **Verification Evidence:**
  - API: `POST /api/v1/me/aspirations` -> HTTP 200 `{ "is_shared_with_manager": true }`.
  - API: `POST /api/v1/me/meeting-requests` -> HTTP 200 `{ "status": "submitted" }`.
  - DB: `SELECT * FROM employee_meeting_requests WHERE employee_id = 'EMP-002'` -> Verified record with timestamp.

---

## Persona 3: Engineering Manager / Team Lead

**Profile:** Manages a team of 8–12 direct reports. Responsible for team skill readiness, validation reviews, and 1-on-1 coaching.

### Top 5 Real-World Tasks
1. **Team Skill Overview & Roster:** View direct reports, current proficiency distribution, and overdue reviews on `/manager`.
2. **Review & Calibrate Employee Assessments:** Evaluate submitted self-assessments, inspect evidence links, and record validated levels (1–5).
3. **Approve Rating Requests:** Review pending `+1 Pt` rating requests and confirm competency milestones.
4. **Team Gap Analysis:** Identify common capability deficits across the squad to plan group training.
5. **Review Team Career Aspirations:** Access career aspirations shared by team members to support development plans.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Automatically routed to `/manager`.
- **Task Execution:**
  - Review queue displays 3 pending validations.
  - Clicks `Review Assessment` for John Doe (Distributed Systems, Self-Rating: L4). Inspects RFC architecture document link.
  - Adjusts validated slider to `L4 (Validated)`. Enters calibration comment: "Demonstrated strong distributed systems design in Q3 migration." Clicks `Approve & Record Level`.
  - Toggles to `Team Aspirations` tab. Notes 2 engineers targeting Cloud Architecture.
- **Friction Remediated:** Managers previously had to navigate through administrative HR screens to find team ratings. Dedicated `/manager` hub consolidates reviews, team rosters, and aspirations in one view.
- **Verification Evidence:**
  - API: `POST /api/v1/competencies/validate` -> HTTP 200.
  - DB: `SELECT * FROM employee_competencies WHERE validated_by = 'MGR-001'` -> Status updated to `APPROVED`.

---

## Persona 4: Department Head (VP of Engineering / Operations)

**Profile:** Oversees departmental capability, drafts job roles and skill mappings, models attrition, and requests promotions.

### Top 5 Real-World Tasks
1. **Draft New Departmental Roles:** Author new roles with titles, responsibilities, outcomes, and required experience on `/roles`.
2. **Map Skills with Pixel ID Benchmarks:** Assign required L1–L5 proficiency and requirement types (Mandatory/Preferred/Optional) on `/roles/[id]`.
3. **Submit Role Changes to HR Approvals:** Submit drafted role profiles to HR Governance for review.
4. **Departmental Gap & Capability Modeling:** Review aggregate department skill health on `/intelligence` (enforcing n >= 5 privacy).
5. **Propose Role Archival / Deprecation:** Retire obsolete roles and plan migration paths for affected staff.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Navigates to `/roles`.
- **Task Execution:**
  - Clicks `Create Draft Role`. Enters title: `AI Infrastructure Specialist`, Department: `Engineering`, Job Family: `Infrastructure`. Submits.
  - On `/roles/R045`, searches and attaches skills: `Kubernetes (Mandatory, L4)`, `PyTorch (Preferred, L3)`.
  - Immutable Pixel IDs are generated automatically (e.g., `PX-ENG-AI-01`).
  - Clicks `Submit Draft to HR Approvals`. Status updates to `Pending HR Review`.
- **Friction Remediated:** Previously, drafts could inadvertently alter live calculation benchmarks. Now, active approved mappings remain locked until HR approves the draft changeset.
- **Verification Evidence:**
  - API: `PUT /api/v1/organisations/roles/R045` -> HTTP 200.
  - DB: `SELECT status FROM role_skill_mappings WHERE role_id = 'R045'` -> `DRAFT`.

---

## Persona 5: HR Administrator (Framework Custodian)

**Profile:** Owns the company-wide framework, departments, career levels, employee mapping, approval decisions, and audit compliance.

### Top 5 Real-World Tasks
1. **Governance & Approvals Queue:** Review drafted roles from Department Heads; approve, reject, or request changes on `/approvals`.
2. **Role Resolution Queue (`/roles/queue`):** Map non-standard job titles from employee onboarding to canonical enterprise roles.
3. **Organization Structure Management:** Maintain departments, career ladders (L1–L6), and job families on `/org`.
4. **Employee Skill Benchmark Auditing:** Audit validated employee proficiencies and ensure compliance with governance rubrics.
5. **Workforce Intelligence Oversight:** Analyze turnover risk, critical skill dependencies, and bench strength.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Routed to `/approvals` or `/roles`.
- **Task Execution:**
  - Views `/approvals` dashboard with status filter tabs: `All (14)`, `Pending (3)`, `Approved (9)`, `Changes Requested (1)`, `Rejected (1)`.
  - Opens pending draft for `AI Infrastructure Specialist`. Reviews proposed mandatory skills and Pixel IDs.
  - Clicks `Approve Role Profile`. The role is published immediately to the enterprise directory.
  - Navigates to `/roles/queue`. Reviews 2 employee records uploaded with unrecognized titles ("Sr. Go Hacker"). Resolves to canonical `Senior Software Engineer`.
- **Friction Remediated:** Approval actions were previously scattered across multiple sub-menus. Consolidated with clean tabbed filtering and side-by-side diff review.
- **Verification Evidence:**
  - API: `POST /api/v1/admin/approvals/14/action` with `{ "action": "approve" }` -> HTTP 200.
  - DB: `SELECT status FROM job_roles WHERE id = 'R045'` -> `PUBLISHED`.

---

## Persona 6: Organization Admin (Tenant Administrator)

**Profile:** Manages tenant configuration, analyzer machine bindings, tenant settings, and tenant-specific technical issue reporting.

### Top 5 Real-World Tasks
1. **Tenant Setup & Domain Configuration:** Configure tenant metadata, branding, and domain associations on `/org/manage`.
2. **Analyzer & Machine Mapping:** Associate scanning machines/analyzers with unique Pixel ID prefixes.
3. **Issue Reporting & Priority Logging:** Report tenant-specific operational issues directly to the platform team via `/admin`.
4. **Track Resolution Status:** Monitor reported issue statuses (`Open`, `In Review`, `Resolved`) with resolution notes.
5. **Bulk Employee & Department Ingestion:** Upload CSV rosters and department structures.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Routed to `/org/manage`.
- **Task Execution:**
  - Views tenant status and linked analyzer machines.
  - Encounters an analyzer parsing delay. Navigates to `/admin`.
  - In "Report Organization Issue", selects Organization, enters Pixel ID prefix `PX-FIN`, Title: "Analyzer timeout on L4 batch parsing", Priority: `High`. Submits.
  - Issue appears immediately in the Issue Resolution Tracking table with status badge `Open`.
- **Friction Remediated:** Org Admins previously had no structured channel to report operational issues or track analyzer mapping issues within the UI.
- **Verification Evidence:**
  - API: `POST /api/v1/admin/issues` -> HTTP 200 `{ "issue_id": 1, "status": "Open" }`.
  - DB: `SELECT * FROM organisation_issues WHERE priority = 'High'` -> Verified row with timestamp and assigned org ID.

---

## Persona 7: Super Admin / Platform Admin (Government & Platform Operator)

**Profile:** Highest administrative authority. Manages all tenant organizations, global skill taxonomy, system health telemetry, and government approvals.

### Top 5 Real-World Tasks
1. **System Health & Telemetry Monitoring:** Inspect real-time database connection status, memory, API latency, and queue depths on `/admin/health`.
2. **Global Taxonomy Governance:** Review and approve canonical role additions and cross-industry skill suggestions on `/admin`.
3. **Domain Creation & Real-Time Search:** Search across 18 domains and add new industry verticals with standardized codes.
4. **Tenant Issue Resolution Management:** Update tenant issue status (`Open` -> `In Review` -> `Resolved`) and append diagnostic notes.
5. **Platform Audit Log Inspection:** Review immutable audit logs of all role revisions, pixel ID assignments, and permission changes.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Lands on `/admin`.
- **Task Execution:**
  - Inspects "System Health Telemetry" widget: Status: `HEALTHY`, Database: `CONNECTED`, Ingestion Queue: `IDLE`.
  - Filters approval records by `Pending`. Approves new canonical role request for `Renewable Energy Grid Engineer`.
  - Uses Domain Search input: types "Automotive". Table filters in real-time to show only Automotive domains, roles, and Pixel ID prefixes.
  - Updates tenant issue #1 status from `Open` to `In Review`.
- **Friction Remediated:** Previously, admin screens exposed raw debug dumps and lacked cohesive organization cards, issue tracking, and instant domain search. Now clean and fully actionable.
- **Verification Evidence:**
  - API: `GET /api/v1/admin/health` -> HTTP 200 `{ "status": "healthy" }`.
  - API: `PATCH /api/v1/admin/issues/1` -> HTTP 200 `{ "status": "In Review" }`.
  - DB: `SELECT status FROM organisation_issues WHERE id = 1` -> `In Review`.

---

## Persona 8: Expert Reviewer / Taxonomy Curator

**Profile:** Subject matter expert (SME) specializing in specific technical domains (e.g., Cybersecurity, Data Engineering).

### Top 5 Real-World Tasks
1. **Curate Behavioral Rubrics:** Define L1–L5 proficiency criteria and observable work behaviors for niche skills on `/proficiency`.
2. **Review Skill Evolution Candidates:** Evaluate emerging market skills detected by web ingest engines on `/evolution`.
3. **Validate Specialized Assessments:** Act as secondary expert reviewer for high-stakes technical certifications.
4. **Evaluate Role Request Proposals:** Review crowdsourced role addition requests submitted via the role search page.
5. **Benchmark Market Demand Evidence:** Verify non-synthetic job description sources backing proposed competencies on `/sources`.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Navigates to `/evolution` and `/proficiency`.
- **Task Execution:**
  - On `/evolution`, reviews candidate `Generative AI Security Testing` (Market frequency: 182 postings, confidence: 94%).
  - Clicks `Inspect Source Evidence`. Inspects real posting extracts.
  - Approves inclusion into the Global Taxonomy Draft.
  - On `/proficiency`, edits L4 rubric to include "Identifies prompt injection and jailbreak vulnerabilities in LLM pipelines".
- **Friction Remediated:** Experts were previously presented with raw unformatted JSON tokens. Replaced with structured rubric cards and verifiable source evidence links.
- **Verification Evidence:**
  - API: `POST /api/v1/evolution/candidates/12/adopt` -> HTTP 200.
  - DB: `SELECT is_verified FROM taxonomy_skills WHERE name ILIKE '%Generative AI Security%'` -> `TRUE`.

---

## Persona 9: Executive / Workforce Analyst

**Profile:** Chief People Officer, VP of Talent, or Strategic Workforce Analyst. Needs aggregate macro-insights without operational clutter.

### Top 5 Real-World Tasks
1. **Analyze Enterprise Skill Heatmap:** View capability strengths and deficits across business units on `/intelligence`.
2. **Identify Single-Point-of-Failure Risks:** Pinpoint critical skills where only 1 or 2 employees possess validated L4/L5 levels.
3. **Simulate Strategic Workforce Plans:** Run multi-year hiring and reskilling scenarios on `/planning`.
4. **Monitor Succession & Promotion Pipelines:** Track readiness percentages for executive and staff leadership positions.
5. **Verify Data Privacy Thresholds:** Confirm that small teams (< 5 members) are properly aggregated to protect individual privacy.

### Journey Walkthrough & UX Audit
- **Entry Point:** Logs in -> Navigates to `/intelligence`.
- **Task Execution:**
  - Views enterprise capability overview: 2,400+ verified skills across 12 departments.
  - Filters by `Data & Analytics`. Sees critical vulnerability in `Apache Kafka Architecture` (only 1 employee at L4).
  - Navigates to `/planning`. Creates a 12-month workforce scenario: targets 3 internal transitions to Kafka Lead.
  - Inspects privacy enforcement: teams with 3 members display "Aggregated at Business Unit Level (n < 5 Privacy Rule)".
- **Friction Remediated:** Ensured strict compliance with the PRD n >= 5 privacy threshold and replaced complex SQL dumps with intuitive heatmaps.
- **Verification Evidence:**
  - API: `GET /api/v1/intelligence/workforce-summary` -> HTTP 200 (Enforces privacy threshold in SQL query).
  - DB: Verified queries join on department count filter `HAVING COUNT(employee_id) >= 5`.

## 30 November 2026 closure evidence

The completed supervisor passed the nine individual persona checks and all four connected business journeys. Subsequent disposable PostgreSQL checks verified draft and approved framework navigation, Framework Change Management publication and cross-page visibility, and the new-account reset and Welcome Hub session flow. The 134-test follow-up recorded 102 passed, 25 failed and 7 skipped. The fresh-environment governed IJP-demand journey remains open.
