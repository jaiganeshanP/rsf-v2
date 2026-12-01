# RSF CV Intelligence Audit

## Database, Migration & API Verification
- **Alembic Migration**: `0050_career_studio` (`backend/alembic/versions/0050_career_studio.py`) upgrades cleanly from `0049_pixel_courses_integration`, downgrades cleanly to `0049`, and re-upgrades to `0050`. `compare_metadata` returned `[]` (zero schema parity diffs) for `candidate_cv_extractions`, `resume_documents`, and `user_onboarding_states`.
- **Canonical Deduplication & Multiple Evidence**: `CandidateCVExtraction` enforces `UniqueConstraint("user_id", "file_hash")` (`uq_cv_extraction_user_hash`) with `IntegrityError` rollback handling for concurrent uploads. `_aggregate_user_cv_skills` in `backend/app/routers/career_studio.py` deduplicates canonical skills via `resolve_canonical_skill` across CV versions while preserving all `evidence_records` (`extraction_id`, `filename`, `snippet`, `raw_mentions`, `extracted_at`).
- **Governance**: Extracted claims remain `verified: False, review_required: True` and are never promoted to validated competencies without assessment/approval.

## Verified Evidence
- Backend PostgreSQL E2E (`backend/tests/test_career_studio_e2e.py`): **6/6 passed** (including identical-CV deduplication, multi-CV canonical deduplication with preserved evidence records, and `cv_extract` `p50=0.36ms`, `p95=0.41ms`).
- Browser E2E (`frontend/e2e/career-studio-acceptance.spec.ts`): Uploaded PDF CV via `/career-intelligence`, reviewed & confirmed extraction, verified duplicate CV detection banner (`career-intelligence-cv-recommendations.png`).
