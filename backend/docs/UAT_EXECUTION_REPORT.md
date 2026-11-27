# Original UAT execution report

18 November 2026. Source: `data/Role Skill Framework – User Acceptance Test Cases.xlsx`, all TC01–TC18 read from the workbook. Test expectations were not replaced with prior completion claims.

Actual Chrome was driven by Playwright against compiled Next.js frontend `127.0.0.1:3006` and real FastAPI `127.0.0.1:8014`. A disposable SQLite database was loaded from the unchanged official workbook; API responses were not mocked. The entire backend also uses an independently migrated PostgreSQL test database. User-owned port 8000 was preserved. Independent company registration and archive/restore change only audit DB records.

Targeted browser command:

```sh
E2E_BASE_URL=http://127.0.0.1:3006 npx playwright test e2e/management-uat.spec.ts e2e/skill-library.spec.ts --reporter=line
```

Result: **13 browser tests passed**, `audit-evidence/acceptance-browser.txt`. Several tests group original cases. A passed grouped automation does not erase missing steps in an original UAT case. Extended descriptor, retired-history and CSV-download checks are separately recorded. The source UAT workbook was not edited.

| Case | Result | Actual verification / limitation |
|---|---|---|---|
| TC01 | PASS | Opened seeded admin dashboard in Chrome. 3 companies, 12 departments, 36 roles, 65 skills, 278 mappings, 268 active, 10 archived; zero duplicate Pixel IDs/archive leakage. Real workbook import also exercised by backend tests. |
| TC02 | PASS | FinEdge HR login; 4 own departments, 12 own roles; scoped page/API. |
| TC03 | PASS | Browser direct R013 navigation denied; no Clinical Data Analyst heading or MediCore role body. Backend cross-tenant tests cover additional resource mutations. |
| TC04 | PASS | Backend Developer returns only R004; BI returns R002; actual department filter narrows FinEdge page. |
| TC05 | **PASS — actual browser** | Sidebar and More open `/skills`; 60 active rows; all 5 archived hidden by default. Python 2 appears only with Include Archived; original definition and permitted archive history unchanged after reload. Master/shared visibility does not expose another company's mapping history. |
| TC06 | PASS | Manual SQL Querying duplicate review; Python/Java/archived Python 2 flagged in CSV preview; no premature insert; one new generated canonical ID after confirm; integrity-safe rollback. Excel and concurrent confirmation checks also covered in backend tests. |
| TC07 | PASS | R001 12 active, 1 archived; SQL L4; LIBOR excluded; archived indicator present. |
| TC08 | PASS | CloudNova HR opens R031; 10 active; explicitly opens 2 archived records with original IDs/date; closes panel. |
| TC09 | PASS | Empty reason blocked; archive jQuery with reason; role count falls and archived count rises; backend audit/lifecycle tests verify append-only previous values. |
| TC10 | PASS | Restore same Pixel ID with Optional/Declining/review defaults; authorised rename leaves Pixel ID unchanged. |
| TC11 | PARTIAL | Real R020 last-active operation rejected without confirmation; browser presents unchecked explicit confirmation. Published-only archive guard exists. Full new Draft mapping creation/withdrawal UI is missing; proposal withdrawal is not equivalent to mapping Draft workflow. |
| TC12 | PASS | Approved 5-level source labels/SQL competency data retained; R001 SQL L4 visible. Extended test explicitly hovers the mapping descriptor. Do not infer configurable company scales from this test. |
| TC13 | PASS | Assigned manager proposes Python L4→L3, published stays L4; HR approves in browser; published becomes L3. Backend audit asserts before/after/actor; official L4 restored through approval. |
| TC14 | PARTIAL | Browser-session API creates self SQL 3, denies employee self-validation, manager validates 4; both provenance records retained with assessor. Full end-user Add Employee to R001 workflow is missing, so original case is not fully passed. |
| TC15 | PASS | Browser SQL validated 2 yields required 4 minus 2 = gap 2; unassessed remains null; archived mappings absent; gap page displays Not assessed. Extended test checks retained retired employee history. |
| TC16 | PARTIAL | Global active trends reconcile 217/32/19 and company totals 93/78/97 in reference inventory/admin reconciliation. Authorised company dashboard covered separately. Original global workforce dashboard industry-filter interaction is not fully implemented/verified. |
| TC17 | PASS | Pixel and RS0001 resolve to same mapping; backend export preserves first Pixel column and active-only rows. Extended test executes browser searches and authenticated CSV download. |
| TC18 | PASS for the original disclosure criterion | Actual browser compares R001/R002. Planning and Evolution explicitly say Not built, which the original UAT permits. This earns no completion credit for M17/M18 or a 12-month planning/evolution task. |

Early attempts and failures remain in `uat-browser-final.txt` (8 passed / 2 failed), `uat-followup.txt` (4 passed / 1 failed) and their artifacts. Initial selectors incorrectly expected a Pixel ID to be a separate text node. Auth layout hydration could discard input; it was corrected. A development browser run also encountered invalid script/resource errors. The compiled-app run passed all 13 targeted tests. These earlier failures were not silently relabelled as passes.

Not certified: full Draft mapping workflow, full employee creation/import lifecycle, global industry-filter dashboard, live external providers, production load/security/retention. Final status requires reading REGRESSION_RESULTS.md as well; passing TC05 does not establish whole-product acceptance.

## Independent reconciliation run

All browser tests mapped to TC01–TC18 passed the assertions in the full-suite run. It included the original browser checks for canonical CHRO/CA, unknown role handling, and independent company registration. The full suite reported 29 passes and four failures elsewhere. The detailed limits in the table above still apply. [Full run output](audit-evidence/reconciliation-playwright.txt) · [Regression report](REGRESSION_REPORT.md)

Extended actual-browser results: TC12 mapping tooltip, TC15 retired employee history and TC17 authenticated CSV download passed in the final `playwright-verified.txt` run (23 passed / zero failures). Original UAT classification: **15 PASS / 3 PARTIAL** (TC11, TC14, TC16). These partial cases are not release acceptance.
