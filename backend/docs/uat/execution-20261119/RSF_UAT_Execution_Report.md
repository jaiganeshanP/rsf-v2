# Role Skill Framework UAT execution report

19 November 2026. **17 of 18 cases fully verified (94.4%).** Only cases with evidence for every required check count as PASS. Individual assertions can pass while a case remains open. Browser evidence was collected with Chrome automation. The manual guide retains separate fields for human execution and sign-off.

Audited the PRD v3.0, official [v3.1 workbook](../../../data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx), ORM model, Alembic chain, FastAPI routes, Next.js pages and existing assertion coverage. Earlier reports served as a cross-reference. This report uses current executions and the criteria specified in this brief.

## Executed changes

- Fixed historical backfills that selected columns introduced in a later migration. Preserved existing source IDs. Made the two preexisting indexes safe to encounter at migration 0024 and named the snapshot foreign key used by downgrade.
- Added full-workbook CLI preview and rollback on malformed or failed imports. The role-skill importer and Original Job Descriptions retain separate ingestion paths.
- Added organisation account creation with an optional employee profile, role assignment and manager. Employee self-assessment and manager validation reuse the published gap page and preserve both provenance records.
- Added individual mapping drafts with scoped creation and withdrawal. Archived and published mappings retain their separate lifecycle. The duplicate-skill review offers reuse, alias handling, a distinct name and a governed library update.
- Registered the existing Food Officer identity records during approved taxonomy seeding and returned an explicit unknown result for unregistered matches.
- Added organisation-scoped, active-only mapping downloads in CSV and Excel. Both put Pixel ID first. Added a separate database-backed mapping inventory and industry filter in Workforce Intelligence.
- Applied small-group handling to dashboard summaries, heatmap cohorts and mobility candidate cohorts. Dashboard exports carry the Role Skill Framework name and show suppressed fields explicitly.
- Corrected Skill Library relationship search to query the permitted skill catalog instead of filtering the initial 50 records.
- Fixed browser specs that bypassed the UAT base URL and corrected the password reset selector to match the actual accessible control.

## Case results

| Test | Status | Actual Result | Evidence | Remaining Issue |
|---|---|---|---|---|
| TC01 | PASS | PostgreSQL returned 3 companies, 12 departments, 36 roles, 65 skills, 60 active skills, 278 mappings, 268 active and 10 archived. Duplicate Pixels and archive leakage were zero. Preview and malformed import left stored records intact. | [Baseline SQL](evidence/final-browser/baseline.log), [preview](evidence/browser-preparation.log), [invalid workbook](evidence/workbook-rollback.log) | Workbook preview and transactional rollback are available from the CLI. |
| TC02 | PASS | FinEdge saw four departments and roles R001–R012 only. | [Browser](evidence/final-browser/release-browser.log), [SQL](evidence/final-browser/baseline.log) | — |
| TC03 | PASS | R013 detail and archive reads returned 403. Scoped direct URL, search and exports did not return its records. The FinEdge export contained only R001–R012. | [Browser](evidence/final-browser/release-browser.log), [API and exports](evidence/export-contract.log), [SQL](evidence/final-browser/baseline.log) | — |
| TC04 | PASS | Backend Developer resolved to R004, BI to R002, and the department filter narrowed the results. | [Browser](evidence/final-browser/release-browser.log), [SQL](evidence/final-browser/baseline.log) | — |
| TC05 | PASS | The browser showed 60 active skills and hid archived skills by default. Include Archived exposed archived definitions and history. SQL preserved all five reference skills using their exact workbook names and IDs. | [Browser](evidence/final-browser/release-browser.log), [archived definitions](evidence/final-browser/baseline.log) | — |
| TC06 | PASS | SQL Querying resolved to SQL S001. All four choices appeared and duplicate Save was disabled. The alias action confirmed that SQL Querying already identifies SQL. Distinct entry and governed update actions worked. | [Skill browser](evidence/final-browser/skill-browser.log) · [Import and rollback](evidence/final-browser/release-browser.log) | — |
| TC07 | PASS | R001 showed 12 published mappings. SQL used PX-R001-S001, Mandatory, L4 Advanced and High. Archived rows were reached separately. | [Browser](evidence/final-browser/release-browser.log), [SQL](evidence/final-browser/baseline.log) | — |
| TC08 | PASS | R031 showed 10 active and two read-only archives. PX-R031-S053 and PX-R031-S055 had reasons and the archived date 2026-10-31. | [Browser](evidence/final-browser/release-browser.log), [SQL](evidence/final-browser/baseline.log) | — |
| TC09 | PASS | The browser rejected an empty archive reason and the successful jQuery archive moved the R026 count from 8/1 to 7/2. PostgreSQL retained lifecycle actor, time and reason. | [Browser](evidence/final-browser/release-browser.log), [API](evidence/release-api.log) | — |
| TC10 | PASS | Restore retained PX-R026-S049, returned Optional and Declining, and flagged it for review. Separate role and skill renames preserved the Pixel ID. | [Browser](evidence/final-browser/release-browser.log), [skill rename](evidence/mapping-skill-rename.log) | — |
| TC11 | PASS | MediCore saved a draft, received 409 when attempting archive, and withdrew it. The draft never appeared in the published framework. The final-active check required explicit confirmation. | [Browser](evidence/final-browser/release-browser.log) · [SQL](evidence/final-browser/database-after.log) | — |
| TC12 | PASS | Five approved levels were present. The SQL L4 tooltip and reference definition included complex tasks, optimisation and guiding others. | [Browser](evidence/final-browser/release-browser.log), [descriptors](evidence/final-browser/baseline.log) | — |
| TC13 | PASS | The mapping and dependent employee gap requirement stayed L4 before approval and changed to L3 after the HR decision. Mapping proposals and generated frameworks use separate routes. | [Browser](evidence/final-browser/release-browser.log) | — |
| TC14 | PASS | The organisation administrator created an R001 employee and assigned M001. The employee recorded SQL L3 and the manager validated L4. PostgreSQL retained both actors and timestamps. | [Browser](evidence/targeted-rerun/employee-browser.log) · [Database](evidence/targeted-rerun/database-after.log) · [API assertions](evidence/employee-api-sql.log) | — |
| TC15 | PASS | The SQL L2 validation against published L4 resulted in gap 2. Unassessed stayed null, archived LIBOR was out of the active gap calculation and its history was retained. | [Browser](evidence/final-browser/release-browser.log), [SQL scenario](evidence/sql/browser.log) | — |
| TC16 | PASS | SQL produced 268 active mappings split 217/32/19 and company counts 93/78/97. There were 10 archives and 278 total. Chrome verified the industry filter, dashboard tabs, workforce suppression and CSV download. | [Browser](evidence/final-browser/release-browser.log), [SQL](evidence/final-browser/baseline.log) | — |
| TC17 | PASS | RS0001 and PX-R001-S001 resolved to the same SQL mapping. Both CSV and Excel opened, with Pixel ID in column one. FinEdge received 93 and platform admin received 268 active rows. | [Browser](evidence/final-browser/release-browser.log), [parsed export assertions](evidence/export-contract.log) | — |
| TC18 | BLOCKED | The comparator displayed real published overlap for R001 and R002. The planning and evolution pages displayed their unavailable status. | [Browser](evidence/final-browser/release-browser.log) | A live 12-month plan and an evidence-backed skill-trend view remain unavailable. |

## Related deliverables

- [Test cases CSV](RSF_UAT_Test_Cases.csv)
- [Read-only PostgreSQL queries](RSF_Database_Verification.sql)
- [Automated regression report](RSF_Regression_Report.md)
- [Manual testing guide](RSF_Manual_Testing_Guide.md)
- [Remaining issues](RSF_Remaining_Issues.md)
