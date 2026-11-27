# Reconciliation Note: Inputs & Architectural Decisions

This note documents every discrepancy identified across the three source inputs:
1. `Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx` (source of truth for framework data)
2. `RoleSkillMap_Consolidated_Project_Document.docx` (FastAPI starter logic & semantics)
3. `Enterprise_Role_and_Skill_Intelligence_Platform_PRD_v3.0.docx` (v3.0 product rules)

---

### 1. Workbook Schema & Sheets (Consolidated Doc vs. v3_1 Workbook)
- **Disagreement**: `RoleSkillMap_Consolidated_Project_Document.docx` references an older single-company workbook (`ABC_Technologies_Sample_Framework_Data_v2.xlsx`) with sheets `Role_Skill_Map`, `Role_Responsibilities` (resolved via `Resp. ref` comma-separated sequence numbers), `Employee_Skills` (synthetic snapshot), and separate `Role Skill ID` (`RSxxxx`) + `Framework ID` (`FWRxxx`). The `v3_1` workbook contains 12 data sheets (`Companies`, `Departments`, `Job_Roles`, `Skills_Library`, `Proficiency_Levels`, `Role_Skill_Framework`, `Archived_Skills`, `Pixel_ID_Crosswalk`, `Trend_Taxonomy`, `Trend_Changes`, `Trend_Examples`, `FCPR_Provisional`), spans 3 companies / 12 departments / 36 roles / 65 skills / 278 mappings, and has **no** `Role_Skill_Map`, `Role_Responsibilities`, or `Employee_Skills`.
- **Decision**: Treat `v3_1` as the exclusive source of truth for framework import. Replace separate mapping/framework IDs with `pixel_id` (`PX-<RoleID>-<SkillID>`), preserve legacy `RSxxxx`/`FWRxxx` IDs in `pixel_id_crosswalk`, store `FCPR_Provisional` rows labelled `"Provisional"`, and keep employee/assessment data completely separate via `seed_demo.py`.

### 2. Technology Stack (PRD v3.0 vs. Consolidated Doc vs. Prompt)
- **Disagreement**: PRD Section 28.1 recommends Next.js/NestJS + Prisma + Zod + Auth.js + BullMQ; Consolidated Doc mentions FastAPI or Django REST Framework with raw `schema.sql`.
- **Decision**: Use the fixed stack: Python 3.11+ **FastAPI**, SQLAlchemy 2 + Alembic, Pydantic v2, PostgreSQL, pytest in `/backend`, and **Next.js (App Router) + TypeScript**, Tailwind, TanStack Query, Recharts in `/frontend`.

### 3. API Versioning & Endpoint Paths (Consolidated Doc vs. PRD v3.0 vs. Prompt)
- **Disagreement**: Consolidated Doc uses `/api/roles`, `/api/employees/{id}/gaps/{role_id}`. PRD Section 30 uses `/api/v1/job-roles/{id}/skills?include_archived=true`. Prompt Section 5 specifies `/api/v1` with `/companies`, `/roles`, `/roles/{role_id}/archived-skills`, `/skills`, `/employees/{id}/gaps/{role_id}`, `/employees/{id}/skills/{skill_id}/assessments`, `/assessments`, `/import/reconciliation`.
- **Decision**: Expose all REST endpoints under `/api/v1` following Prompt Section 5 routes, plus `/health` and `/api/v1/health` for liveness/readiness probes.

### 4. Proficiency Scale (Workbook README vs. Proficiency_Levels & PRD)
- **Disagreement**: The `v3_1` `README` notes the older v2 source used a 4-level scale (`P1`–`P4`), whereas `Proficiency_Levels` and PRD Section 9.2 define a 5-level scale (`1 Awareness` through `5 Expert`, with `1` used by archived legacy mappings and `5` defined but currently unused).
- **Decision**: Store the 5-level scale (`1`–`5`) from `Proficiency_Levels` along with `source_level_id` (`—`, `P1`–`P4`). Missing assessments remain `null`, never `0`.

### 5. Requirement Types & Importance Values (Consolidated Doc vs. v3_1 vs. PRD Appendix C.3)
- **Disagreement**: Consolidated Doc uses `Mandatory`/`Preferred`; `v3_1` uses `Mandatory`, `Optional`, `Legacy only` (archived) and `High`/`Medium`/`Low` importance; PRD Section 8.2/8.3 also lists `Preferred`, `Developmental`, and `Critical` importance.
- **Decision**: Follow PRD Appendix C.3: allow `Mandatory`, `Preferred`, `Optional`, `Developmental`, and `Legacy only` (archived-only) for requirement type, and `Critical`, `High`, `Medium`, `Low` for importance, importing `v3_1` values verbatim.

### 6. Trend Labels, Confidence & Evidence Status (v3_1 Workbook vs. PRD Module 18)
- **Disagreement**: `v3_1` uses `Current`, `Emerging`, `Declining`, `Archived` with numeric confidence (`0.50`–`0.76` active, `0.60`–`0.85` archived) and explicitly flags all trends as AI-assessed / knowledge-based with blank evidence fields. PRD Module 18 uses `Emerging`, `Growing`, `Stable`, `Declining`, `High`/`Medium`/`Low` confidence bands, and "Evidence before direction".
- **Decision**: Store `v3_1` trend labels and numeric confidence verbatim, enforce `lifecycle_status = 'Archived'` iff `skill_trend = 'Archived'`, set `evidence_status = 'Unverified'` on imported trends, and display `"Unverified, knowledge-based"` + numeric confidence in API responses and UI.

### 7. Derived Skill Status & Data-Quality Warnings (Consolidated Doc vs. v3_1 / PRD)
- **Disagreement**: Consolidated Doc emits warnings for unresolved `Resp. ref` sequences and missing descriptors. `v3_1` replaces `Role_Responsibilities` with generic `FCPR_Provisional` placeholders and derives skill status (`Active` vs. `Archived (all roles)` for `S053`–`S057`).
- **Decision**: Derive skill status dynamically from `role_skill_mappings` (never persisted as an independent mutable truth), surface `FCPR_Provisional` items tagged `"Provisional"`, and report provisional responsibilities and unverified trend evidence in role `data_quality_warnings`.

### 8. Auth Roles & `archive:read` Permission (PRD Section 27 vs. Prompt)
- **Disagreement**: PRD Section 27 lists 6 personas (`Platform Administrator`, `HR Administrator`, `Department Head`, `Manager`, `Employee`, `External Assessor`) and grants `archive:read` to HR Admins and Department Heads (own department). Prompt Section 2 fixes 4 roles: `platform_admin`, `hr_admin`, `manager`, `employee`.
- **Decision**: Implement the 4 fixed JWT roles (`platform_admin`, `hr_admin`, `manager`, `employee`) with organisation-scoped authorisation. Grant `archive:read` to `platform_admin` and `hr_admin`; deny `manager` and `employee` with HTTP 403.

### 9. Excel Serial Dates (`Archived_Skills`)
- **Disagreement**: `Archived_Skills` stores `Archived On` as Excel serial `46326` (`2026-10-31`).
- **Decision**: Reuse and adapt the Consolidated Doc's Excel date conversion helper so serial dates convert deterministically to `datetime.date` (`2026-10-31`).

### 10. Multi-Tenancy & Pixel ID Scope (PRD Section 8.7 vs. v3_1)
- **Disagreement**: PRD Section 8.7 keys mappings by `(organisation_id, pixel_id)` and leaves global `role_id` uniqueness as an open decision; `v3_1` assigns globally unique `R001`–`R036` across 3 companies.
- **Decision**: Include `company_id` on all company-scoped tables, enforce unique `(company_id, role_id, skill_id)` and `pixel_id`, and scope every query/endpoint by the caller's authorised organisation (`platform_admin` can inspect across companies).

### 11. Workbook Filename Note
- The prompt refers to `Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx`. The supplied download (`Role_Skill_Framework_3_Companies_3_Domains_Readable_v3 (1).xlsx`, identical SHA-256 to `...v3.xlsx`) was placed at `/data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx` and verified to contain the exact 12 expected sheets and counts (`268 + 10 = 278`).

