# Regression report

Run date: 18 November 2026. Backend integration uses an isolated local PostgreSQL database. The browser suite uses a separate seeded SQLite database and local servers, so browser results do not independently prove PostgreSQL behavior.

| Check | Command and evidence | Result |
|---|---|---|
| Backend pytest and PostgreSQL API integration | From `backend`: `PYTHONPATH=. ../.venv/bin/python scripts/run_audit_regression.py`. [Output](audit-evidence/reconciliation-pytest.txt) | 162 passed, 1 failed, 1 warning. The provenance fixture received HTTP 403 because its manager was not assigned to the employee. The suite includes the live PostgreSQL API integration case. The restricted attempt was denied local TCP access and the permitted retry ran in a fresh database. |
| PostgreSQL migration upgrade | `alembic.command.upgrade(config, "head")` in the regression runner. [Output](audit-evidence/reconciliation-pytest.txt) | Passed through revision 0017 on a fresh database. |
| PostgreSQL schema parity | `alembic.command.current(config)`, then `alembic.command.check(config)` against that migrated database. [Output](audit-evidence/reconciliation-migration-check.txt) | Failed. Revision 0017 is head, but autogenerate detects differences in types, indexes and constraints. |
| TypeScript | From `frontend`: `npm run typecheck`. [Output](audit-evidence/reconciliation-typecheck.txt) | Passed, exit 0. |
| ESLint | From `frontend`: `npm run lint`. [Output](audit-evidence/reconciliation-lint.txt) | Passed with warnings, exit 0. |
| Production build | From `frontend`: `NEXT_DIST_DIR=.next-reconciliation API_PROXY_TARGET=http://127.0.0.1:18382 npm run build`. [Output](audit-evidence/reconciliation-build.txt) | Passed. Optimized build and static page generation completed. |
| Complete Chrome Playwright | From `frontend`: `E2E_BASE_URL=http://127.0.0.1:18383 npm run test:e2e -- --reporter=line --output=/private/tmp/rsf-reconciliation-playwright`. [Output](audit-evidence/reconciliation-playwright.txt) | 29 passed, 4 failed. All 33 ran. |
| Role API probe | FastAPI TestClient against a seed fixture. [Search and resolve](audit-evidence/reconciliation-role-api.txt), [generation](audit-evidence/reconciliation-generation-api.txt) | Search and resolve returned the approved CHRO and CA aliases and requested disambiguation for PM. The fabricated query returned unknown. The exact title Software Developer did not resolve. Electrical Engineer resolved, but generation returned 503 with the configured offline provider. |

The frontend and backend workspace files changed during the run, including assessment and browser test files. The run characterizes the observed execution and does not certify a frozen source snapshot.

The standalone migration command reports schema differences even after a clean upgrade. Any remediation must preserve existing data while aligning models and migrations. No new migration was authored in this pass.

A separate [assessment API probe](audit-evidence/reconciliation-assessment-api.txt) against the later workspace version returned HTTP 200 for sign-in, assignment lookup, launching the assessment and fetching the attempt. This probe did not submit or grade the assessment.

A [focused backend rerun](audit-evidence/reconciliation-pytest-focused.txt) passed all three tests on the later workspace version. It ran the failing assessment-provenance case, the manager direct-report restriction and the live PostgreSQL integration case. The original full-run result remains recorded separately.

## Browser failures

- Employee assessment navigation hit the 60-second test timeout during a development-server run.
- Starting an assigned assessment returned HTTP 500 in the full browser run. The later direct API probe passed launch and attempt retrieval.
- The market map test expected the chart for an empty posting fixture. The page displayed a market-evidence summary and insufficient-data state. The chart workflow still needs a verified posting fixture.
- The mobile sidebar test timed out because the Next.js development overlay intercepted clicks. The separate compiled-app run opened and closed the sidebar, then failed its horizontal-overflow assertion.

## Production follow-up

The independent [focused production run](audit-evidence/reconciliation-playwright-focused.txt) passed employee assessment navigation and the FinEdge department filter and cross-tenant checks. The learner opened an assigned assessment and completed the questions, but final submission returned HTTP 500. At `backend/app/services/assessment_engine.py:914`, elapsed time subtracts SQLite's timezone-naive start timestamp from a timezone-aware submission timestamp. The focused browser result was 2 passed and 1 failed.

The workspace also contains separate later results. The [full PostgreSQL pytest acceptance run](audit-evidence/pytest-acceptance.txt) passed 164 tests. The [compiled-app regression run](audit-evidence/playwright-compiled.txt) passed 17 of 20 remaining tests, and the [compiled-app UAT run](audit-evidence/acceptance-browser.txt) passed 13 tests. These results use different run configurations and should be read independently of the 33-test development run.
