# Database & API Mapping Specification

**Project:** Role Skill Framework (RSF)  
**Database:** PostgreSQL (`roleskillmap`)  
**Backend:** FastAPI (`app.main:app` on port 8000)  
**Frontend:** Next.js 15 (`localhost:3000`)  

---

## 1. Relational Database Schema & Entities

```mermaid
erDiagram
    COMPANIES ||--o{ DEPARTMENTS : owns
    COMPANIES ||--o{ JOB_ROLES : defines
    COMPANIES ||--o{ EMPLOYEES : employs
    COMPANIES ||--o{ USERS : authorizes
    COMPANIES ||--o{ INTERNAL_JOB_POSTINGS : publishes
    JOB_ROLES ||--o{ ROLE_SKILL_MAPPINGS : requires
    SKILLS ||--o{ ROLE_SKILL_MAPPINGS : mapped_in
    EMPLOYEES ||--o{ EMPLOYEE_SKILL_ASSESSMENTS : achieves
    EMPLOYEES ||--o{ EMPLOYEE_CAREER_ASPIRATIONS : targets
    EMPLOYEES ||--o{ LEARNING_PLANS : assigns
    EMPLOYEES ||--o{ INTERNAL_JOB_APPLICATIONS : submits
    JOB_ROLES ||--o{ CAREER_PATHS : from_role
    JOB_ROLES ||--o{ CAREER_PATHS : to_role
    USERS ||--o{ USER_NOTIFICATIONS : receives
```

---

## 2. Comprehensive Endpoint & Entity Mapping

| UI Route | Frontend Component | HTTP Method & Backend Endpoint | PostgreSQL Tables Involved | Required Permissions / Role Scope |
| :--- | :--- | :--- | :--- | :--- |
| `/` | `WelcomeRoleSearchPage` | `POST /api/v1/frameworks/generate` | `market_job_postings`, `skills`, `role_framework_pixels` | Public / All Users |
| `/roles` | `JobRolesPage` | `GET /api/v1/org/roles` | `job_roles`, `departments`, `role_skill_mappings` | Authenticated (Tenant Scoped) |
| `/org` | `OrganisationPortalPage` | `GET /api/v1/org/companies`, `GET /api/v1/org/roles` | `companies`, `departments`, `job_roles`, `career_levels` | `org_admin`, `platform_admin`, `hr_admin` |
| `/org/roles/[roleId]` | `OrgRoleDetailPage` | `GET /api/v1/org/roles/{roleId}` | `job_roles`, `role_skill_mappings`, `skills` | Authenticated (Tenant Scoped) |
| `/frameworks/[pixelId]` | `RoleFrameworkViewerPage` | `GET /api/v1/frameworks/{pixelId}`, `POST /publish` | `role_skill_mappings`, `skills`, `role_framework_pixels` | View: Public; Publish: `hr_admin`, `super_admin` |
| `/skills` | `SkillCatalogPage` | `GET /api/v1/skills`, `POST /api/v1/skills` | `skills`, `skill_categories`, `skill_aliases` | View: Authenticated; Create: `expert`, `super_admin` |
| `/me` | `EmployeeProfilePage` | `GET /api/v1/me/skills/summary` | `employees`, `employee_skill_assessments`, `skills` | `employee` (Self Scoped) |
| `/mobility` | `CareerMobilityPage` | `GET /api/v1/mobility/readiness/{empId}/{roleId}` | `career_paths`, `employee_skill_assessments`, `job_roles` | Authenticated (Self or Manager Scope) |
| `/mobility` (IGPT) | `CareerMobilityPage` | `GET /api/v1/internal-jobs` | `internal_job_postings`, `job_roles`, `companies` | Authenticated (Tenant Scoped) |
| `/mobility` (Upload) | `CareerMobilityPage` | `POST /api/v1/internal-jobs/upload-excel` | `internal_job_postings`, `users` | `hr_admin`, `org_admin`, `super_admin` |
| `/mobility` (Apply) | `CareerMobilityPage` | `POST /api/v1/internal-jobs/{id}/apply` | `internal_job_applications`, `user_notifications` | `employee` with assigned profile |
| `/assessments` | `AssessmentCenterPage` | `GET /api/v1/assessments/active`, `POST /submit` | `assessment_attempts`, `assessment_skills` | Authenticated (Self Scoped) |
| `/learning/tasks` | `LearningTasksPage` | `GET /api/v1/me/learning/tasks`, `POST /start` | `learning_plans`, `learning_tasks` | `employee` (Self Scoped) |
| `/manager` | `ManagerDashboardPage` | `GET /api/v1/org/employees`, `POST /proposals` | `employees`, `mapping_proposals` | `manager`, `dept_head` (Team Scope) |
| Header | `Header.tsx` | `GET /api/v1/notifications` | `user_notifications` | Authenticated (User Scoped) |

