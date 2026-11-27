# Regression results

18 November 2026. All output files are under `docs/audit-evidence`. No unexecuted check is counted as passed.

| Check | Execution/result | Evidence |
|---|---|---|
| Initial full backend suite | 132 passed (1026s), before audit changes | `pytest-baseline-network.txt` |
| Earlier post-fix complete suite | 161 passed, 1 warning (101.73s); superseded by later changes | `pytest-final.xml` timestamp 10:35 |
| Later complete backend suite | 162 passed / 1 failed (512.07s); obsolete manager fixture had no assigned employee. Fixture corrected. | `pytest-final.txt`; do not pair with older XML |
| Final complete backend suite | **165 passed, 1 warning, zero skips/failures (145.72s)**; see `pytest-complete.txt` and `.xml` | Unique isolated PostgreSQL DB per run |
| Focused identity/import/governance/library regressions | 31 passed before final assessment guard additions | `management-current.txt` |
| Frontend typecheck | Passed after build completed; initial concurrent build/typecheck encountered generated-file deletion and was rerun | `typecheck-final.txt` |
| ESLint | Passed with warnings (unused variables/hook dependencies); no errors | `lint-final.txt` |
| Production build | Passed; compiled, typechecked and generated routes with isolated output | `build-final.txt` |
| Targeted compiled-app browser UAT | 13 passed; original case limitations remain explicit | `acceptance-browser.txt` |
| Existing complete remaining browser suite, development app | 13 passed / 7 failed; all 20 applicable scenarios attempted | `playwright-full.txt` |
| Compiled-app browser regression rerun | 17 passed / 3 failed; fixes subsequently applied | `playwright-compiled.txt` |
| Further compiled-app browser regression | 22 passed / 1 mobile overflow failed; all descriptor/history/export extensions passed | `playwright-final.txt` |
| Final complete remaining browser suite | **23 passed (56.3s), zero skipped/failed**, including mobile, descriptor/history/export checks | `playwright-verified.txt` |
| Migration head / fresh upgrades | Existing DB head 0017; fresh PostgreSQL upgrade 0001→0017 exercised | `migration-0017.txt`, final pytest logs |
| Migration/model parity | **FAIL**: existing schema drift. No destructive automatic reconciliation applied | `alembic-check.txt` |
| Source / DB / FK / routes | PASS read-only inventory: unchanged workbook SHA; 3/12/36/65/278/278/5; zero FK orphans and duplicate pairs; no removed API routes | `reference-database-final.json`, `route-integrity-comparison.json` |
| Rollback and identity constraints | Preview/confirm/revalidation/owned rollback tests; new scope/name unique DB constraint; archived references preserved | `test_management_skill_import.py`, migration 0017, final pytest |
| Live LLM, licensed external connectors, load/penetration/backup recovery | NOT RUN / not certified | No substituted mock result reported as real integration |

Commands (run from respective backend/frontend directories):

```sh
PYTHONPATH=. ../.venv/bin/python scripts/run_audit_regression.py
npm run typecheck
npm run lint
API_PROXY_TARGET=http://127.0.0.1:8014 NEXT_DIST_DIR=.next-audit-build npm run build
E2E_BASE_URL=http://127.0.0.1:3006 npx playwright test e2e/management-uat.spec.ts e2e/skill-library.spec.ts --reporter=line
# Remaining suite executed with the already-run UAT test titles excluded, preserving every other scenario.
E2E_BASE_URL=http://127.0.0.1:3006 npx playwright test --grep-invert 'TC01/TC16|TC02/TC03/TC04|TC06:|TC07/TC12/TC17|TC08:|TC09/TC10:|TC13:|TC11 partial|TC14 partial|TC18:|Management regression:|TC05:' --reporter=line
PYTHONPATH=. ../.venv/bin/python scripts/audit_reference.py
../.venv/bin/alembic check
```

The wrapper creates a fresh `_test` PostgreSQL database and imports/seeds there. Browser mutations use disposable SQLite databases. Existing live source/reference records were not reset. Old tests requiring automatic 16-item LSRW, synthetic market postings as real evidence, cross-tenant imports, unassigned manager access or old login redirects were updated to the corrected requirements; coverage was retained through explicit negative checks. Hardcoded saved framework IDs and machine-specific screenshots were removed from E2E fixtures.

A clean unit suite alone is not full regression certification. Schema parity is failed, enterprise workflow gaps remain, and any final browser failures remain blockers. See UAT_EXECUTION_REPORT.md for individual original case status.

Final result: **165 backend tests passed; 36 browser tests passed across the 13 targeted UAT and 23 remaining regression/evidence scenarios; typecheck, lint and production build passed.** Lint reports 25 warnings, and pytest reports one import-rewrite warning. Earlier failures remain recorded above and were corrected/retested. Original UAT is 15 PASS / 3 PARTIAL; this is distinct from automation totals. Migration/model parity remains FAIL. No full enterprise or production acceptance claim.

Final full backend invocation used `AUDIT_JUNIT_PATH=/Users/JAI/rsf/docs/audit-evidence/pytest-complete.xml` to keep final output attributable. `pytest-acceptance.txt` records an intermediate 164-pass full run. Final browser commands use the compiled app; the final 23-case run is `playwright-verified.txt`.
