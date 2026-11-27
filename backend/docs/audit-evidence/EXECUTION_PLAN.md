# Audit execution plan — 17 November 2026

Sources: latest management request, actual PRD v3.0, official v3_1 workbook, original UAT workbook, consolidated document where compatible. PRD is labelled Proposed, for review; unspecified business thresholds need reconciliation.

1. Read source documents/data, migrations and route/schema inventory; capture baseline tests. COMPLETED (missing referenced documents listed in final audit).
2. Reproduce/fix deterministic role matching and canonical ID consistency; focused regression tests.
3. Remove unconditional LSRW and unsafe unknown-role generation; verify role evidence and preservation of published mappings.
4. Fix scoped skill identities and preview-confirm-transaction-rollback imports; test duplicates, archives and IDs.
5. Audit/fix organisation creation, tenant/employee/manager access, governance, proficiency and career workflows.
6. Compare official workbook and live database, migrations, constraints and crosswalks without editing reference data.
7. Execute original TC01–TC18; run complete backend suite, database integration, frontend lint/typecheck/build and applicable browser suite. Fix regressions in dependency order.
8. Complete ten requested reports, evidence-based completion denominator and demo checklist; keep every skipped or failing check explicit.

No route removal, rebuild, reference-data edits or invented evidence. Legacy tests asserting superseded unconditional LSRW behaviour must be replaced with tests of the new explicit requirement, with rationale recorded.

Final execution status: critical fixes and ten requested reports are implemented; final regression evidence is recorded in REGRESSION_RESULTS.md. The 18 modules were audited; incomplete enterprise workflows were not silently implemented as placeholders or counted as complete. The original UAT statuses remain case-specific, including partial cases. No production-ready/100% completion claim.
