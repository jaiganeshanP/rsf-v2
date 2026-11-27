# Role Skill Framework manual UAT guide

Use a disposable PostgreSQL database loaded from the v3.1 reference workbook. Set up test accounts via the existing demo seed. This run used the browser at `http://127.0.0.1:13096` and the API proxy under `/api/v1`. Use your disposable instance's URL if restarting it.

Use the seeded HR accounts for each named organisation, the FinEdge manager or employee for team actions, and a platform administrator for cross-company reconciliation. The local demo accounts are defined in [seed_demo.py](../../../backend/app/seed_demo.py). Use only test credentials and redact tokens from evidence.

Start from a clean fixture for exact counts. Capture TC01–TC08 before mutations. Run TC09 before TC10. Stage R020 only in the isolated fixture for TC11. Restore modified mappings through the approval or lifecycle workflow. Record screenshots under a new evidence directory and write the observed result without overwriting automated evidence. Use PASS, FAIL, BLOCKED or NOT VERIFIED for the human execution fields.

For the full workbook in TC01, point `DATABASE_URL` at a fresh migrated test database and run these commands from `backend`.

```bash
../.venv/bin/python -m app.importer --preview
../.venv/bin/python -m app.importer
```

The full workbook uses the importer CLI. Data management previews separately supported datasets in the browser. The [read-only SQL file](RSF_Database_Verification.sql) has queries grouped by case. Use the relevant query before and after each mutation.

## TC01 — Workbook import and baseline

- **Login role** — Platform admin
- **Preconditions and data** — Fresh migrated disposable database and official v3.1 file
- **Expected result** — Counts 3/12/36/65/60/278/268/10; zero duplicate Pixels and archive leakage. Preview and invalid input leave persisted counts unchanged.
- **Screenshot evidence** — Governance reconciliation and import output
- **API** — Prefix these paths with `/api/v1`. GET /admin/reconciliation; POST /data-management/preview.
- **SQL** — The section labelled TC01 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. On the clean fixture run the full v3.1 preview and confirm that Companies remains empty.
2. Commit the import, then open Governance (/admin) and inspect reconciliation.
3. Open Data management (/data-management) and select Original Job Descriptions separately.
4. In a copy of the workbook remove Archived_Skills and check that the rejected import leaves the previous run and data intact.

**Automated or SQL evidence** — PASS. PostgreSQL returned 3 companies, 12 departments, 36 roles, 65 skills, 60 active skills, 278 mappings, 268 active and 10 archived. Duplicate Pixels and archive leakage were zero. Preview and malformed import left stored records intact.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC02 — FinEdge organisation

- **Login role** — FinEdge HR
- **Preconditions and data** — Official reference fixture
- **Expected result** — Four departments and exactly R001–R012; no MediCore or CloudNova.
- **Screenshot evidence** — Department options and role list
- **API** — Prefix these paths with `/api/v1`. GET /org/companies; GET /org/departments; GET /org/roles.
- **SQL** — The section labelled TC02 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation (/org).
2. Open the department selector.
3. Clear search and filters, then count roles and inspect IDs.

**Automated or SQL evidence** — PASS. FinEdge saw four departments and roles R001–R012 only.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC03 — Tenant isolation

- **Login role** — FinEdge HR
- **Preconditions and data** — Official fixture with MediCore R013
- **Expected result** — Foreign detail and archive requests yield 403/404, foreign search results and export rows are absent.
- **Screenshot evidence** — Denied role, empty search and scoped export
- **API** — Prefix these paths with `/api/v1`. GET /org/roles/R013; GET /org/roles/R013/archived-skills; GET /org/roles?q=R013; GET /data-management/export/role_skill_mappings.
- **SQL** — The section labelled TC03 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open /org/roles/R013 directly.
2. Search for Clinical Data Analyst in Organisation.
3. Try the R013 detail and archived APIs and download the FinEdge mapping export.

**Automated or SQL evidence** — PASS. R013 detail and archive reads returned 403. Scoped direct URL, search and exports did not return its records. The FinEdge export contained only R001–R012.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC04 — Canonical role search

- **Login role** — FinEdge HR
- **Preconditions and data** — Official reference fixture
- **Expected result** — R004 and R002 respectively; department filter narrows results; routes and API report the same canonical role IDs.
- **Screenshot evidence** — Both search results and filtered list
- **API** — Prefix these paths with `/api/v1`. GET /org/roles?q=Backend+Developer; GET /org/roles?q=BI.
- **SQL** — The section labelled TC04 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation (/org), search Backend Developer, open the result, then go back and search BI.
2. Apply and clear the matching department filter.

**Automated or SQL evidence** — PASS. Backend Developer resolved to R004, BI to R002, and the department filter narrowed the results.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC05 — Skill library lifecycle

- **Login role** — FinEdge HR
- **Preconditions and data** — Fresh reference library
- **Expected result** — 60 active; five preserved archived definitions visible only when included, with permitted history.
- **Screenshot evidence** — Active count, archived entries and a history panel
- **API** — Prefix these paths with `/api/v1`. GET /skills.
- **SQL** — The section labelled TC05 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Skill Library (/skills) and read the active count.
2. Enable Include Archived.
3. Search in turn for Python 2, AngularJS (1.x), Hadoop MapReduce, ICD-9-CM Coding and LIBOR Rate Reporting.
4. Open each visible skill detail to inspect the preserved definition and permitted history.

**Automated or SQL evidence** — PASS. The browser showed 60 active skills and hid archived skills by default. Include Archived exposed archived definitions and history. SQL preserved all five reference skills using their exact workbook names and IDs.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC06 — Duplicate skill prevention

- **Login role** — FinEdge HR
- **Preconditions and data** — Existing SQL S001
- **Expected result** — SQL is offered as the existing skill; alias, genuinely different skill and library request choices are explicit. No silent duplicate.
- **Screenshot evidence** — Duplicate prompt and available actions
- **API** — Prefix these paths with `/api/v1`. POST /skills/validate-duplicate; GET /skills/S001; POST /skills/S001/update-request; PUT /skills/{skill_id}.
- **SQL** — The section labelled TC06 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Skill Library (/skills), click Create company skill and enter SQL Querying.
2. Wait for the match.
3. Record the four actions and check Save skill is disabled.
4. Use Create a genuinely different skill to clear the name, then enter a distinct name.
5. Retype SQL Querying and choose Add as alias.
6. Confirm that SQL Querying is already an alias for the shared master record.
7. Repeat and choose Request library update, enter a reason and submit.

**Automated or SQL evidence** — PASS. SQL Querying resolved to SQL S001. All four choices appeared and duplicate Save was disabled. The alias action confirmed that SQL Querying already identifies SQL. Distinct entry and governed update actions worked.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC07 — R001 mapping display

- **Login role** — FinEdge HR
- **Preconditions and data** — R001 seeded
- **Expected result** — 12 published rows; PX-R001-S001, Mandatory, L4 Advanced, High; no internal IDs shown.
- **Screenshot evidence** — Active table with SQL and the archived link
- **API** — Prefix these paths with `/api/v1`. GET /org/roles/R001; GET /org/roles/R001/archived-skills.
- **SQL** — The section labelled TC07 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation and select Financial Data Analyst (/org/roles/R001).
2. Locate SQL and expand the archived link separately.

**Automated or SQL evidence** — PASS. R001 showed 12 published mappings. SQL used PX-R001-S001, Mandatory, L4 Advanced and High. Archived rows were reached separately.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC08 — R031 archived mapping read-only

- **Login role** — CloudNova HR
- **Preconditions and data** — R031 seeded
- **Expected result** — 10 active, two read-only archives PX-R031-S053 and PX-R031-S055 dated 2026-10-31 with source reasons.
- **Screenshot evidence** — Expanded archived records
- **API** — Prefix these paths with `/api/v1`. GET /org/roles/R031/archived-skills.
- **SQL** — The section labelled TC08 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open /org/roles/R031.
2. Click the archived link and inspect both rows, then close the section.

**Automated or SQL evidence** — PASS. R031 showed 10 active and two read-only archives. PX-R031-S053 and PX-R031-S055 had reasons and the archived date 2026-10-31.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC09 — Archive mapping

- **Login role** — CloudNova HR
- **Preconditions and data** — R026 with 8 active/1 archived and jQuery active
- **Expected result** — 7 active/2 archived, Legacy only and an audit event with actor, time and both reason fields.
- **Screenshot evidence** — Validation, updated role counts and audit row
- **API** — Prefix these paths with `/api/v1`. POST /org/role-skill-mappings/PX-R026-S049/archive.
- **SQL** — The section labelled TC09 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation setup & reviews (/org/manage).
2. Under Mapping lifecycle enter PX-R026-S049, pick Archive, attempt an empty reason, then select a category and enter a reason.
3. Apply.
4. Inspect /org/roles/R026.

**Automated or SQL evidence** — PASS. The browser rejected an empty archive reason and the successful jQuery archive moved the R026 count from 8/1 to 7/2. PostgreSQL retained lifecycle actor, time and reason.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC10 — Restore and stable identifier

- **Login role** — CloudNova HR
- **Preconditions and data** — Archive from TC09
- **Expected result** — Same Pixel; Active, Optional, Declining and review flag; second audit event; IDs survive rename.
- **Screenshot evidence** — Restored row and lifecycle log
- **API** — Prefix these paths with `/api/v1`. POST /org/role-skill-mappings/PX-R026-S049/restore; PUT /org/roles/R026.
- **SQL** — The section labelled TC10 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. In /org/manage, enter the same Pixel, select Restore, enter a reason and apply.
2. Reopen /org/roles/R026.
3. Use the authorised rename operation in the isolated fixture and requery the same Pixel.

**Automated or SQL evidence** — PASS. Restore retained PX-R026-S049, returned Optional and Declining, and flagged it for review. Separate role and skill renames preserved the Pixel ID.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC11 — Draft withdrawal and final active guard

- **Login role** — MediCore HR
- **Preconditions and data** — R020 in the disposable MediCore fixture. S001 is available in the library and is not published for R020. Stage a second test with a single active R020 mapping by archiving the other three in the isolated fixture.
- **Expected result** — The draft archive attempt yields 409. Withdrawal retains history and never creates a published mapping. The final active archive yields 409 without explicit confirmation.
- **Screenshot evidence** — Confirmation control and denied attempt
- **API** — Prefix these paths with `/api/v1`. GET/POST /org/mapping-drafts; POST /org/mapping-drafts/{draft_id}/withdraw; POST /org/role-skill-mappings/{pixel_id}/archive.
- **SQL** — The section labelled TC11 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation setup & reviews (/org/manage), go to Mapping drafts and fill R020, S001, level, requirement type, importance and reason.
2. Click Save mapping draft.
3. In Mapping lifecycle, enter PX-R020-S001 and try Archive with a category and reason.
4. Return to Mapping drafts and click Withdraw draft.
5. Reopen the R020 published role to check SQL is absent.
6. In the last-active scenario try Archive without checking the last-active confirmation control.
7. Confirm the warning before explicitly checking it and retrying.

**Automated or SQL evidence** — PASS. MediCore saved a draft, received 409 when attempting archive, and withdrew it. The draft never appeared in the published framework. The final-active check required explicit confirmation.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC12 — Five-level proficiency

- **Login role** — FinEdge HR
- **Preconditions and data** — Official proficiency sheet imported
- **Expected result** — Awareness, Foundational, Competent, Advanced and Expert. L4 covers complex tasks, optimisation and guiding others.
- **Screenshot evidence** — SQL tooltip and five-level response
- **API** — Prefix these paths with `/api/v1`. GET /taxonomy/proficiency-levels; GET /org/roles/R001.
- **SQL** — The section labelled TC12 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open /org/roles/R001 and hover or focus the SQL proficiency badge.
2. Inspect all five published definitions via the proficiency API.

**Automated or SQL evidence** — PASS. Five approved levels were present. The SQL L4 tooltip and reference definition included complex tasks, optimisation and guiding others.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC13 — Mapping approval

- **Login role** — FinEdge manager and HR
- **Preconditions and data** — Python PX-R001-S002 published at L4; manager assigned to R001 team
- **Expected result** — Pre-approval L4; post-approval L3; changes, actors and timestamps preserved. Generated framework approval remains separate in Governance.
- **Screenshot evidence** — Proposal, live L4 and published L3
- **API** — Prefix these paths with `/api/v1`. POST /org/mappings/PX-R001-S002/proposals; POST /org/mapping-proposals/{proposal_id}/review.
- **SQL** — The section labelled TC13 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. In /org/manage submit L3 with a reason using Propose mapping change.
2. Check the live role stays L4.
3. Sign in as HR, locate the proposal, select Approve and publish, enter a review reason and Record decision.
4. Recheck mapping and dependent gap.

**Automated or SQL evidence** — PASS. The mapping and dependent employee gap requirement stayed L4 before approval and changed to L3 after the HR decision. Mapping proposals and generated frameworks use separate routes.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC14 — Employee assessment provenance

- **Login role** — FinEdge organisation administrator, the newly created employee and the assigned FinEdge manager
- **Preconditions and data** — A FinEdge organisation administrator on the isolated instance, R001, SQL S001 and manager employee M001
- **Expected result** — Created profile is scoped to R001; self and validated records are separate and retain actors and timestamps.
- **Screenshot evidence** — Profile, owner/manager history and recorded timestamps
- **API** — Prefix these paths with `/api/v1`. POST /org/members; POST /org/assessments; GET /org/employees/{employee_id}/skills/S001/assessments.
- **SQL** — The section labelled TC14 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation setup & reviews (/org/manage), locate Create organisation account, select Employee and check Create a new employee profile.
2. Enter a unique synthetic name, email and password.
3. Choose Financial Data Analyst (R001), enter manager M001 and click Create account.
4. Save the returned Employee ID.
5. Sign in with the new account and visit /org/gaps/{employeeId}/R001.
6. Select SQL S001, level 3 and Submit Assessment.
7. Sign in as the assigned manager and open the same page.
8. Select SQL, level 4, Validated and submit.
9. Click History on the SQL row.

**Automated or SQL evidence** — PASS. The organisation administrator created an R001 employee and assigned M001. The employee recorded SQL L3 and the manager validated L4. PostgreSQL retained both actors and timestamps.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC15 — Published skill gaps

- **Login role** — FinEdge manager
- **Preconditions and data** — R001-required SQL L4 and employee validated SQL L2
- **Expected result** — SQL gap 2, unassessed is null, archived mappings excluded and retired history retained.
- **Screenshot evidence** — SQL gap calculation, unassessed state and history
- **API** — Prefix these paths with `/api/v1`. GET /org/employees/E001/gaps/R001; GET /org/employees/E001/assessments.
- **SQL** — The section labelled TC15 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open /org/gaps/E001/R001.
2. Inspect SQL gap explanation, an unassessed skill and the absence of the archived LIBOR mapping.
3. Open /org/preview/E001 and inspect retired assessment history.

**Automated or SQL evidence** — PASS. The SQL L2 validation against published L4 resulted in gap 2. Unassessed stayed null, archived LIBOR was out of the active gap calculation and its history was retained.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC16 — Workforce intelligence

- **Login role** — Platform admin and FinEdge HR
- **Preconditions and data** — Clean fixture and groups under five
- **Expected result** — 268 active (217/32/19); company totals 93/78/97; 10 archives and 278 total. Workforce metrics separate, scoped and privacy protected.
- **Screenshot evidence** — Reference totals, filter, suppression and downloaded report
- **API** — Prefix these paths with `/api/v1`. GET /admin/reconciliation; GET /intelligence/mapping-inventory; GET /intelligence/summary; GET /intelligence/heatmap; GET /intelligence/pipeline.
- **SQL** — The section labelled TC16 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Governance (/admin) to reconcile reference totals and Workforce intelligence (/intelligence) to see Role-skill mapping inventory.
2. Select Banking & Financial Services and verify only FinEdge remains.
3. Select FinEdge in Organisation for workforce metrics.
4. Check Executive Overview shows suppression for the small workforce group.
5. Open Skill Coverage Heatmap and Mobility Pipeline, then click Export Report and inspect the CSV.

**Automated or SQL evidence** — PASS. SQL produced 268 active mappings split 217/32/19 and company counts 93/78/97. There were 10 archives and 278 total. Chrome verified the industry filter, dashboard tabs, workforce suppression and CSV download.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC17 — Crosswalk and exports

- **Login role** — FinEdge HR and platform admin
- **Preconditions and data** — Reference fixture and permitted export sessions
- **Expected result** — Same SQL mapping; Pixel ID in column one, valid CSV/XLSX, active rows only and tenant-scoped HR export.
- **Screenshot evidence** — Search results and opened CSV and Excel files
- **API** — Prefix these paths with `/api/v1`. GET /org/role-skill-mappings/{identifier}; GET /data-management/export/role_skill_mappings.
- **SQL** — The section labelled TC17 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Organisation (/org) as FinEdge HR.
2. Search PX-R001-S001 and then RS0001 and compare the displayed role.
3. Open the mapping API for each identifier to confirm SQL.
4. Clear the search, click Export active mappings (CSV) and Export active mappings (XLSX), then open both files.
5. Repeat as platform admin for the global export.

**Automated or SQL evidence** — PASS. RS0001 and PX-R001-S001 resolved to the same SQL mapping. Both CSV and Excel opened, with Pixel ID in column one. FinEdge received 93 and platform admin received 268 active rows.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

## TC18 — Advanced modules

- **Login role** — FinEdge HR
- **Preconditions and data** — R001 and R002 published
- **Expected result** — Comparison uses published data. Unsupported planning/evolution actions display honest availability status without artificial forecasts.
- **Screenshot evidence** — Comparison and both module status screens
- **API** — Prefix these paths with `/api/v1`. GET /org/roles; GET /mobility/compare?source_role_id=R001&target_role_id=R002; no end-user planning/evolution route.
- **SQL** — The section labelled TC18 in [RSF_Database_Verification.sql](RSF_Database_Verification.sql).

### Browser steps

1. Open Career mobility (/mobility), click Path Comparator and select R001 and R002.
2. Open Workforce planning (/planning) and attempt a 12-month plan.
3. Open Framework evolution (/evolution) and attempt to view a skill trend.

**Automated or SQL evidence** — BLOCKED. The comparator displayed real published overlap for R001 and R002. The planning and evolution pages displayed their unavailable status.

**Manual actual result** — ____________________  
**Manual status** — NOT VERIFIED  
**Screenshot location** — ____________________

