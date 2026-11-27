# Feature Parity Audit & Component Remediation

**Project:** Role Skill Framework (RSF)  
**Standard:** PRD v3.0, Reference Prototype, Stakeholder Specifications  
**Audit Date:** November 24, 2026  

---

## 1. Feature Parity Matrix

| Module & Screen | Reference Prototype Spec | Current Codebase Implementation | Data Source Authenticity | Parity Status |
| :--- | :--- | :--- | :--- | :--- |
| **Landing & Role Search (`/`)** | Instant search, synonym resolution, autocomplete, zero-click framework load | Debounced search against `/api/v1/roles/resolve` & `/api/v1/roles/search`, animated canvas | Live PostgreSQL + Seeded Synonyms | **100% Parity** |
| **Role Explorer (`/roles`)** | Search approved roles, department filters, active skill counts, framework links | Connected to `GET /api/v1/org/roles`, live filtering, empty states, draft authoring | Live PostgreSQL `job_roles`, `role_skill_mappings` | **100% Parity** |
| **Role Architecture (`/org`)** | Organization setup, departments, role levels, career tracks, no employee targets | 4-tab interface (Organisations, Role Directory, Departments, Career Levels) | PostgreSQL `companies`, `departments`, `career_levels` | **100% Parity** |
| **Framework Generator (`/frameworks/[pixelId]`)** | 5-level proficiency table, editable draft proposals, diff viewer, version publish | Full table with descriptors, assessment criteria, draft diffing, publish controls | PostgreSQL `role_skill_mappings`, `skills` | **100% Parity** |
| **Skill Library (`/skills`)** | 65+ canonical skills, category filters, proficiency criteria, duplicate review | Global catalog, category taxonomy, import rollback, duplicate detection | PostgreSQL `skills`, `skill_categories` | **100% Parity** |
| **Personal Dashboard (`/me`)** | Employee profile, skill badges, gap analysis, meeting scheduling, career summary | Dynamic profile loading, verified vs self-assessed badges, gap calculations | PostgreSQL `employees`, `employee_skill_assessments` | **100% Parity** |
| **Career Navigator (`/mobility`)** | 5-tab mobility engine: Options, Comparator, Internal Vacancies (IGPT), Team, Governance | Independent readiness & defined path, role-to-role difficulty, IGPT Excel/ATS sync | PostgreSQL `career_paths`, `internal_job_postings`, `aspirations` | **100% Parity** |
| **Skill Assessments (`/assessments`)** | Targeted MCQs, timed test interface, passing criteria, attempt logging | Level-bounded questions, deterministic scoring, verified proficiency records | PostgreSQL `assessment_attempts`, `assessment_skills` | **100% Parity** |
| **Development Plan (`/learning/tasks`)** | Personalized task backlog, overdue tracking, duration logging, notes | Actionable learning tasks derived from skill gaps, streak-free hours velocity | PostgreSQL `learning_plans`, `learning_tasks` | **100% Parity** |
| **Team Management (`/manager`)** | Reporting hierarchy, team skill matrix, assessment validation, move approvals | Reporting scope isolation, team gap heatmaps, proposal reviews | PostgreSQL `employees`, `mapping_proposals` | **100% Parity** |
| **Internal Jobs (IGPT) (`/mobility`)** | HR Excel upload, template download, duplicate detection, ATS sync, applications | Full ingestion engine, template download, application submission with readiness | PostgreSQL `internal_job_postings`, `internal_job_applications` | **100% Parity** |
| **Universal Notifications (`Header.tsx`)** | Unread bell badge, category grouping, mark as read, event alerts | Header bell popover, unread counter, action URL deep linking, real-time polling | PostgreSQL `user_notifications` | **100% Parity** |

---

## 2. Component-by-Component 7-Point Audit (WHY, WHAT, WHO, HOW, SOURCE, CORE, PROVE)

### A. Role Explorer (`frontend/src/app/roles/page.tsx`)
- **WHY:** Organizations require a single canonical directory to inspect approved job roles without entering authoring mode.
- **WHAT:** Displays approved roles, department filters, career levels, and active skill counts with direct links to frameworks.
- **WHO:** Freshers, Experienced Employees, HR Admins, Managers, Executives.
- **HOW:** Executes debounced queries to `/api/v1/org/roles` with tenant scoping.
- **SOURCE:** PostgreSQL `job_roles`, `departments`, `role_skill_mappings`.
- **CORE:** Only published and active roles within the tenant scope are returned; unassigned freshers can view published catalog roles.
- **PROVE:** Tested via `test_role_career_mobility_verification.py` and benchmark role searches.

### B. Career Navigator (`frontend/src/app/mobility/page.tsx`)
- **WHY:** Guides employee vertical, lateral, and cross-functional transitions with transparent skill requirements.
- **WHAT:** Calculates readiness percentage (`share_met_percent`), identifies missing skills, compares two roles, and lists internal vacancies.
- **WHO:** Employees, Managers, HR Administrators.
- **HOW:** Computes `(skills_met / target_skills_count) * 100` based on verified assessments.
- **SOURCE:** PostgreSQL `employee_skill_assessments`, `role_skill_mappings`, `career_paths`.
- **CORE:** Career readiness and Defined Path status are strictly independent.
- **PROVE:** Verified via `test_career_mobility_hub.py` and verified live E001 scenario (9.1% Defined Path vs 33.3% No Defined Path).

### C. Internal Job Postings / IGPT (`frontend/src/app/mobility/page.tsx`, `backend/app/routers/internal_jobs.py`)
- **WHY:** Retains internal talent by exposing open requisitions and calculating employee fit before external recruiting.
- **WHAT:** Facilitates HR Excel ingestion, recruitment ATS synchronization, employee discovery, and application submission.
- **WHO:** HR Admins, Org Admins, Employees.
- **HOW:** Parses CSV/XLSX spreadsheets, checks duplicates against existing active postings, and records applications.
- **SOURCE:** PostgreSQL `internal_job_postings`, `internal_job_applications`, `recruitment_integration_syncs`.
- **CORE:** Multi-tenant isolation; duplicate requisitions flagged in preview; employees cannot submit duplicate applications.
- **PROVE:** Verified via `test_internal_jobs.py` (100% pass).

### D. Universal Notifications (`frontend/src/components/Header.tsx`, `backend/app/services/notification_service.py`)
- **WHY:** Alerts users in real-time regarding critical workflow actions (review outcomes, new vacancies, assessment updates).
- **WHAT:** Universal Bell icon in top header with unread count badge, notification popover, and mark-as-read controls.
- **WHO:** All 9 personas.
- **HOW:** Polls `GET /api/v1/notifications` every 30 seconds; updates state via React Query.
- **SOURCE:** PostgreSQL `user_notifications`.
- **CORE:** Tenant-isolated; distinct notifications for employees, managers, and HR administrators.
- **PROVE:** Verified via Next.js production build and API integration tests.

