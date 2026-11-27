# Verified root causes — system audit, 18 November 2026

This is an evidence-based audit, not a certification that the whole PRD is complete. Original requirements and workbooks were read directly; prior completion claims were not accepted as proof.

| Verified defect | Root cause / evidence | Correction |
|---|---|---|
| CHRO search returned Video Editor | `kb_retrieval.search_roles_expanded` used a 0.55 fuzzy cutoff without domain evidence. Reproduction: `audit-evidence/role-baseline.json`. | Remove similarity-only identity fallback; add explicit CHRO/CA identities, preserve PM ambiguity and classify related results. |
| Chartered Accountant became Accountant; Clinical Data Analyst became Data Analyst; Electrical Engineer became Electrician | `canonical_role_engine` called broad keyword template matching and labelled its result exact. | Exact canonical/approved-alias/configured-taxonomy lookup; no substring establishes identity. |
| Editing a selected search title could retain an old canonical ID | Frontend input change did not clear the selected ID and inferred context. | Clear selection on edits and reject invalid selected IDs; preserve IDs in snapshots/exports. |
| Generic LSRW inserted into every role | Generator appended a shared 16/10-item foundational block; live-provider prompt required it too. | Remove unconditional injection and update prompt. Preserve source requirements and seniority calibration. |
| Unsupported offline roles received invented competencies | Stub provider generated a generic domain-based fallback. | Clear 503 when no supported template exists; unknown role generation returns clarification without rows. |
| Synthetic demo JDs became market evidence | Demo seed generated JD2 records under real provider names; deduplication explicitly exempted those IDs. | Exclude JD2/SYNTH/unverified sources, deduplicate bodies consistently, disable synthetic market seeding by default. Existing records are retained. |
| Skill upload could fail on insert | Generic Data Management passed nonexistent `Skill.status`, omitted `skill_type`, and required internal IDs. | Canonical skill import path, generated IDs, optional external IDs, valid model fields. |
| Preview missed existing Python/Java/archived duplicates | Generic preview deduplicated only input IDs / within-file keys. | Search normalised names, approved aliases, existing IDs and scoped active/archived records. Never overwrite an unrelated ID. |
| M03 upload committed immediately | `/skills/import` was an atomic insert endpoint, not a preview-confirm workflow. | Metadata-only preview, explicit confirmation, transactional revalidation, audit and integrity-checked rollback. |
| Concurrent creates could bypass duplicate checks | Application-only name checking lacked a scoped database uniqueness constraint. | Add `skill_canonical_identities` and additive migration 0017. |
| Generic import history/confirmation exposed other users’ batches | Several routes ignored the authenticated user after checking a broad permission. | Owner/platform batch checks, scoped HR skill imports and platform-only global taxonomy/evidence administration. |
| Independent company onboarding unavailable | Signup always created an unassigned employee; no company/department management UI existed. | Optional organisation registration, administrator binding, hierarchy/account administration and audit. |
| Published requirement changes had no review path | Existing approval handled generated snapshots, not edits to actual role-skill mappings. | Versioned proposals with captured prior values, stale-write check and HR publication; source levels remain effective until approval. |
| Mobility aspirations/readiness/path IDs bypassed privacy | Load-by-ID handlers omitted tenant/owner/team checks and defaulted to C001/E001. | Explicit scope, employee ownership, assigned-team sharing, reason-logged HR access; no default tenant/employee fallback. |
| Company analytics accepted employees | Workforce router required authentication without a suitable role. | Backend HR/admin restriction; employee navigation/direct route denial. |
| Unassigned manager could preview an entire company | Preview used company scope when manager employee ID was missing. | Deny unassigned managers, audit reads and avoid initialising streak records during read-only preview. |
| Preview assessment table had a response-shape error | Backend returned an assessment page object while UI called `.map` on an array. | Return the actual `items` array and type the preview contract. |
| Career comparator received undefined role IDs | API returned `role_id`; frontend expected `id` and reset selection to undefined. | Normalise the actual response contract. |
| Proficiency names disagreed across pages/prompts | Multiple hard-coded legacy scales used Foundation/Proficiency/Advance and Intermediate. | Align displays and generation with Awareness, Foundational, Competent, Advanced, Expert; preserve numeric source levels. |
| Browser tests depended on personal state | Hard-coded generated framework URL, personal screenshot directories, obsolete login redirects and unhydrated form interactions. | Portable evidence paths, dynamically created records, current redirects and interaction readiness. |

Schema comparison also reports existing index/type/name drift: `audit-evidence/alembic-check.txt`. Migration upgrades and foreign-key reconciliation are separate checks; successful upgrades do not imply a clean metadata comparison. No automatic destructive schema reconciliation was performed.

Additional regression findings: SQLite drops timezone offsets from assessment timestamps, causing an aware/naive comparison failure on start/expiry; comparisons now normalise UTC. Assessment start no longer substitutes the first employee for an unassigned user, and verifies assignment ownership. Direct manager-assessment submission now requires an assigned direct report. The application shell now blocks form interaction until auth hydration finishes, preventing entered role text from disappearing when the shell changes layout.

Final browser regression fixes: assessment submission also subtracted a timezone-aware submission time from a naive persisted start time; elapsed time now uses UTC on both operands. Read-time role-alias seeding raced with concurrent generation, causing duplicate canonical-ID inserts; conflict-safe insert-only seeding preserves existing approved aliases and a concurrent SQLite regression covers it. The mobile header's fixed-width brand plus actions exceeded the viewport; small screens retain the accessible logo and hide the redundant long brand wordmark. The market-map E2E assumed synthetic seeded postings and an obsolete chart; it now verifies actual verified-posting totals and the explicit insufficient-data state when no evidence exists.

Primary implementation inventory:

- `backend/app/auth.py`, `main.py`, `schemas.py`, `models.py`, `importer.py`, `seed_demo.py`.
- `backend/app/services/canonical_role_engine.py`, `kb_retrieval.py`, `framework_generator.py`, `skill_import.py`, `data_management.py`, `org_portal.py`, `assessment_engine.py`, `market_analytics.py`, `market_research.py`, `streak_engine.py`; `backend/app/ai/provider.py`.
- `backend/app/routers/skills.py`, `data_management.py`, `organisation_management.py`, `career_mobility.py`, `workforce_intelligence.py`.
- Additive migrations `0015_skill_library`, `0016_organisation_governance`, `0017_skill_identity_uniqueness`; audit preparation/reference/regression scripts.
- Frontend role builder, signup/login, skills, framework detail, org management/role/preview, mobility, intelligence, planning/evolution status pages; ApplicationShell, Header, competency/proficiency components; API/auth/proficiency helpers and isolated build/proxy config.
- Management regression/import/governance tests, existing affected backend tests, original Playwright specs and three additional evidence checks. Original PRD and Excel inputs unchanged.

Full file-level Git diff is unavailable because this workspace has no Git repository. Source paths above and route/schema evidence identify the implementation; no commit or PR was fabricated.
