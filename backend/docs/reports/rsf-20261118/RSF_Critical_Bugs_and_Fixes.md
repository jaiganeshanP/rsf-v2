# Critical bugs and fixes

18 November 2026. The user confirmed the approved **five-level** proficiency framework. Four-level wording in the brief is superseded. No source workbook or original requirement document was edited.

| Defect | Verified cause | Correction | Evidence |
|---|---|---|---|
| TAX-01 | Catalog/seniority canonical IDs constructed during lookup | Explicit configured records, source-FK identity registry, read-only resolution | 50+ taxonomy cases; SQL-A |
| TAX-02 | SDE grades and SWE collapse to base SDE | Grade-specific records; SWE → Software Engineer; separate seniority taxonomy | distinct-ID and generated-export tests |
| TAX-03 | Seeding during lookup can create records/race | Setup-only bootstrap, conflict-safe inserts, no unknown-query writes | concurrent bootstrap; unknown-count invariants |
| IMP-01 | Missing IDs/roles/industries invented by regex/UUID fallback | Explicit aliases, DB identity, unresolved fields/row errors | import acceptance and SQL-D |
| IMP-02 | Confirmation commits chunks early; rollback snapshot can include older source rows | Atomic batch transaction and exact inserted IDs; lock batch; fatal rollback | failure-after-flush test, repeat import/rollback |
| IMP-03 | Blank Excel header shifts subsequent values; ambiguous headers silently chosen | Preserve physical positions; reject duplicate/ambiguous normalized headers | parser/alias tests |
| IMP-04 | Mapping import uses nonexistent fields and can bypass review | Existing mappings create scoped review proposals; new Draft creation explicitly blocked | governed import/approval/rollback tests |
| UI-01 | Confirm clears file state but not file input, so same-file selection may not fire | Reset DOM input after confirmation | SQL-D repeat upload |
| PROG-01 | Missing learning resource creates fictional internal URL/course | Null absent resource; retain evidence and only recommend unmet levels | learning tests; SQL-B |
| GEN-01 | Required description/pathway metadata absent from contract/export | Source DB proficiency descriptor and pathway/family/role reference fields; CSV columns appended | generated contracts/export tests |
| GOV-01 | Restore copied prior trend rather than UAT default | Declining + Optional + review flag, original event history retained | lifecycle regression |
| SEC-01 | Anonymous role APIs could retrieve tenant-specific benchmarks | Catalog-only anonymous scope; reject explicit tenant IDs in public generation | negative anonymous/tenant tests |

Earlier CHRO unrelated matches, unconditional LSRW and skill-library preview/IDs were rechecked through current tests; earlier reports are not substituted for reruns. Existing authentication/email/security/industry edits were preserved. Failed intermediate checks are retained and not disguised as PASS. Missing live sources and unimplemented enterprise workflows remain limitations, not fake fixes.

Password reset additionally required importing `get_email_provider`; the expiry test needed a valid generator context manager and an assertion that its token exists. Missing test settings imports were fixed. Auth and search focused rerun: **12 PASS** (`auth-search-final.txt`). The k8s benchmark assertion authenticates as platform admin because anonymous searches must not expose company benchmarks.

AUTH-02: rapid page reload could interrupt `/auth/me`; the generic error handler then erased the shared login token. The provider now ignores unmounted requests and clears stored tokens only after HTTP 401/403 for the same token, retaining credentials during transport failures. The opt-in browser import test deliberately aborts a session-check request, verifies the token survives, then reconnects/reloads and confirms the persisted imported skill. This is a transport-failure regression test, not a substitute for actual API/database import checks.
