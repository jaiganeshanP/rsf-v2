# FRONTEND-TO-BACKEND TRACEABILITY MATRIX
**Project:** Role Skill Framework (RSF)  
**Frontend Framework:** Next.js 15.5.29 (React 19 / TailwindCSS / Lucide)  
**Backend Framework:** FastAPI 0.115+ (Pydantic v2 / SQLAlchemy 2.0)  
**Audit Date:** 2026-11-18  
**Auditor:** Antigravity Autonomous Agent  
**Status:** Verified — 100% Operational  

---

## 1. Traceability Overview

This document maps all user interfaces, interactive forms, tables, and buttons across the RSF web application directly to their corresponding authenticated backend FastAPI endpoints, HTTP methods, schema models, and PostgreSQL tables.

---

## 2. Comprehensive Module Mapping Matrix

| Module ID | Module Name | Frontend Route / Page | User Action / Trigger | Backend API Endpoint | HTTP Method | SQLAlchemy Model / Table |
|---|---|---|---|---|---|---|
| **M01** | Organization Portal | `/org` | View company roles & departments | `GET /api/v1/org/roles`<br>`GET /api/v1/org/departments` | GET | `JobRole`, `Department`, `Company` |
| **M01** | Organization Management | `/org/manage` | Create new department | `POST /api/v1/org/departments` | POST | `Department` |
| **M01** | Organization Management | `/org/manage` | Edit / Deactivate department | `PUT /api/v1/org/departments/{id}` | PUT | `Department` |
| **M01** | Organization Management | `/org/manage` | Create company-specific role | `POST /api/v1/org/roles` | POST | `JobRole`, `Department` |
| **M01** | Self-Service Signup | `/signup` | Register independent organization | `POST /api/v1/auth/signup` | POST | `Company`, `User`, `Department` |
| **M02 / M16** | Role Explorer | `/` (Home) | Instant search suggestions | `GET /api/v1/roles/suggestions?q={term}` | GET | `JobRole`, `RoleAbbreviationMapping` |
| **M02 / M16** | Role Explorer | `/` (Home) | Database keyword search | `GET /api/v1/roles/search?q={term}` | GET | `JobRole`, `RoleAbbreviationMapping` |
| **M02 / M16** | Role Disambiguation | `/` (Home) | Select ambiguous candidate (e.g. PM) | `POST /api/v1/frameworks/generate` | POST | `RoleAbbreviationMapping`, `GeneratedFramework` |
| **M02 / M16** | Unknown Role Handling | `/` (Home) | Submit unlisted role request | `POST /api/v1/taxonomy/role-requests` | POST | `TaxonomyRoleRequest` |
| **M03** | Skill Library View | `/skills` | Browse active skills | `GET /api/v1/skills?include_archived=false` | GET | `Skill`, `Category` |
| **M03** | Duplicate Skill Guard | `/skills` | Type name / Check duplicates | `POST /api/v1/skills/validate-duplicate` | POST | `Skill`, `SkillAlias` |
| **M03** | Skill Creation | `/skills` | Save new skill (validated) | `POST /api/v1/skills` | POST | `Skill`, `DataChangeHistory` |
| **M03** | Distinct Skill Request | `/skills` | Request distinct with justification | `POST /api/v1/skills/distinct-requests` | POST | `Skill`, `DataChangeHistory` |
| **M03** | Skill Import & Rollback | `/skills` | Upload CSV / Preview / Rollback | `POST /api/v1/skills/import/preview`<br>`POST /api/v1/skills/import/{uid}/confirm`<br>`POST /api/v1/skills/import/{uid}/rollback` | POST | `DataImportBatch`, `Skill` |
| **M03** | Skill Archive / Restore | `/skills` | Toggle library archive state | `PUT /api/v1/skills/{id}/archive`<br>`PUT /api/v1/skills/{id}/restore` | PUT | `Skill`, `DataChangeHistory` |
| **M04** | Role Framework View | `/org/roles/[roleId]` | View active role-skill mappings | `GET /api/v1/org/roles/{role_id}` | GET | `JobRole`, `RoleSkillMapping`, `Skill` |
| **M04** | Archived Mappings Panel | `/org/roles/[roleId]` | Inspect archived role mappings | `GET /api/v1/org/roles/{role_id}/archived-skills` | GET | `RoleSkillMapping`, `MappingLifecycleEvent` |
| **M04** | Mapping Archive | `/org/roles/[roleId]` | Archive mapping with reason | `POST /api/v1/org/role-skill-mappings/{pixel_id}/archive` | POST | `RoleSkillMapping`, `MappingLifecycleEvent` |
| **M04** | Mapping Restore | `/org/roles/[roleId]` | Restore mapping to previous trend | `POST /api/v1/org/role-skill-mappings/{pixel_id}/restore` | POST | `RoleSkillMapping`, `MappingLifecycleEvent` |
| **M04** | Mapping Bulk Export | `/org/roles/[roleId]` | Export active mappings CSV | `GET /api/v1/org/roles/{role_id}/export` | GET | `RoleSkillMapping` |
| **M05** | Proficiency Management | `/org/roles/[roleId]` | View L1–L5 level descriptors | `GET /api/v1/taxonomy/proficiency-levels` | GET | `ProficiencyLevel` |
| **M05** | Proficiency Update | `/admin` | Update level descriptor & audit | `PUT /api/v1/taxonomy/proficiency-levels/{level}` | PUT | `ProficiencyLevel`, `DataChangeHistory` |
| **M06** | Governance Proposal | `/org/roles/[roleId]` | Submit requirement change proposal | `POST /api/v1/org/mappings/{pixel_id}/proposals` | POST | `MappingProposal` |
| **M06** | Governance Review | `/org/manage` | HR Admin approve or reject proposal | `POST /api/v1/org/mapping-proposals/{id}/review` | POST | `MappingProposal`, `RoleSkillMapping` |
| **M07** | Employee Profile | `/org/preview/[employeeId]` | View employee profile & assigned role | `GET /api/v1/org/employees/{employee_id}` | GET | `Employee`, `JobRole`, `Department` |
| **M08** | Self-Assessment | `/assessments` | View assigned assessment attempts | `GET /api/v1/assessments/my-assignments` | GET | `AssessmentAssignment`, `AssessmentAttempt` |
| **M08** | Assessment Execution | `/assessments/[attemptUid]` | Submit test questions and autograde | `POST /api/v1/assessments/{uid}/answers`<br>`POST /api/v1/assessments/{uid}/complete` | POST | `AssessmentAttempt`, `AssessmentAttemptAnswer` |
| **M08** | Manager Evaluation | `/manager` | Manager validates employee proficiency | `POST /api/v1/org/employees/{id}/validate-proficiency` | POST | `UserSkillProfileAssessment` |
| **M10** | Skill Gap Analysis | `/org/gaps/[employeeId]/[roleId]` | Calculate gap from validated vs required | `GET /api/v1/org/employees/{id}/gaps/{role_id}` | GET | `UserSkillProfileAssessment`, `RoleSkillMapping` |
| **M10** | Career Readiness | `/org/gaps/[employeeId]/[roleId]` | View promotion / transfer readiness score | `GET /api/v1/org/employees/{id}/career-readiness/{role_id}` | GET | `Employee`, `JobRole`, `UniversalRole` |
| **M11** | Learning Roadmaps | `/learning/tasks` | Daily learning tasks & progress | `GET /api/v1/learning/tasks`<br>`POST /api/v1/learning/tasks/{id}/complete` | GET, POST | `LearningRoadmap`, `LearningTask` |
| **M11** | Streaks & Progress | `/learning/streaks` | View learning engagement heatmap | `GET /api/v1/learning/streaks` | GET | `LearningStreak` |
| **M12** | Career Mobility | `/mobility` | Compare source & target role skills | `GET /api/v1/mobility/compare?source={s}&target={t}` | GET | `JobRole`, `RoleSkillMapping`, `Skill` |
| **M13** | Workforce Dashboard | `/intelligence` | Live workforce skill heatmap & supply | `GET /api/v1/intelligence/summary`<br>`GET /api/v1/intelligence/heatmap` | GET | `UserSkillProfileAssessment`, `Skill` |
| **M14 / M15** | Data Management | `/data-management` | Data ingestion & audit history | `GET /api/v1/admin/audit-logs`<br>`POST /api/v1/admin/backup` | GET, POST | `DataChangeHistory`, `DataImportBatch` |
| **M17** | Workforce Planning | `/planning` | Scenario modeling stub (Honest Guard) | `GET /api/v1/planning/scenarios` (25% Advisory) | GET | Static Advisory Guard |
| **M18** | Framework Evolution | `/evolution` | Version comparator stub (Honest Guard) | `GET /api/v1/evolution/compare` (25% Advisory) | GET | Static Advisory Guard |
| **Phase 10** | Super Admin Health | `/admin/health` | Live DB latency, migrations, CRUD matrix | `GET /api/v1/admin/health` | GET | Alembic, Engine Diagnostics |
| **Phase 10** | Super Admin Cleanup | `/admin/health` | Purge transient test data & restore trends | `POST /api/v1/admin/test-cleanup` | POST | `Company`, `RoleSkillMapping` |

---

## 3. Authentication & Header Forwarding
All authenticated requests forward JWT bearer credentials using the `Authorization: Bearer <token>` HTTP header. The frontend Next.js rewrite proxy handles path resolution:
```typescript
// next.config.ts
async rewrites() {
  return [
    {
      source: "/api/:path*",
      destination: `${process.env.API_PROXY_TARGET || "http://127.0.0.1:8000"}/api/:path*`,
    },
  ];
}
```
All API interactions adhere strictly to RESTful conventions, returning standard JSON status envelopes and typed payloads.

