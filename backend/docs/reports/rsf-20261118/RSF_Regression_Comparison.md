# Regression comparison

18 November 2026. The approved five-level scale is preserved. Original source documents and workbooks are unchanged.

| Final check | Actual result | Evidence |
|---|---|---|
| Complete backend suite | PASS: 252 tests, 2 warnings, 228.62 seconds | [JUnit](evidence/backend-release.xml), [output](evidence/backend-release.txt) |
| Complete standard Chrome suite | PASS: 37 tests, zero failures, 2 opt-in skips, 1.5 minutes | [output](evidence/browser-clean.txt) |
| Both opt-in Skill Library scenarios | PASS: 2 tests, zero failures, 9.8 seconds | [output](evidence/skill-library-extra-verified.txt) |
| Final PostgreSQL SQL-A/B/C/D browser scenarios | PASS: 4 tests, zero failures, 16.3 seconds | [output](evidence/sql-browser-release.txt) |
| Typecheck | PASS | [output](evidence/typecheck-release.txt) |
| Lint | PASS with unused-variable warnings | [output](evidence/lint-release.txt) |
| Production build with final session fix | PASS | [output](evidence/build-release.txt) |
| Fresh PostgreSQL migration upgrade | PASS through 0022 | [preparation](evidence/browser-clean-preparation.txt) |
| Migration/model parity | FAIL: autogenerate detects schema differences | [output](evidence/migration-parity.txt) |
| API route comparison | Zero removed; 23 added against prior audit | [comparison](evidence/route-comparison.json) |

The full backend runner provisions PostgreSQL for migration/import/integration checks; several individual unit fixtures deliberately use SQLite. The count of 252 does not mean every unit test uses PostgreSQL. Both browser suites and all four SQL demonstrations use the actual PostgreSQL application database, without fabricated API responses. The explicit session-transport regression aborts one session-check request, preserves the token, then reconnects to real APIs to verify import persistence.

Fresh pre-change baseline: 175 backend PASS (`baseline-pytest.txt/.xml`). Earlier 165-pass historical results are not reused as new evidence. The increased count includes new acceptance tests and preserved auth/security/industry tests. It is not a completion percentage.

Commands: backend `PYTHONPATH=. ../.venv/bin/python scripts/run_audit_regression.py` with `AUDIT_JUNIT_PATH` set to the report evidence path. Frontend standard suite: `E2E_BASE_URL=http://127.0.0.1:3024 npx playwright test --reporter=line`. Opt-in: the same base URL plus `RSF_DISPOSABLE_UAT=1`, `UAT_XLSX_PATH` and `UAT_XLSX_SKILL`, running `e2e/skill-library-uat.spec.ts`. SQL scenarios: `npx playwright test --config=playwright.sql.config.ts --reporter=line`. Build uses `NEXT_DIST_DIR=.next-rsf-sql API_PROXY_TARGET=http://127.0.0.1:8024 npm run build`.

Intermediate failures remain in evidence. They exposed duplicate configuration entries, restore-default drift, obsolete auth fixtures, overly broad identity expansion, missing email-provider/settings imports, a broken expiry-test session context, stale UI selectors and session-token deletion after interrupted reload. Corrections retained business assertions, grade distinctions, source identities and negative permission checks. `browser-release.txt` recorded 36 PASS/1 FAIL/2 skips; the final clean run supersedes it. `skill-library-extra-browser.txt` exposed the reload defect; a subsequent assertion needed to distinguish the application alert from Next.js’s announcer. The final opt-in run passes all assertions.

The final build initially warned about disk exhaustion. Only regenerable caches from previous audit builds were removed; source, databases, user server builds and evidence were preserved. The build completed successfully. Original port 8000 remains untouched. The review application is on 3024 with its dedicated backend on 8024.

Source identity: [SHA-256 manifest](evidence/release-source-sha256.json). Original source identity: [document/workbook manifest](evidence/original-source-manifest.json). Machine-readable results: [final-results.json](evidence/final-results.json). OpenAPI and generated TypeScript contracts were regenerated.

Release gates remain open: migration parity, full new Draft mapping authoring, full employee creation lifecycle, global workforce industry filtering, additional approval scope, M17/M18, authentic live provider/licensing evidence and production load/security/recovery tests. Test email delivery does not establish external SMTP inbox delivery. No whole-product readiness or overall completion percentage is claimed.
