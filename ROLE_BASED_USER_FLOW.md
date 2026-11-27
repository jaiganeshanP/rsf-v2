# Role-Based User Flow Specification

**Project:** Role Skill Framework (RSF)  
**Supported Personas:** 9 Distinct Enterprise Personas  
**Audit Date:** November 24, 2026  

---

## 1. Persona Navigation & Landing Matrix

| Persona | Primary Landing Page | Dedicated Sidebar Navigation Items | Authorized Mutation Capabilities | Organization Scope |
| :--- | :--- | :--- | :--- | :--- |
| **1. Fresher** | `/welcome` (Launchpad) | Welcome Hub, Explore Roles, Skill Library, Career Navigator | Self-assessment, explore public & company frameworks | Assigned Tenant |
| **2. Experienced Employee** | `/welcome` (Growth Hub) | Welcome Hub, My Skills & Gaps, Development Plan, Assessments, Career Navigator, Internal Vacancies | Complete assessments, update learning tasks, propose aspirations, apply to internal jobs | Assigned Tenant |
| **3. Manager** | `/manager` (Team Dashboard) | Welcome Hub, Team Overview, Assessments, Team Skill Gaps, Development Plans, Career Paths, Published Roles | Validate skill claims, assign learning tasks, review team aspirations, propose mapping changes | Direct Team Reporting Scope |
| **4. Department Head** | `/manager` (Dept Overview) | Welcome Hub, Department Overview, Department Roles, Framework Proposals, Department Skills & Gaps, Workforce Plan, Evolution | Propose framework revisions, review departmental mobility, initiate workforce planning scenarios | Departmental Scope |
| **5. HR Admin** | `/welcome` / `/org/manage` | Welcome Hub, Home, Organisation, Job Architecture, Role Frameworks, Skill Library, Employees & Skills, Assessments, Career Mobility, Workforce Intelligence, Planning, Approvals | Author roles, publish frameworks, review mapping proposals (maker-checker), ingest vacancies (Excel), manage employees | Full Assigned Tenant |
| **6. Organization Admin** | `/org` | Welcome Hub, Home, Organisation, Job Architecture, Role Frameworks, Skill Library, Employees & Skills, Career Mobility, Workforce Intelligence, Planning, Approvals | Manage company departments, configure career levels, oversee tenant compliance | Full Assigned Tenant |
| **7. Platform / Super Admin** | `/admin` | Welcome Hub, System Overview, Organisations, Global Skill Library, Library Approvals, External Sources, Platform Governance, System Health | Provision new enterprise organizations, manage global taxonomy, review crawl sources, system diagnostics | Global (Multi-Tenant) |
| **8. Expert Reviewer** | `/welcome` / `/approvals` | Welcome Hub, Review Queue, Evidence Reviews, Assessment Reviews, Proficiency Decisions, Evolution Reviews, Evidence Sources | Review and approve canonical skills, validate evidence URLs, certify assessment questions | Global Governance Scope |
| **9. Executive / Workforce Analyst**| `/welcome` / `/intelligence` | Welcome Hub, Workforce Intelligence, Workforce Planning, Job Architecture, Skill Library, Role Evolution, Career Mobility, Organisation Overview | Read-only workforce heatmaps, risk analysis, run what-if headcount planning scenarios | Executive / Strategic Scope |

---

## 2. Step-by-Step Persona Workflows

### Workflow 1: Mandatory HR Scenario
1. **Login:** HR Admin logs in at `/login` with enterprise credentials.
2. **Role Explorer:** Navigates to `/roles` (Role Explorer) and searches existing approved roles with keyword autocomplete and department filters.
3. **Open Framework:** Selects a published role and reviews the 5-level proficiency matrix, required competencies, and framework version.
4. **Search Missing Role:** Enters a non-existent role (e.g. "Cloud Native Reliability Engineer").
5. **Create Draft:** Uses "Create Draft Role" or "AI Draft Profile" to generate a proposed baseline framework directly via `/api/v1/frameworks/generate`.
6. **Review & Modify:** Edits proficiency requirements and adds specialized competencies in the draft matrix.
7. **Maker-Checker Governance:** Independent HR/Org Admin reviews the proposal and publishes it.
8. **Persistence:** The published framework is assigned a permanent Pixel ID and appears in the company catalog.

### Workflow 2: Mandatory Employee Scenario
1. **Login:** Employee signs in and lands on `/welcome`, receiving personalized greeting and KPI metrics.
2. **View Profile:** Navigates to `/me` to view existing declared and verified competencies.
3. **Add Skill & Assessment:** Adds an unassessed skill and clicks "Start Assessment".
4. **Complete Assessment:** Completes the level-calibrated MCQ assessment; score is evaluated deterministically against the 80% passing threshold.
5. **Proficiency Verification:** Upon passing, the verified proficiency level updates in PostgreSQL; the notification bell confirms the outcome.
6. **Career Target Selection:** Navigates to `/mobility` (Career Navigator), selects a target role, and calculates the skill gap.
7. **Development Plan:** Generates an actionable development plan with daily/weekly learning tasks.
8. **Task Completion:** Completes learning tasks; learning hours velocity updates without falsely inflating verified skill levels.
9. **Manager Review:** Shares career aspiration and development plan with manager; manager reviews and confirms in `/manager`.

### Workflow 3: Mandatory Internal Job (IGPT) Scenario
1. **HR Ingestion:** HR Admin opens `/mobility` -> "Internal Vacancies (IGPT)" tab and clicks "Upload Vacancies (Excel)".
2. **File Validation:** Selects spreadsheet; the system validates required columns (`Job Title`, `Department`, `Location`, `Type`, `Role ID`).
3. **Preview & Deduplication:** Previews valid records, detects duplicates against active postings, and confirms publishing.
4. **Employee Discovery:** Employee opens `/mobility` -> "Internal Vacancies" and views published openings.
5. **Skill Match Comparison:** The system computes the employee's dynamic skill-match readiness percentage against the vacancy requirements.
6. **Apply Internally:** Employee clicks "Apply Internally", enters optional candidate notes, and submits.
7. **Notifications:** Notification events are recorded in `user_notifications` for both the applicant and the HR team.

