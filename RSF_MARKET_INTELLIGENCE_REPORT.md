# RSF Market Intelligence Report

## Evidence Grounding
- `recommend_roles_for_candidate` (`backend/app/services/role_recommendation_engine.py`) checks PostgreSQL `UniversalRole` (`UniversalRole.canonical_name`) and `RoleSkillMapping` metadata.
- When external market evidence is present, `evidence_status` is `"verified_market_evidence"`.
- When external postings data is absent, `evidence_status` is explicitly `"insufficient_market_evidence"` with `"Insufficient external market evidence"` and `"Insufficient verified data to forecast"`, never fabricating job counts or salaries.

## Test Observations
- Confirmed in browser UI (`backend/docs/audit-evidence/career-intelligence-cv-recommendations.png`) and PostgreSQL backend E2E (`tests/test_career_studio_e2e.py`).
- Note: In the full backend pytest run against `roleskillmap_audit_2c8a0ed7_test` (without the separately licensed market-postings corpus loaded), 7 pre-existing tests in `tests/test_market_evidence_integrity.py` failed on expected posting counts (`>= 60`).
