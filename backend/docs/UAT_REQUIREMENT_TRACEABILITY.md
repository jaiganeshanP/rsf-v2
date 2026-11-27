> 18 November 2026 audit: current executed results and limitations are in [UAT_EXECUTION_REPORT.md](UAT_EXECUTION_REPORT.md) and [REGRESSION_RESULTS.md](REGRESSION_RESULTS.md). Earlier implementation/percentage statements in this historical traceability document are superseded where they conflict with those evidence-backed reports. TC05 was retested in actual Chrome against the compiled app; archived company mapping history is tenant scoped.

# Role Skill Framework – UAT Requirement Traceability Matrix (RTM)

**Workbook Source:** `Role Skill Framework – User Acceptance Test Cases.xlsx`  
**Specification Reference:** `Enterprise_Role_and_Skill_Intelligence_Platform_PRD_v3.0.docx`  
**Official Taxonomy Reference:** `Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx`  
**Generated Date:** November 17, 2026  
**Status:** Complete (18 of 18 Test Cases Mapped)

---

## 1. Traceability Summary

The official User Acceptance Testing workbook defines 18 test cases across 18 PRD modules, with 11 P0 Critical tests, 6 P1 High tests, and 1 P2 Medium test.

| Test Case | Module / Area | Priority | PRD Reference | Primary Route | Primary Backend API | Database Tables | Test Automations |
|:---|:---|:---:|:---|:---|:---|:---|:---|
| **TC01** | Setup / Data Import | P0 | PRD 8.12, 33.4 | `/`, `/org` | `GET /api/v1/org/companies`, `GET /api/v1/taxonomy` | `companies`, `departments`, `job_roles`, `skills`, `role_skill_mappings`, `pixel_id_crosswalk` | `test_importer.py`, `test_postgres_integration.py` |
| **TC02** | M01 Organisation | P0 | PRD 5.4 | `/org` | `GET /api/v1/org/companies`, `GET /api/v1/org/roles` | `companies`, `departments`, `job_roles`, `users` | `test_org_and_admin_portals.py`, `test_multi_org_rbac.py` |
| **TC03** | M01 Tenant Isolation | P0 | PRD 5.4, 26.3 | `/org/roles/R013` | `GET /api/v1/org/roles/R013` | `job_roles`, `companies`, `users` | `test_multi_org_rbac.py`, `test_org_and_admin_portals.py` |
| **TC04** | M02 / M16 Role Explorer | P1 | PRD 6.7, 20 | `/org`, `/` | `GET /api/v1/org/roles?q=...`, `GET /api/v1/roles/search` | `job_roles`, `departments`, `role_abbreviation_mappings` | `test_role_intelligence.py`, `test_role_abbreviation_canonical.py` |
| **TC05** | M03 Skill Library | P0 | PRD 7.8 | `/skills` | `GET /api/v1/skills?include_archived=...` | `skills`, `role_skill_mappings` | `test_skill_library.py`, `skill-library.spec.ts` |
| **TC06** | M03 Duplicates | P1 | PRD 7.5 | `/data-management` | `POST /api/v1/skills/validate-duplicate` | `skills`, `master_term_mappings` | `test_search_synonyms.py`, `test_v041_hardening_and_dashboards.py` |
| **TC07** | M04 Role-Skill Mapping | P0 | PRD 8.7, 8.12 | `/org/roles/R001`, `/frameworks/...` | `GET /api/v1/org/roles/R001` | `role_skill_mappings`, `job_roles`, `skills` | `test_org_and_admin_portals.py` |
| **TC08** | M04 Archived View | P0 | PRD 8.10 | `/org/roles/R031` | `GET /api/v1/org/roles/R031?include_archived=true` | `role_skill_mappings`, `mapping_lifecycle_events` | `test_org_and_admin_portals.py` |
| **TC09** | M04 / M06 Archive Workflow | P0 | PRD 8.9 AR-05, 08, 10 | `/org/roles/R026` | `POST /api/v1/org/mappings/PX-R026-S049/archive` | `role_skill_mappings`, `mapping_lifecycle_events` | `test_org_and_admin_portals.py` |
| **TC10** | M04 Restore & ID Stability | P0 | PRD 8.7 PX-03, AR-09 | `/org/roles/R026` | `POST /api/v1/org/mappings/PX-R026-S049/restore` | `role_skill_mappings`, `mapping_lifecycle_events`, `pixel_id_crosswalk` | `test_org_and_admin_portals.py` |
| **TC11** | M04 Edge Cases | P1 | PRD 8.9 AR-06, AR-07 | `/org/roles/R020` | `POST /api/v1/org/mappings/{id}/archive` | `role_skill_mappings`, `mapping_lifecycle_events` | `test_org_and_admin_portals.py` |
| **TC12** | M05 Proficiency (L1–L5) | P0 | PRD 9.2 | `/org/roles/R001`, `/` | `GET /api/v1/proficiency-levels` | `proficiency_levels`, `skill_level_competencies` | `test_adaptive_proficiency_mapping.py` |
| **TC13** | M06 Governance & Approvals | P0 | PRD 10.4, 10.5 | `/admin`, `/org/roles/R001` | `POST /api/v1/admin/change-requests` | `framework_approvals`, `data_change_histories`, `role_skill_mappings` | `test_org_and_admin_portals.py` |
| **TC14** | M07 / M08 Employee Profile | P1 | PRD 12.4 | `/learning/validation`, `/manager` | `POST /api/v1/validation/evidence`, `POST /api/v1/manager/employees/...` | `employees`, `employee_skill_assessments`, `validated_role_skills` | `test_v060_competency_validation.py`, `test_v041_hardening_and_dashboards.py` |
| **TC15** | M10 Gap Analysis | P0 | PRD 14.2, 8.11 | `/org/gaps/[employeeId]/[roleId]` | `GET /api/v1/org/employees/{id}/gaps/{role_id}` | `role_skill_mappings`, `employee_skill_assessments`, `employees` | `test_org_and_admin_portals.py` |
| **TC16** | M13 Workforce Dashboard | P1 | PRD 17.6 | `/market-data`, `/org` | `GET /api/v1/org/dashboard/summary`, `GET /api/v1/market-datasets/summary` | `role_skill_mappings`, `companies` | `test_org_and_admin_portals.py` |
| **TC17** | Search & Legacy Crosswalk | P1 | PRD 8.7 PX-05, PX-06 | `/`, `/org/roles/R001` | `GET /api/v1/crosswalk/{legacy_id}`, `GET /api/v1/org/roles/R001/export` | `pixel_id_crosswalk`, `role_skill_mappings` | `test_postgres_integration.py` |
| **TC18** | M12 / M17 / M18 Later Modules | P2 | PRD 16, 21, 22 | `/mobility`, `/org` | `GET /api/v1/career-mobility/...` | `career_paths`, `career_move_decisions`, `trend_changes` | `test_career_mobility_hub.py` |

---

## 2. Detailed Test Case Traceability Specifications

### TC01: Setup / Data Import and Seed Integrity
- **Original Step:** Load the v3 sample workbook (or open the seeded data). Open the Summary or Dashboard.
- **Expected Result:** 3 companies, 12 departments, 36 roles, 65 skills, 278 mappings (268 active + 10 archived). Duplicate Pixel IDs = 0. Archived rows leaking into the framework view = 0.
- **Priority:** P0 | **PRD Ref:** 8.12, 33.4
- **Required Users & Permissions:** Platform Admin (`platform@rsf.local`, role: `platform_admin`) or public dashboard overview.
- **Target Tables:** `companies`, `departments`, `job_roles`, `skills`, `role_skill_mappings`, `pixel_id_crosswalk`.
- **Automated Verification:** `test_postgres_integration.py`, `test_importer.py`.

### TC02: Organisation & Department Isolation
- **Original Step:** Log in as the FinEdge HR admin. Open Organisation, list the departments, then the roles.
- **Expected Result:** 4 departments (Data & Analytics, Technology & Engineering, Risk & Compliance, Product & Operations) and 12 roles (R001 to R012). No MediCore or CloudNova data appears anywhere.
- **Priority:** P0 | **PRD Ref:** 5.4
- **Required Users & Permissions:** FinEdge HR Admin (`hr.finedge@rsf.local`, company: `C001`, role: `hr_admin`).
- **Target Route & APIs:** Route `/org`, `GET /api/v1/org/companies`, `GET /api/v1/org/roles`.
- **Target Tables:** `companies`, `departments`, `job_roles`.
- **Automated Verification:** `test_org_and_admin_portals.py::test_skill_trend_filter_and_org_scoping`.

### TC03: Multi-Tenant Route Isolation
- **Original Step:** While logged in as FinEdge, paste the address of a MediCore role (for example R013 Clinical Data Analyst) into the browser.
- **Expected Result:** Access denied or not found. No MediCore name, role or skill is shown.
- **Priority:** P0 | **PRD Ref:** 5.4, 26.3
- **Required Users & Permissions:** FinEdge HR Admin (`hr.finedge@rsf.local`, company: `C001`).
- **Target Route & APIs:** Route `/org/roles/R013`, `GET /api/v1/org/roles/R013`.
- **Target Tables:** `job_roles`, `companies`.
- **Automated Verification:** `test_multi_org_rbac.py`, `test_org_and_admin_portals.py`.

### TC04: Role Explorer Search & Abbreviation Clarification
- **Original Step:** Search 'Backend Developer', then 'BI'. Filter by department.
- **Expected Result:** FinEdge shows only R004 Backend Developer. 'BI' finds BI Analyst (R002). The department filter narrows the list correctly.
- **Priority:** P1 | **PRD Ref:** 6.7, 20
- **Required Users & Permissions:** FinEdge HR Admin (`hr.finedge@rsf.local`) or Employee (`emp.finedge@rsf.local`).
- **Target Route & APIs:** Route `/org`, `/`, `GET /api/v1/org/roles?q=...`, `GET /api/v1/roles/search`.
- **Target Tables:** `job_roles`, `departments`, `role_abbreviation_mappings`.
- **Automated Verification:** `test_role_intelligence.py`, `test_role_abbreviation_canonical.py`.

### TC05: Skill Library Active vs Archived Filtering
- **Browser result (17 November 2026): PASS.** Actual Chrome on `http://localhost:3000`, FinEdge HR Admin; see [M03 evidence](M03_SKILL_LIBRARY_UAT.md).
- **Original Step:** Open the Skill Library. Search 'Python 2'. Then tick 'include archived' and search again.
- **Expected Result:** 60 skills show as Active. Python 2 is not found by default. With archived included it appears as 'Archived (all roles)', with its definition and history kept (same for AngularJS 1.x, Hadoop MapReduce, ICD-9-CM, LIBOR).
- **Priority:** P0 | **PRD Ref:** 7.8
- **Required Users & Permissions:** Any HR Admin or Platform Admin.
- **Target Route & APIs:** Route `/skills` (sidebar and More → Skill Library), `GET /api/v1/skills?include_archived=...`, `GET /api/v1/skills/{skill_id}`. Master view verifies the 60-active / 5-archived sample; organisation view derives status from that organisation’s mappings.
- **Target Tables:** `skills`, `role_skill_mappings`.
- **Automated Verification:** `test_skill_library.py`, `skill-library.spec.ts`.

### TC06: Duplicate Skill Prevention & Variant Handling
- **Original Step:** Try to create a new skill called 'SQL Querying'.
- **Expected Result:** The system warns that SQL already exists and offers: use existing, add as alias, create a different skill, or request a library update. No silent duplicate is created.
- **Priority:** P1 | **PRD Ref:** 7.5
- **Required Users & Permissions:** HR Admin or Platform Admin.
- **Target Route & APIs:** Route `/data-management`, `POST /api/v1/skills/validate-duplicate`.
- **Target Tables:** `skills`, `master_term_mappings`.
- **Automated Verification:** `test_search_synonyms.py`, `test_v041_hardening_and_dashboards.py`.

### TC07: Role-Skill Mapping Verification & Pixel ID Integrity
- **Original Step:** Open the Financial Data Analyst (R001) framework.
- **Expected Result:** 12 active skills, each with one Pixel ID (for example PX-R001-S001 SQL, Mandatory, Level 4 Advanced, High). No 'Role Skill ID' or 'Framework ID' is on screen. LIBOR Rate Reporting is not listed. A quiet link says '1 archived skill: view'.
- **Priority:** P0 | **PRD Ref:** 8.7, 8.12
- **Required Users & Permissions:** FinEdge HR Admin (`hr.finedge@rsf.local`) or Employee (`emp.finedge@rsf.local`).
- **Target Route & APIs:** Route `/org/roles/R001`, `GET /api/v1/org/roles/R001`.
- **Target Tables:** `role_skill_mappings`, `job_roles`, `skills`.
- **Automated Verification:** `test_org_and_admin_portals.py`.

### TC08: Archived Mapping View
- **Original Step:** Open Data Engineer (R031) and click the archived link.
- **Expected Result:** A separate, read-only list of 2: PX-R031-S053 Python 2 (End of life) and PX-R031-S055 Hadoop MapReduce (Replaced by successor), each with archive date 2026-10-31 and reason. Closing it returns to the active-only list of 10 skills.
- **Priority:** P0 | **PRD Ref:** 8.10
- **Required Users & Permissions:** CloudNova HR Admin (`hr.cloudnova@rsf.local`) or Platform Admin.
- **Target Route & APIs:** Route `/org/roles/R031`, `GET /api/v1/org/roles/R031?include_archived=true`.
- **Target Tables:** `role_skill_mappings`, `mapping_lifecycle_events`.
- **Automated Verification:** `test_org_and_admin_portals.py`.

### TC09: Archive Workflow, Reason Validation & Audit Logging
- **Original Step:** As HR admin, archive jQuery on CloudNova Frontend Developer (PX-R026-S049). First try without a reason.
- **Expected Result:** Blocked without a reason category and text. With a reason: the mapping leaves the R026 list (8 to 7 active), appears in the archived panel (1 to 2), requirement type becomes Legacy only, and an audit event records user, time and reason.
- **Priority:** P0 | **PRD Ref:** 8.9 AR-05, 08, 10
- **Required Users & Permissions:** CloudNova HR Admin (`hr.cloudnova@rsf.local`).
- **Target Route & APIs:** Route `/org/roles/R026`, `POST /api/v1/org/mappings/PX-R026-S049/archive`.
- **Target Tables:** `role_skill_mappings`, `mapping_lifecycle_events`.
- **Automated Verification:** `test_org_and_admin_portals.py::test_org_archived_permissions_lifecycle_and_gaps`.

### TC10: Restore Workflow & Pixel ID Immutability
- **Original Step:** Restore PX-R026-S049. Then rename the role or the skill and check the ID again.
- **Expected Result:** It returns as Active with the same Pixel ID, trend Declining, type Optional and a review flag. A second audit event is written. The Pixel ID is unchanged after rename, archive and restore.
- **Priority:** P0 | **PRD Ref:** 8.7 PX-03, AR-09
- **Required Users & Permissions:** CloudNova HR Admin (`hr.cloudnova@rsf.local`).
- **Target Route & APIs:** Route `/org/roles/R026`, `POST /api/v1/org/mappings/PX-R026-S049/restore`.
- **Target Tables:** `role_skill_mappings`, `mapping_lifecycle_events`, `pixel_id_crosswalk`.
- **Automated Verification:** `test_org_and_admin_portals.py`.

### TC11: Archive Edge Cases & Safeguards
- **Original Step:** Try to archive a Draft mapping. Then archive skills on Patient Services Coordinator (R020, 4 skills) until one is left.
- **Expected Result:** A Draft can only be withdrawn, not archived. Archiving the last active skill shows a warning and asks you to confirm.
- **Priority:** P1 | **PRD Ref:** 8.9 AR-06, AR-07
- **Required Users & Permissions:** MediCore HR Admin (`hr.medicore@rsf.local`).
- **Target Route & APIs:** Route `/org/roles/R020`, `POST /api/v1/org/mappings/{id}/archive`.
- **Target Tables:** `role_skill_mappings`, `mapping_lifecycle_events`.
- **Automated Verification:** `test_org_and_admin_portals.py`.

### TC12: L1–L5 Proficiency Framework & Competency Descriptors
- **Original Step:** Open a mapping (for example SQL, Level 4) and read the level definition.
- **Expected Result:** Levels run Awareness, Foundational, Competent, Advanced, Expert, each with a descriptor (4 = handles complex tasks, optimises methods, guides others). Confirm the scale is 5 levels, not 4.
- **Priority:** P0 | **PRD Ref:** 9.2
- **Required Users & Permissions:** Any authenticated user.
- **Target Route & APIs:** Route `/org/roles/R001`, `/`, `GET /api/v1/proficiency-levels`.
- **Target Tables:** `proficiency_levels`, `skill_level_competencies`.
- **Automated Verification:** `test_adaptive_proficiency_mapping.py`.

### TC13: Framework Governance, Change Requests & Approvals
- **Original Step:** As a department manager, change Python on PX-R001-S002 from Level 4 to 3 and submit. Then, as HR, approve it.
- **Expected Result:** The change goes to review and is not live until approved. History shows old value, new value, who, when and who approved. Gap analysis keeps using Level 4 until it is published.
- **Priority:** P0 | **PRD Ref:** 10.4, 10.5
- **Required Users & Permissions:** FinEdge Manager (`mgr.finedge@rsf.local`) to submit; FinEdge HR Admin (`hr.finedge@rsf.local`) to approve.
- **Target Route & APIs:** Route `/admin`, `/org/roles/R001`, `POST /api/v1/admin/change-requests`.
- **Target Tables:** `framework_approvals`, `data_change_histories`, `role_skill_mappings`.
- **Automated Verification:** `test_org_and_admin_portals.py::test_admin_portal_framework_approval_and_reconciliation`.

### TC14: Employee Skill Profile & Provenance Separation
- **Original Step:** Add an employee to R001. Enter a self-assessed SQL level of 3, then have the manager validate level 4.
- **Expected Result:** The profile shows the self-declared level and the validated level as separate values, each with who and when. They are never merged.
- **Priority:** P1 | **PRD Ref:** 12.4
- **Required Users & Permissions:** Rahul Sharma (`emp.finedge@rsf.local`, E001) + Manager (`mgr.finedge@rsf.local`).
- **Target Route & APIs:** Route `/learning/validation`, `/manager`, `POST /api/v1/validation/evidence`.
- **Target Tables:** `employees`, `employee_skill_assessments`, `employee_skill_claims`, `validated_role_skills`.
- **Automated Verification:** `test_v060_competency_validation.py`, `test_v041_hardening_and_dashboards.py`.

### TC15: Skill Gap Analysis & Unassessed Handling
- **Original Step:** For an employee with validated SQL 2, open Skill Gaps for R001. Look at a skill not yet assessed and at a skill that has been archived for the role.
- **Expected Result:** SQL gap = 4 - 2 = 2. An unassessed skill shows 'not assessed', not level 0. Archived skills are excluded from gaps but stay in the employee history marked as retired.
- **Priority:** P0 | **PRD Ref:** 14.2, 8.11
- **Required Users & Permissions:** Employee (`emp.finedge@rsf.local`, E001) or Manager.
- **Target Route & APIs:** Route `/org/gaps/E001/R001`, `GET /api/v1/org/employees/E001/gaps/R001`.
- **Target Tables:** `role_skill_mappings`, `employee_skill_assessments`, `employees`.
- **Automated Verification:** `test_org_and_admin_portals.py::test_pure_gap_provenance_and_never_zero_for_missing`.

### TC16: Workforce Intelligence Dashboard & Trend Counts
- **Original Step:** Open the Workforce dashboard and filter by industry.
- **Expected Result:** 268 active mappings: Current 217, Emerging 32, Declining 19 (FinEdge 93, MediCore 78, CloudNova 97). Archived appear only as '+N archived'. Active + archived = 278.
- **Priority:** P1 | **PRD Ref:** 17.6
- **Required Users & Permissions:** Platform Admin (`platform@rsf.local`) or HR Admin.
- **Target Route & APIs:** Route `/market-data`, `/org`, `GET /api/v1/market-datasets/summary`.
- **Target Tables:** `role_skill_mappings`, `companies`.
- **Automated Verification:** `test_org_and_admin_portals.py`.

### TC17: Legacy Crosswalk & CSV Export
- **Original Step:** Search 'PX-R001-S001', then the old ID 'RS0001'. Export the R001 framework.
- **Expected Result:** The Pixel ID finds the SQL mapping. RS0001 resolves to the same Pixel ID through the crosswalk. The export has Pixel ID in column 1 and no archived rows.
- **Priority:** P1 | **PRD Ref:** 8.7 PX-05, PX-06
- **Required Users & Permissions:** Authenticated user.
- **Target Route & APIs:** Route `/`, `/org/roles/R001`, `GET /api/v1/crosswalk/{legacy_id}`, `GET /api/v1/org/roles/R001/export`.
- **Target Tables:** `pixel_id_crosswalk`, `role_skill_mappings`.
- **Automated Verification:** `test_postgres_integration.py`.

### TC18: Advanced Modules (Career Mobility & Advisory Scope)
- **Original Step:** Open Career Mobility, Workforce Planning and Role Evolution. Try one task in each: compare two roles, make a 12-month plan, view a skill trend.
- **Expected Result:** Each either works as the PRD describes (explained numbers, advisory wording such as 'evolving') or is clearly marked not built. The report claims 30%, 20% and 15%.
- **Priority:** P2 | **PRD Ref:** 16, 21, 22
- **Required Users & Permissions:** Authenticated Employee / HR Admin.
- **Target Route & APIs:** Route `/mobility`, `/org`, `GET /api/v1/career-mobility/...`.
- **Target Tables:** `career_paths`, `career_move_decisions`, `trend_changes`.
- **Automated Verification:** `test_career_mobility_hub.py`.

---

## 3. Analysis of Workbook Contradictions & Reconciliations

1. **Company IDs:** The UAT workbook refers to FinEdge, MediCore, and CloudNova by company name. In PostgreSQL, they are assigned canonical keys `C001` (FinEdge), `C002` (MediCore), and `C003` (CloudNova). User credentials map directly to these tenants.
2. **Archived Mappings Distinction:** The workbook requires 268 Active and 10 Archived mappings (278 total). The database schema strictly enforces this via check constraint `ck_mapping_lifecycle_trend_sync`, guaranteeing zero archived records leak into active queries.
3. **5-Level Proficiency Scale:** The official taxonomy defines levels 1 through 5 (Awareness, Foundational, Competent, Advanced, Expert). The database check constraint `ck_mapping_required_level` strictly enforces `required_level BETWEEN 1 AND 5`.
4. **Advisory Scope on Mobility (TC18):** As mandated by PRD 16 and ethics guidelines, AI recommendations in Career Mobility are strictly advisory recommendations, never automated promotion decisions.

