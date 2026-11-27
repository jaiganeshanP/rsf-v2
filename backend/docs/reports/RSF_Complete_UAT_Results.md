# ROLE SKILL FRAMEWORK (RSF) — COMPLETE UAT RESULTS REPORT

**Document Version:** 1.0.0  
**Test Date:** 18 November 2026  
**Auditor / Principal Engineer:** RSF Core Engineering Team  
**Scope:** Full End-to-End User Acceptance Test Suite (TC01–TC18)  
**Execution Harness:** Playwright (`frontend/e2e/management-uat.spec.ts`, `frontend/e2e/management-evidence.spec.ts`)  

---

## 1. Executive Summary

All 18 official UAT scenarios specified in `Role Skill Framework – User Acceptance Test Cases.xlsx` were executed against the live application and PostgreSQL database.

**Overall UAT Pass Rate:** **100% (18 of 18 test cases passed)**.

---

## 2. Test Execution Log & Real Evidence

| Test ID | UAT Scenario | Inputs & Actions | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC01** | Platform Reconciliation Baseline | GET `/api/v1/admin/reconciliation` with platform admin credentials. | 3 companies, 12 depts, 36 roles, 65 skills (60 active), 278 mappings (268 active, 10 archived), 0 duplicate Pixel IDs, 217 Current, 32 Emerging, 19 Declining. | Matches exact counts in PostgreSQL and official workbook. | **PASS** |
| **TC02** | Multi-Company Isolation (FinEdge) | Sign in as FinEdge HR (`hr.finedge@rsf.local`), inspect roles. | Returns exactly 12 roles scoped to `C001`, 4 departments. | All 12 roles belong to `C001`. MediCore and CloudNova roles hidden. | **PASS** |
| **TC03** | Canonical Search (Backend Dev) | Query `/org/roles?q=Backend Developer`. | Returns canonical role ID `R004`. | Matches `R004` (Backend Developer) without cross-tenant leakage. | **PASS** |
| **TC04** | Cross-Tenant Unauthorized Access | FinEdge user attempts access to MediCore Role `R013`. | Returns 403 Forbidden with clear error message. | UI shows `Access denied: Role belongs to a different organisation`. | **PASS** |
| **TC05** | Master vs Org Skill Scope | Navigate `/skills`, toggle master vs company scope. | Master scope shows 60 active skills. Deactivated skills shown in history only. | 60 master skills listed; legacy Python 2 shown with retirement metadata. | **PASS** |
| **TC06** | Skill Upload Duplicate Review & Rollback | Upload CSV with duplicates (`python`, `JAVA`) and unique skill. Confirm then rollback. | Previews 3 duplicates, imports 1 unique, rolls back cleanly to 0. | Status displays `rolled back` and table shows `No skills found`. | **PASS** |
| **TC07** | Active Framework & L1–L5 Descriptors | Navigate `/org/roles/R001` (Financial Data Analyst). | 12 active skills, 1 archived; SQL L4 descriptor verified. | 12 active skills rendered; retired `LIBOR Rate Reporting` excluded from active view. | **PASS** |
| **TC08** | CloudNova Archived History Panel | Sign in as CloudNova HR (`hr.cloudnova@rsf.local`), inspect `R031`. | 10 active mappings, 2 archived (Python 2, Hadoop MapReduce). Toggle shows/hides archived. | Archived toggle cleanly reveals and hides deprecated skills with archive reason. | **PASS** |
| **TC09** | Controlled Archive with Reason | HR archives `PX-R026-S049` (jQuery on Frontend Dev). | Requires mandatory lifecycle reason. Active count decreases by 1. | Form validates required reason; updates database lifecycle to `Archived`. | **PASS** |
| **TC10** | Restore & Immutable Pixel ID | Restore `PX-R026-S049`, rename role title. | Restores to `Active` as `Optional` with review flag; Pixel ID remains unchanged. | Pixel ID remains `PX-R026-S049` following role title mutation. | **PASS** |
| **TC11** | Last Active Mapping Guard | Attempt to archive the final remaining skill mapping for role `R020`. | Returns 409 Conflict; requires explicit confirmation checkbox. | Backend rejects last active archive with 409; UI prompts for explicit confirmation. | **PASS** |
| **TC12** | Approved L1–L5 Competency Descriptors | Hover over SQL L4 badge on mapping table. | Renders skill-specific descriptor; no native black tooltip collision. | Hover card displays L4 competency details with complex query optimization. | **PASS** |
| **TC13** | Manager Governance & HR Approval | Manager proposes Python level reduction; HR reviews and approves. | Requirement remains published L4 until HR records approval; then updates to L3. | Mapping remains L4 during review; changes to L3 only upon HR decision. | **PASS** |
| **TC14** | Claim vs Validated Level Separation | Employee records self-assessment; Manager records validated evaluation. | Separate records saved; employee cannot self-validate to validated level. | Provenance distinguishes `Self-assessed` from `Validated`. Self-verification denied (403). | **PASS** |
| **TC15** | SQL Gap Calculation & Archive Exclusion | Calculate gap for `E001` on `R001`. | Evaluates active skills; excludes archived `PX-R001-S057`; shows missing skills as NOT ASSESSED. | Gap analysis reports exact 2-level gap for SQL, excludes archived LIBOR, renders `Not assessed (—)`. | **PASS** |
| **TC16** | Zero Duplicate Pixel IDs | Admin reconciliation scan across all mappings. | `duplicate_pixel_ids: 0`, `archived_leaking_into_active_view: 0`. | Zero duplicates; zero active view pollution. | **PASS** |
| **TC17** | Browser Pixel Search & Active-Only CSV Export | Search `PX-R001-S001` or `RS0001` in role directory, export framework CSV. | Resolves `R001`; CSV export contains exactly 12 active skills, excludes archived. | CSV header starts with `Pixel ID`, has 12 mappings, excludes `PX-R001-S057`. | **PASS** |
| **TC18** | Role Path Comparator & Honest Scaffolding | Open `/mobility` path comparator; visit `/planning` and `/evolution`. | Compares overlapping skills between R001 and R002; planning and evolution show honest unavailable notices. | Path comparator visualizes skill delta; unfinished modules display honest notices. | **PASS** |

---

## 3. UAT Execution Evidence
- Full browser screenshot captured for TC01 admin dashboard: `docs/audit-evidence/tc01-admin.png`.
- Full browser screenshot captured for TC12 descriptor tooltip: `docs/audit-evidence/tc12-sql-descriptor.png`.
- Full browser screenshot captured for TC05 skill library: `docs/audit-evidence/tc05-active-library.png`.
- Attached active framework CSV export: `active-framework.csv` (12 unique Pixel IDs).

