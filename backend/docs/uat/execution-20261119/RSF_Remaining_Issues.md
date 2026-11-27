# Role Skill Framework remaining issues

19 November 2026

| Priority | Case | Open issue | Acceptance test |
|---|---|---|---|
| P3 | TC18 | Role comparison works. Workforce Planning and Framework Evolution disclose their current availability. End users cannot create the 12-month plan or view an evidence-backed skill trend from those pages. | Complete both live workflows with recorded assumptions or traceable evidence. Preserve the current availability messages until then. |

The earlier 30%, 20% and 15% module estimates had no executable denominator in the supplied brief. They are recorded as historical estimates for Career Mobility, Workforce Planning and Role Evolution. The verified comparator and two availability screens do not establish those percentages.

The checked-in OpenAPI snapshot has 172 paths. The live schema has 203 paths with no paths removed. The live API contract was verified in this run. [Contract check](evidence/openapi-current.log)

Human UAT sign-off remains open. Use the [manual guide](RSF_Manual_Testing_Guide.md) to capture each case on a clean instance before sign-off. The run used disposable local databases and test-mode email. It covers neither external SMTP delivery nor production load and recovery.

The workbook preview rolls back the open import transaction. A published full-reference import has no application undo action. The manual workflow therefore calls for a restorable disposable database.
