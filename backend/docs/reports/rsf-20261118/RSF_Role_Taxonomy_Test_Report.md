# Role taxonomy test report

18 November 2026. The user confirmed the approved **five-level** proficiency framework. Four-level wording in the brief is superseded. No source workbook or original requirement document was edited.

The canonical registry reuses existing `role_abbreviation_mappings`, `job_roles`, `universal_roles` and `taxonomy_roles`. Additions: separate `seniority_levels`, approved `role_aliases`, `role_seniority`, `role_resolution_audit`, and `canonical_role_references` with source-row foreign keys and exactly-one-source constraint. Legacy API IDs remain stable and are now persisted in the reference registry. Lookup does not create role records.

Explicit versioned configuration: `backend/app/data/role_taxonomy_v1.json`; bootstrap occurs during migration/import/authoring. Unknown queries cannot install records. Aliases are editable only by authorised global administrators with audit reason. Sr/Jr/Dev normalisation is distinct from skill proficiency. SDE, SDE I, SDE II and SDE III have different stored IDs. SWE resolves Software Engineer. AI/ML Engineer has its own explicit configured identity; identifying it does not certify every competency.

At least 50 positive role cases plus seniority-only, ambiguity, case/typo and unknown cases are parameterised in `test_rsf_taxonomy_acceptance.py`. First newly executed focused batch: 99 passed (`acceptance-focused-final.txt`), including import cases. Final whole-suite results supersede this batch and are recorded separately. Earlier sprint expectations collapsing SDE grades/SWE were corrected to the explicit new brief; tests now assert distinct persisted IDs and unchanged IDs through generation/export.

PostgreSQL SQL-A connects SR Python Dev → Senior → company Senior Python Developer → persisted canonical reference → actual mappings → browser/export. API and SQL record IDs, screenshots and CSV are captured under `evidence/demo-a-*` and `sql-demo-evidence.json`. No fuzzy similarity establishes identity; partial searches are discovery candidates. Unconfigured occupations remain explicit unknown/unsupported cases.

The final 252-test backend run includes all 64 parameterised taxonomy cases and the import/governance checks. Evidence: `evidence/backend-release.xml`. Separate SQL-A passed in Chrome with actual persisted canonical identity and CSV export.
