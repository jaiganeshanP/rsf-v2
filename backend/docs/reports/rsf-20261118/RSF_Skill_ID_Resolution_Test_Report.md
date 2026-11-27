# Skill ID resolution and duplicate prevention

18 November 2026. This change extends the existing Skill Library editor. It does not replace Skill IDs, Pixel IDs, assessments, mappings, audit records or historical versions.

## Implemented controls

- The editor sends a debounced identity request after name or alias changes.
- Canonical names, approved aliases, archived skills, global skills and the authorised company scope are searched.
- Search results show the existing name, Skill ID, scope, status, mapping count and authorised mapping records.
- Case, whitespace and punctuation normalize into a shared identity key. `C`, `C++` and `C#` stay distinct.
- Exact canonical or alias matches block creation and provide **Use Existing Skill**.
- Similar matches can become a **Request Distinct Skill** only with a justification. A platform collection administrator must approve before `save` issues a new `CS...` Skill ID.
- Global terms block a company copy. Cross-company private terms are not disclosed to another company. Existing governance still controls company ownership and library updates.
- `skill_identity_terms` reserves canonical names and approved aliases. Its per-scope unique constraint, PostgreSQL advisory lock and trigger protect concurrent insertion. The backend reruns the reservation check immediately before generating an ID.

## Actual results

| Check | Result | Evidence |
|---|---|---|
| Exact case/whitespace/punctuation duplicate | PASS | `test_skill_id_resolution.py` |
| Approved alias `Structured Query Language` → SQL `S001` | PASS | `test_skill_id_resolution.py` |
| Archived `Python 2` blocks recreation | PASS | `test_skill_id_resolution.py` |
| Global versus company duplicate | PASS | `test_skill_id_resolution.py` |
| Similar distinct request has no ID before approval | PASS | `test_skill_id_resolution.py` |
| Reservation prevents alias-equivalent second create; first ID/history persist | PASS | `test_skill_id_resolution.py` |
| Scoped identity service tests | PASS: 3 tests, 18.59 seconds | `backend/tests/test_skill_id_resolution.py` |
| Frontend typecheck | PASS | `npm run typecheck` |
| PostgreSQL migration static SQL | PASS | `/private/tmp/rsf-skill-resolution-migration.sql` contains the table, unique index, lock trigger and revision update |
| Fresh PostgreSQL migration + identity reservation | PASS | New isolated `rsf_sql_demo_a569b34b_test` was migrated through `0024`; it contains 65 skills and 83 reserved identity terms. |
| TC05, actual Chrome browser | PASS | `skill-library.spec.ts -g TC05`: 1 passed in 7.2 seconds. It verified the authorised sidebar/More navigation, 60 active skills, archives hidden by default, and Python 2 after Include Archived. |
| Python 2 persistence in actual browser | PASS | Definition and archive history survived page reload. Screenshots: `evidence/tc05-active-library.png`, `evidence/tc05-python2-history.png`. |
| Structured-create browser scenario | NOT VERIFIED | The scenario is present in `frontend/e2e/skill-id-resolution.spec.ts`; its isolated-run output was interrupted by concurrent Playwright activity, so it is not claimed as PASS. |

Database evidence from the isolated environment: `active_distinct_skills=60`; `S053 / Python 2` has two archived mappings and retains the definition “Write and maintain code in Python 2, which reached end of life in January 2020.” The shared configured database was never modified.
