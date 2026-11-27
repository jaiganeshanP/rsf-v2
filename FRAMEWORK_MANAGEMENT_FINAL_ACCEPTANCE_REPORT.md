# Framework Management final acceptance report

**27 November 2026 · Local verification · Acceptance remains open**

The complete-company workbook passed the focused import, approval, publication, and retrieval checks. The product-wide regression gates are tracked below. All migrations, test data, and browser runs were local.

## Database backup and migration

- Main database was PostgreSQL 19 `roleskillmap`, schema `public`, at revision `0041_employee_availability_status`. Reviewed and applied `0042_framework_import_scope`, followed by `0043_company_framework_review`, which adds a foreign-key-backed workbook target to the existing mapping review table.
- The pre-migration custom-format archive contains the application’s `public` schema. File `%TEMP%\rsf-roleskillmap-before-0042-20261127-100628.dump` is 1,351,056 bytes. SHA-256 is `95ED63D58D495939FADF103F19049425D7A7283DB04C30FD14698352D825121F`.
- Verified the archive inventory and full decoding, then restored it transactionally to a separate PostgreSQL cluster on loopback. The restored data was at revision `0041_employee_availability_status` and matched the pre-migration counts below. The restore used the target's pre-existing empty `public` schema.
- Before and after each migration, compared counts and ordered row hashes, excluding only the columns added by that migration. The existing row contents matched. PostgreSQL validated the new foreign keys and the constraint requiring precisely one target per proposal.
- The updated application started successfully. `GET /health` on the main database returned `ok`, `connected`, and migration head `0043_company_framework_review`.

| Existing table | Before and after |
| --- | ---: |
| Companies | 92 |
| Role-skill mappings | 1,198 |
| Import batches | 10 |
| Mapping proposals | 16 |

## Workbook and approval

The **Complete company framework** layout accepts CSV and Excel. The downloadable Excel workbook includes a sample and instructions. Input can describe new or existing departments, roles, responsibilities, skills, L1–L5 proficiency descriptors, assessment criteria, Mandatory and Preferred requirements, required proficiency levels, and existing Pixel IDs. It uses the existing organisation scope, role aliases, and Skill Library canonical identity and duplicate checks. Ambiguous names require a registered ID. Supplied Pixel IDs must match the role and skill in the selected organisation.

New records are staged in the import batch. A reviewer opens the existing organisation mapping queue, can download the resolved review rows, and can publish the entire batch in one transaction or request changes with a reason. `/approvals` routes users to the applicable persisted mapping, generated framework, or library review workspace. Company uploads preserve global skill descriptors and use the Skill Library review process for similar-but-distinct skills. No AI provider or job description is required.

The upload interface supports keyboard browsing and drag-and-drop, measured byte progress, a validation skeleton, animated success and publication feedback, error toasts, and the submitted-versus-skipped summary. Motion is conditional on reduced-motion preference. Publication refreshes role lists, role details, department and role dropdowns, and the import history queries.

## Verification

| Check | Result |
| --- | --- |
| PostgreSQL migration and restore | Passed on the main database and a separate restore cluster. The functional tests used isolated schemas. |
| Framework and RBAC pytest regression | **35 passed**, including the complete workbook approve/reject tests, tenant isolation, maker-checker, all advertised demo persona logins with isolated fixtures, and the explicit support read-access regression. |
| Framework Management Playwright | **2 passed** against FastAPI and PostgreSQL. Covered both template downloads, duplicate handling, errors, drag-and-drop, submission, review, publication, refresh, and retrieval. |
| TypeScript | Passed with `tsc --noEmit --incremental false`. |
| Next.js production build | Passed. |
| Full backend pytest | The final full run with a stable workbook fixture completed in 151 seconds with **529 passed, 56 failed, 6 errors, and 4 skipped**. The six setup errors came from the learning and streak fixtures referencing a missing employee `E001`. Other failures included demo login, live provider, and legacy workflow assertions. A separate focused run passed **24 Ollama regressions**, including the malformed-output cases that previously stalled. |
| Full Playwright | **50 passed, 44 failed, 7 skipped, and 26 did not run** out of 127 tests. The run reached its four-minute limit and also reported two errors outside individual tests. A follow-up exercised **21** missed locations, with **8 passed and 13 failed**. Four individually recovered cases resulted in **3 failures and 1 skip**. One interrupted HR Role Explorer case hard-codes port 3000 and was left out of the isolated follow-up. Other blockers included password-reset fixtures, demo names or logins, and the local Qwen navigation timeout. |

| Module | Published workbook evidence |
| --- | --- |
| Role Explorer and organisation role details | Browser retrieved the new role and rendered its responsibility. The API returned the published Pixel ID and the imported L3 descriptor. |
| Skill Library | Browser test retrieved the company-owned skill and its L3 descriptor. |
| Assessments | PostgreSQL-backed test created an assessment with the imported role and skill, retrieved the imported criteria, and rejected another tenant's attempt to use the skill. |
| Career mobility | The readiness endpoint counted the new target skill, and denied a cross-tenant request. |
| Skill-gap analysis | The gap endpoint returned the published Pixel ID at level 3 for an authorised reviewer. |
| Workforce planning | A new test plan included the published role and its skill demand. |

## PostgreSQL publication evidence

The focused Playwright run recorded batch `IMP-E8BEDB3921` for `C001`, with one accepted requirement, one duplicate, and one mapping inserted. Proposal `MC37991abe294344658d45018ff9` was `Published` at 11:25:23 IST. The retrieved role was `Acceptance Quality Analyst 1795758921403`. PostgreSQL returned Pixel ID `PX-R1e798b0495294754afd99179-CS1d353af1bc8d4ec8ada61dfa7a`, level 3, requirement `Preferred`, and approval status `Published`. The Skill Library metadata contained the L3 descriptor and assessment criteria shown in the workbook. The backend regression also checked that the proposal had two audit entries and that requesting changes left live records untouched.

## Screenshots

![Company workbook validation preview and duplicate count](framework-management-evidence/01-company-framework-preview.png)

![Published proposal after browser refresh](framework-management-evidence/02-review-published-after-refresh.png)

![Published role and responsibilities](framework-management-evidence/03-published-role-framework.png)

## Remaining acceptance gates

The full backend and product-wide browser suites have not passed. The focused checks verified the new workflow, the reported support read issue, and the malformed-output lock fix. The broad browser run did not reach all tests. Wider failures must be resolved or reproduced against a clean baseline before declaring product-wide acceptance.
