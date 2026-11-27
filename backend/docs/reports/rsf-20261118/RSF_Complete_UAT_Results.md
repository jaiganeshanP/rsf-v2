# Complete UAT results

18 November 2026. The user confirmed the approved **five-level** proficiency framework. Four-level wording in the brief is superseded. No source workbook or original requirement document was edited.

Original TC01–TC18 expectations were read from the actual workbook. They are rerun against fresh PostgreSQL-backed application state, separately from the Python progression fixtures. New SQL-A/B/C/D scenarios use the explicit fixture DB. No historical browser result is represented as a new execution.

| Test ID | Requirement | Input | Expected output | Actual output | Result | Evidence | Defect ID |
|---|---|---|---|---|---|---|---|
| SQL-A | Canonical taxonomy → stored framework/export | SR Python Dev | Same persisted canonical ID and mapped skills in SQL/API/UI/export | Actual browser/API/SQL assertions passed | PASS | sql-browser*.txt; demo-a-*; sql-demo-evidence.json | TAX-01 |
| SQL-B | Verified progression | Python L2 → target L4 | Gap 2, only L3/L4 milestones, saved plan | Actual browser/API/SQL assertions passed | PASS | demo-b-*; saved_progression SQL | PROG-01 |
| SQL-C | Tenant boundary | HR company C002 → C001 fixture | Foreign read/write denied, no role body | Actual browser/API/SQL assertions passed | PASS | demo-c-isolation.* | SEC-01 |
| SQL-D | Workbook import | Valid + incomplete XLSX, repeat import | Explicit errors, confirmation, duplicates, actual DB update | Actual browser/API/SQL assertions passed | PASS | demo-d-*; import_history SQL | IMP-01 |

Original TC11 remains incomplete for new Draft mapping authoring, TC14 for full employee creation UI, TC16 for the global workforce industry-filter workflow. Passing related automation does not turn those missing steps into PASS. Individual unexecuted/blocked steps must remain NOT VERIFIED/BLOCKED; implemented portions are described separately. Full new Draft mapping import rows are explicitly rejected rather than inserted with invalid model fields. Existing active mapping imports now create review proposals and leave published levels unchanged until authorised review.

Earlier SQL browser attempt: 2 passed / 2 failed. The progression check matched hidden tooltip text instead of the visible role heading; it was corrected without reducing API/SQL checks. Re-upload exposed a real file-input reset defect, which was fixed. Final results are appended only after the rerun completes.

Final PostgreSQL SQL-demo browser execution: **4 PASS**, 24.5 seconds (`evidence/sql-browser-final.txt`). These are real Chrome workflows against `rsf_sql_demo_906f5117_test`. SQL-A/B use explicitly synthetic fixture roles because the original workbook contains no Python developer role pair. Exact SQL and returned rows are preserved in `sql-demo-queries.sql` and `sql-demo-evidence.json`.

## Original workbook cases — current PostgreSQL execution

The original TC01–TC18 checks were freshly executed on the real Chrome/Next.js/FastAPI stack with the official workbook in an isolated PostgreSQL database. Evidence: `evidence/browser-release.txt`; the test names map the original cases. The detailed scope and missing steps below remain binding.

| Case | Result | Actual verification / limitation |
|---|---|---|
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

TC05 was newly tested through both sidebar and authorised More menu. Actual browser assertions verified exactly 60 active skills, all five archived skills hidden by default, Python 2 revealed only with Include Archived, nonempty definition and archive history unchanged after reload. Screenshots: `evidence/tc05-active-library.png` and `evidence/tc05-python2-history.png`. No other tenant’s role mapping history was exposed.

Final clean standard browser run on the production build with AUTH-02 fixed: **37 PASS, 2 opt-in skips, zero failures**, 1.5 minutes (`evidence/browser-clean.txt`). This supersedes the earlier complete browser runs. All original TC01–TC18 assertions and their documented PARTIAL limitations were rerun; TC05 again passed through sidebar and More. Opt-in Skill Library scenarios run separately to avoid altering the official skill-count fixture before TC05.

Final verification: standard Chrome 37 PASS; opt-in Skill Library 2 PASS (including session interruption/reload, CSV/Excel, export and rollback); SQL-A/B/C/D 4 PASS on the final build, 16.3 seconds. Evidence: `browser-clean.txt`, `skill-library-extra-verified.txt`, `sql-browser-release.txt`. Final read-only returned rows are in `sql-demo-evidence.json`. Earlier failed attempts are retained and superseded by these executions.
