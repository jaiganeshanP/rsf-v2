> Current audit: TC05 was rerun in actual Chrome on 18 November 2026 against the compiled isolated application (frontend 3006, backend 8014). PASS evidence: `audit-evidence/acceptance-browser.txt`, 13 passed / zero failed. Current FinEdge HR sees the retained master archive status/definition; CloudNova role-level Pixel IDs are protected by tenant scope. The historical 17 November screenshots below predate this privacy correction and do not establish current cross-tenant access policy.

# M03 Skill Library / TC05

Verified 17 November 2026 in actual Chrome, using Playwright against http://localhost:3000 and the local PostgreSQL-backed API. Login: FinEdge HR Admin (`hr.finedge@rsf.local`). No mocked API responses.

**TC05: PASS** — marked only after the complete browser test passed.

- Sidebar → Skill Library and More → Skill Library both open `/skills`.
- Default Master library view: 60 active rows; Include Archived is unchecked.
- The five archived skills are absent by default. Searching Python 2 returns no results.
- Include Archived reveals Python 2 as Archived (all roles), with 0 active and 2 archived mappings.
- Definition: “Write and maintain code in Python 2, which reached end of life in January 2020.”
- Current history preserves master archive status and definition after reload. Original mapping IDs, archive dates and reasons remain stored and visible to the authorised company/platform administrator; FinEdge HR cannot read CloudNova mapping history.
- Clearing search with Include Archived enabled gives 65 rows, including all five archived skills. The workbook spelling is AngularJS (1.x).
- My organisation view separately derives FinEdge status from company C001 mappings: 36 active skills. The master sample’s 60 is an aggregate count, not FinEdge’s organisation count.

## Implementation

Previously `/data-management` only provided generic import/export tooling; there was no M03 page or documented `/api/v1/skills` API. Added `/skills`, permission-controlled sidebar and More entries, authenticated list/detail/filter APIs, synonym search, separate mapping counts, retained mapping and version history, CSV/Excel import/export, company skill creation/editing, related/parent skill metadata, cycle validation, duplicate checks, and pending library update requests. HR edits cannot overwrite global definitions. Metadata migration: `0015_skill_library` (applied locally).

The 60/65 figures are derived from stored mappings; no data was changed to force the expected sample counts. Archived definitions and mappings are read in place.

## Evidence

- Browser test: `frontend/e2e/skill-library.spec.ts`
- Browser result: [m03-browser-test-output.txt](m03-browser-test-output.txt)
- [Default library screenshot](m03-evidence/tc05-active-library.png)
- [Python 2 definition and history screenshot](m03-evidence/tc05-python2-history.png)
- API regression checks: `backend/tests/test_skill_library.py`
- Atomic import / alias / company isolation checks: `backend/tests/test_skill_library_import.py`
- [API output](m03-api-test-output.txt), [import output](m03-import-test-output.txt), [TypeScript output](m03-typecheck-output.txt)

TC05’s browser PASS does not certify every wider PRD workflow. Pending library update requests are recorded for review; they do not automatically change or create global skills.
