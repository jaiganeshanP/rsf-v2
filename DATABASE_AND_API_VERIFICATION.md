# Role Skill Framework (RSF) — Database & API Verification Report

**Verification Date:** 2026-11-23  
**Database Dialect:** PostgreSQL / SQLAlchemy ORM 2.0  
**API Specification:** FastAPI v1 RESTful Contracts, OpenAPI 3.1.0

---

## 1. Relational Integrity & Schema Validation

### Core Entities & Relationships Verified

1. **Multi-Tenant Boundaries (`companies`, `departments`, `employees`, `users`)**
   - `users.role` constrained via `ck_users_role`:
     `'platform_admin', 'super_admin', 'org_admin', 'hr_admin', 'dept_head', 'manager', 'employee', 'expert', 'executive', 'analyst'`.
   - `departments`: Cycle-safe self-referential parent key `parent_department_id` with company scoping.
   - `employees`: Foreign key references `companies.id`, `departments.id`, `job_roles.id`, and self-referential `manager_id`.
   - Foreign key cascade rules prevent orphan employees on company deletion.

2. **Authoritative Taxonomy & Crosswalk (`skills`, `job_roles`, `role_skill_mappings`, `pixel_id_crosswalk`)**
   - Canonical Pixel ID format: `PX-<role_id>-<skill_id>` (e.g., `PX-R001-S002`).
   - Unique constraint `uq_mapping_company_role_skill` guarantees no duplicate skill assignments per role within a company.
   - `ck_mapping_required_level` ensures required level is strictly between 1 and 5.
   - `ck_mapping_lifecycle_trend_sync` ensures synchronization between lifecycle status (`Active` vs `Archived`) and trend status (`Current`, `Emerging`, `Declining`, `Archived`).

3. **Tripartite Proficiency Provenance (`employee_skill_assessments`)**
   - Check constraint `ck_assessment_provenance`:
     `'Validated'`, `'Manager assessed'`, `'Self-assessed'`, `'Unknown'`.
   - `ck_assessment_level`: Level constrained between 1 and 5.
   - Provenance cannot be overwritten by lower-tier evaluations (e.g. self-assessment never overwrites a validated assessment).

4. **Maker-Checker Governance (`mapping_change_proposals`, `mapping_drafts`)**
   - `mapping_change_proposals` stores immutable `before_json` and `proposed_json` snapshots.
   - Tracks `requested_by` (Maker) and `reviewed_by` (Checker) with foreign keys to `users.id`.
   - Backend prevents self-approval: `requested_by == reviewed_by` returns `HTTP 403 Forbidden`.

5. **Private Career Aspirations (`employee_career_aspirations`)**
   - Column `shared_with_manager` defaults to `False`.
   - Unique constraint enforces max 2 active aspirations per employee (`PRIMARY` and `SECONDARY`).
   - Query filters suppress unshared rows for managers and department heads.

6. **Audit & Change Telemetry (`data_change_history`, `competency_recognition_audits`)**
   - Captures `entity_table`, `entity_id`, `change_type`, `actor_user_id`, `before_json`, `after_json`, and human `reason`.
   - Captures `x-trace-id` on all security and RBAC rejections for SOC-2 auditability.

---

## 2. API Contract Verification Summary

| Endpoint | Method | Expected Auth / Role | Input Payload / Query | Response Model | Database Mutation | Verified Result |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| `/api/v1/auth/login` | POST | Public | `email`, `password` | `TokenOut` (`access_token`, `user`) | Session cookie synced | **HTTP 200 OK** |
| `/api/v1/auth/signup` | POST | Public | User fields, optional org | `TokenOut` (`access_token`, `user`) | `INSERT users`, `companies` | **HTTP 200 OK** |
| `/api/v1/org/departments`| POST | `org_admin`, `super_admin` | `name`, `parent_department_id` | `DepartmentOut` | `INSERT departments` | **HTTP 201 Created** |
| `/api/v1/org/mappings/{id}/proposals` | POST | `mapping:propose` | `required_level`, `reason` | `MappingProposalOut` | `INSERT mapping_change_proposals` | **HTTP 200 OK** |
| `/api/v1/org/mapping-proposals/{id}/review` | POST | `mapping:approve` | `approve: bool`, `reason` | `MappingProposalOut` | `UPDATE role_skill_mappings` | **HTTP 200 OK (Self-approval 403)** |
| `/api/v1/skills` | GET | Authenticated User | `q`, `category`, `scope` | `SkillListOut` | None (Read-only) | **HTTP 200 OK** |
| `/api/v1/skills` | POST | `data_mgmt:write` | Skill metadata, category | `SkillOut` | `INSERT skills` | **HTTP 201 Created** |
| `/api/v1/me/skills` | GET | `employee` | Bearer token | `EmployeeSkillProfileOut` | None (Read-only) | **HTTP 200 OK** |
| `/api/v1/me/skills/evidence` | POST | `assessment:self` | `skill_id`, `evidence_url` | `EvidenceOut` | `INSERT employee_evidence_submissions` | **HTTP 201 Created** |
| `/api/v1/assessments/attempt` | POST | `assessment:self` | `assessment_id`, `answers` | `AssessmentAttemptOut` | `INSERT assessment_attempts` | **HTTP 200 OK** |
| `/api/v1/competency/claims/review` | POST | `assessment:validate` / `expert` | `claim_id`, `decision`, `notes` | `ClaimReviewOut` | `UPDATE employee_skill_assessments` | **HTTP 200 OK** |
| `/api/v1/intelligence/summary` | GET | `hr_admin`, `org_admin`, `executive` | `company_id`, `min_group_size=5` | `CompanyIntelligenceSummary` | None ($n < 5$ suppression) | **HTTP 200 OK** |
| `/api/v1/mobility/compare` | GET | Authenticated User | `source_role_id`, `target_role_id` | `RoleComparisonMetricsOut` | None (Read-only) | **HTTP 200 OK** |
| `/api/v1/mobility/aspirations` | POST | `employee` | `target_role_id`, `shared: bool`| `AspirationOut` | `INSERT employee_career_aspirations` | **HTTP 200 OK** |
| `/api/v1/admin/health` | GET | `super_admin`, `platform_admin`| None | `SystemHealthOut` | None (Read-only) | **HTTP 200 OK** |

## 30 November 2026 local API integration evidence

| Integration | Local evidence | Remaining gate |
|---|---|---|
| FastAPI / Next.js | PostgreSQL health reported connected at the API and through the Next.js proxy. CORS approved the configured loopback UI origin. | Managed hosting remains deferred. |
| Ollama / frameworks | HTTP 200 for a validated draft, stored canonical and Pixel IDs, and PostgreSQL reuse on repeated input. | Live cloud fallback after provider rate limit. |
| Pixel Courses | Authenticated Python skill request returned HTTP 200 and nine records from the configured provider. Separate browser evidence confirmed the authorized mapped-courses route and honest empty state. | End-to-end live roadmap synchronization. |
| SMTP | Missing-host failure stopped retries in the isolated environment. | Company SMTP delivery. |
| Redis | Health reported unconfigured without taking down the main API. | Live queue and broker integration. |
