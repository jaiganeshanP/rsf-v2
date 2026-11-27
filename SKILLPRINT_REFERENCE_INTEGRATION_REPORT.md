# Skillprint reference integration acceptance report

## Decision

**Gate remains open.** The local-Qwen and governed-resolution acceptance checks pass, but the complete backend suite has 28 unrelated/stale-environment failures and the required Playwright run has not yet been safely executed. Platform Admin and HR workflow integration stays gated.

## Reference and model

I inspected both extracted downloads, `~/Downloads/role-skill-platform` and `~/Downloads/role-skill-platform 2`, and their available archive, `role-skill-platform (2).zip`. The first extraction and archive contain only a README under `models`. The second extraction has no `models` directory. File-extension and large-file searches found no Qwen weights in either extraction. The README recommends Qwen2.5 3B Instruct Q4_K_M. The 3B artifact remains unverified.

The working artifact is **Qwen2.5 1.5B Instruct**, architecture `qwen2`, GGUF v3, Q4_K_M (`file_type=15`), 338 tensors, 986,048,512 bytes. RSF reuses the existing cached blob symlink under `backend/models`. The blob identifier is `sha256-183715c435899236895da3869489cc30ac241476b4971a20285b1a462818a5b4`. The local server is `backend/scripts/local_qwen_server.mjs`, using node-llama-cpp 3.22.3 on x86-64 CPU, a 4,096-token inference context, and the model's 32,768-token context limit. The runtime health endpoint on loopback port 11436 returned `loaded: true` with the exact metadata above. `AI_PROVIDER=local_gguf`, `LOCAL_GGUF_BASE_URL=http://127.0.0.1:11436/v1`, and the fallback provider is disabled. No Qwen2.5 3B artifact was found or integrated.

Reference implementation locations include `src/server/modules/roleFallback.ts`, `src/lib/titleMatch.ts`, `src/server/terms.ts`, `src/server/market/{extract,ingest,catalogue}.ts`, `db/catalog/skills-catalogue.csv`, and `src/server/ai/{llm,roleDraft}.ts`. RSF keeps its existing provider, taxonomy matcher, and candidate approval flow.

## Role logic audit

- Moved the four legacy Foreman choices, their canonical IDs, and six shared labels into the governed role taxonomy. PostgreSQL-backed alias resolution now handles them alongside PM and Auditor. Framework selection uses the ordinary canonical mapping path.
- Removed the resolver's role-specific typo table and seniority-specific SDE/SWE branches. Governed aliases and general title variation matching supply those interpretations.
- Moved contextual title profiles, individual-contributor manager titles, and broad clarification labels into the existing taxonomy configuration. Generic designation and title matching remains in the resolver. The legacy authored specialization catalogue is no longer injected into role search; it remains available only to its explicit specialization-comparison workflow.
- The separate career directory endpoint remains a multi-modal discovery search. It scores titles, skills, tools, and industries using shared matching rules.

## Dedicated test database

The dedicated PostgreSQL database is now at revision `0040_internal_app_review_fields`. Revision `0036_internal_job_posting_fields` adds the absent ORM fields, including nullable `workforce_plan_id`, headcount and approval status defaults, and the approver foreign key. Revision `0037_governed_role_aliases` registers the governed alias rows and canonical references. Revisions `0039_internal_hr_notes` and `0040_internal_app_review_fields` are additive repairs discovered by the real regression suite: they add `hr_notes`, `reviewed_by_user_id`, and `reviewed_at` to match the existing ORM without changing records. Neither migration was applied to the live database.

## Disk space

Free space rose from 61 MiB to 717 MiB after clearing the ignored webpack cache directories in `frontend/.next/cache` and `frontend/.next-dev/cache`. The cleanup preserved source, databases, model weights, installed packages, and served build output. The regression used the existing dedicated PostgreSQL database.

## Before-and-after role results

The baseline resolver snapshot and revised resolver ran against the same PostgreSQL records under company C001.

| Query | Before | After |
|---|---|---|
| Foreman / Site Foreman | Four choices from the inline resolver | Same four choices from registered PostgreSQL alias mappings |
| PM | Product, Program, and Project Manager | Same three governed choices |
| Auditor | External, Financial, Internal, and IT Auditor | Same four governed choices |
| cf0 | Chief Financial Officer | Chief Financial Officer via approved alias |
| it audtor | IT Auditor | IT Auditor via approved alias |
| Senior SDE | Senior Software Development Engineer | Same title via approved alias |
| Credit Risk Analyst / Backend Developer / .NET Developer | Exact title | Same exact title |
| BI Analyst | Business Intelligence Analyst | Same governed alias |
| ML Engineer | Machine Learning Engineer | Same governed alias |
| Quantum Cloud Governance Architect | Unknown | Unknown and eligible for draft generation |
| Invalid Role Xyz123 | Invalid role | Invalid role |

All four Foreman IDs have canonical-reference rows. PostgreSQL confirmed `workforce_plan_id` is nullable varchar, `headcount` is non-null with default 1, `approval_status` is non-null with default Published, and `approved_by_user_id` is nullable integer.

## Regression evidence

| Check | Result | Evidence |
|---|---:|---|
| Live local-Qwen integration and role-search rerun | PASS | 14 passed in 39.71s; includes 11 live-Qwen tests, no silent skip |
| Live provider configuration checks | PASS | 6 passed in 1.59s with `RUN_LIVE_AI_TESTS=1` |
| Focused framework, approval, tenant-isolation and AI-outage checks | PASS | 23 passed, 1 intentional environment-gated skip across focused runs |
| Full backend pytest | BLOCKED | 546 passed, 28 failed in 336.90s |
| TypeScript | PASS | `tsc --noEmit` completed with exit code 0 |
| Production frontend build | PASS | Next.js 15.5.29 compiled and generated 44 static pages |
| Relevant Playwright suites | NOT RUN | Disk headroom fell to 47 MiB after the production build while an existing development server continually recreates its generated cache |

The full-suite failures are not hidden. They include stale shared-test data (duplicate `P*-CMP-ARCH-*` roles), missing demo personas and invalid legacy password hashes, absent market-fixture records, legacy canonical-ID expectations (`Software Developer` now has an exact governed taxonomy title), and unrelated workflow tests. The direct integration paths remain green: deterministic exact title, governed aliases, ambiguity, valid-unknown draft generation, invalid-role rejection, imported-skill candidate staging, approval/tenant checks, provider health, structured local inference, and timeout isolation.

## Remaining blockers

1. Establish a resettable/seeded isolated PostgreSQL fixture for the legacy full-suite market and demo-persona tests; the current shared `roleskillmap_test` instance is deliberately not reset because it contains retained test evidence.
2. Resolve or update the legacy `Software Developer -> CAN-ENG-SDE` assertion to match the governed exact-title policy, if that policy decision is approved.
3. Stop or relocate the pre-existing frontend development server long enough to free generated-cache space for the relevant Playwright suite, then rerun it against the fresh local-Qwen API.

Until those blockers are resolved and the complete backend and Playwright checks pass, the integration acceptance gate is not closed.

## Gate-specific files changed

- `backend/scripts/local_qwen_server.mjs`, `backend/app/ai/provider.py`, `backend/app/config.py`, `.env.example`
- `backend/app/services/canonical_role_engine.py`, `backend/app/services/kb_retrieval.py`, `backend/app/services/role_taxonomy_store.py`, `backend/app/services/universal_title_disentangler.py`, `backend/app/services/framework_generator.py`
- `backend/app/data/role_taxonomy_v1.json`, `backend/app/services/skill_taxonomy_matcher.py`
- `backend/alembic/versions/0036_internal_job_posting_fields.py`, `0037_governed_role_aliases.py`, `0039_internal_hr_notes.py`, `0040_internal_app_review_fields.py`
- `backend/tests/test_skillprint_qwen_integration.py`, `backend/tests/test_ai_failure_isolation.py`, `backend/tests/test_offline_provider_and_framework_generation.py`
- `frontend/e2e/skillprint-qwen-e2e.spec.ts`, `frontend/e2e/role-abbreviation-canonical.spec.ts`, `frontend/e2e/ollama-foreman.spec.ts`, `frontend/e2e/industry-taxonomy-food-officer.spec.ts`
