# Mapping quality — 17 November 2026

Implemented conservative exact-name and alias matching against database Skill IDs. Ambiguous and unknown names retain review status rather than receiving invented canonical identities. Related technologies such as FastAPI and Python are no longer treated as aliases during CV extraction. Canonical matches replace temporary generated IDs. Duplicate recommendations cannot raise an existing database mapping's level.

Database mapping Pixel IDs, company/role IDs, required proficiency, review flag and updated-at version are retained in generated JSON. Experience calibration is exposed separately as recommended proficiency for source mappings. Market-derived importance is a recommendation. Job-posting evidence cannot approve AI suggestions.

No schema or migration files were changed. Existing official mappings are read, not overwritten by these generation changes. No historical data preservation percentage is asserted.

Evaluation: `../skill-identity-evaluation.json`, produced by `PYTHONPATH=. ../.venv/bin/python scripts/evaluate_skill_identity.py` from backend. Six synthetic cases cover Finance, IT, HR, Healthcare, Engineering and Retail. Precision/recall measure only this small identity fixture. This is draft regression data, not reviewed production gold. Role classification, required-level agreement and unsupported recommendation rate remain NOT VERIFIED and are explicitly null in the output.

Remaining: SME-reviewed role/industry/seniority gold labels, approved semantic-match records, full taxonomy relationship adjudication and immutable approval/version identifiers. Current mapping version is the persisted updated-at timestamp, not a new version registry.
