# Skill import and duplicates

18 November 2026. The prior generic path keyed duplicates by manual skill ID and constructed an invalid `Skill(status=...)`. The M03 endpoint committed immediately. Both routes now use the scoped preview/confirm workflow.

1. Parse CSV or Excel, validate required business fields, normalise names and aliases.
2. Inspect existing global/own-company skills, including archived ones, canonical/external IDs and within-file duplicates. Python/python and Java/JAVA reuse existing identities; JavaScript remains distinct. The existing approved Python 3 → Python alias is retained; Python 2 remains a separate archived identity.
3. Preview inserts, duplicates and conflicts without inserting skills. IDs are generated on confirmation. Existing canonical definitions are not overwritten by unrelated supplied IDs.
4. Confirm revalidates against current data and applies the batch transactionally. Duplicate/conflict changes between preview and confirmation cannot partially insert rows.
5. Audit preserves prior/proposed definitions and batch outcomes. Rollback is restricted to authorised ownership and blocked for referenced or subsequently edited skills.

Global taxonomy/evidence import administration is platform-only; HR can import company skills and cannot inspect or confirm another user’s batch. Database uniqueness in migration 0017 protects normalised names within their canonical scope. Existing skill IDs, Pixel IDs and crosswalks are retained.

Evidence: `backend/tests/test_management_skill_import.py`, `test_skill_library_import.py`, scoped database constraints, `audit-evidence/skill-import-final-tests.txt`, full pytest XML, and browser duplicate/upload UAT. Browser status must be read from the latest log; an earlier failed selector run is not a PASS.

Limitations: importing existing definitions as automatic updates is deliberately not allowed; use the authorised edit/review workflow. Full large asynchronous imports and every global dataset’s rollback semantics remain outside the completed skill-import batch.
