# PostgreSQL-backed SQL demo guide

18 November 2026. The user confirmed the approved **five-level** proficiency framework. Four-level wording in the brief is superseded. No source workbook or original requirement document was edited.

The demonstration uses the actual FastAPI/Next.js application and a separate PostgreSQL database. It does not use mocked API responses or SQLite. Synthetic employee/role records are explicitly authorised isolated fixtures, not new benchmark requirements or genuine market evidence. The official sample and live company data are preserved.

Setup: `backend/scripts/prepare_rsf_sql_demo.py` creates a new `_test` database, migrates it, imports the unchanged workbook, seeds standard demo users and creates `DEMO-JPY`, `DEMO-SPY`, `SQLDEMO-E001`. Secrets are random and stored only in `/private/tmp/rsf-sql-demo-access.json` with mode 0600; reports contain no passwords, tokens or password hashes. Do not print that private file. `demo-environment.json` records the safe database name and ports.

Browser app: http://127.0.0.1:3024; API: http://127.0.0.1:8024. Existing user servers were preserved. A second isolated PostgreSQL database is used for the original UAT counts because SQL demo fixtures intentionally add roles/employees.

1. SQL-A: authorised company HR types SR Python Dev, sees the senior canonical role, generates/retrieves two real fixture mappings, reads the framework and downloads CSV. API, SQL registry and export carry `OFFICIAL-DEMO-SPY` and stable Pixel IDs.
2. SQL-B: fixture employee’s validated Python L2 is compared with target L4. Gap is 2; milestones are L3/L4; L1/L2 are skipped. SQL and UI show the saved learning plan. Missing resources are null rather than invented course links. Task completion alone cannot validate proficiency. CV claims remain suggestions and require confirmation/assessment.
3. SQL-C: a different company HR receives denied read/write responses for the private fixture role; the browser shows denial and no foreign role body.
4. SQL-D: upload the valid workbook and partially incomplete workbook in `evidence/rsf-sql-demo-*.xlsx`. Header aliases map explicitly; absent IDs/industries and unknown roles remain row errors. Preview does not write postings. Confirmation inserts valid rows transactionally. Re-upload reports duplicates. These are test postings, not verified external market statistics.

Run SQL browser checks from frontend: `npx playwright test --config=playwright.sql.config.ts --reporter=line`. Run the read-only capture from backend: `PYTHONPATH=. ../.venv/bin/python scripts/capture_rsf_sql_evidence.py`.

The capture executes 13 SQL SELECTs inside a PostgreSQL READ ONLY transaction: canonical/alias/seniority lookup, role skills and proficiency, employee evidence, target gaps, company ownership, saved plan items, import history, resolution audit, saved frameworks and migration version. Exact statements/returned rows: `evidence/sql-demo-queries.sql`, `evidence/sql-demo-evidence.json`. API evidence is `demo-a-role-api.json`, `demo-b-gap-api.json`, `demo-b-roadmap-api.json`, `demo-c-isolation.json`, `demo-d-history-api.json`; screenshots and CSV share those scenario prefixes. See UAT results for actual PASS/FAIL, not an inferred outcome from this guide.

Recorded demonstration result: all four SQL scenarios passed in actual Chrome (24.5 seconds). Repeating SQL-D against the same fixture database requires rolling back its prior test import through the audited import API or preparing a fresh isolated database; its initial insert assertions intentionally do not treat an existing duplicate as a new insertion.

Final verification: standard Chrome 37 PASS; opt-in Skill Library 2 PASS (including session interruption/reload, CSV/Excel, export and rollback); SQL-A/B/C/D 4 PASS on the final build, 16.3 seconds. Evidence: `browser-clean.txt`, `skill-library-extra-verified.txt`, `sql-browser-release.txt`. Final read-only returned rows are in `sql-demo-evidence.json`. Earlier failed attempts are retained and superseded by these executions.
