# RSF ATS Scoring Methodology

## Transparent Internal Scoring v1.0
Implemented in `score_resume_against_target` (`backend/app/services/resume_studio_service.py`):
- **Formatting Compatibility (20%)**: Single-column ATS structure.
- **Keyword Coverage (25%)**: Overlap with target role / job description keywords.
- **Skills Alignment (25%)**: Canonical skill match using `resolve_canonical_skill`.
- **Experience Alignment (15%)**: Presence of relevant employment, internship, or academic project records.
- **Section Completeness (15%)**: Track-specific required sections (`fresher` vs `experienced`).

## Responsible AI Guardrails
- `auto_inserted_missing_skills` is always `False`.
- `rewrite_resume_section` returns `needs_user_input: True` and asks for factual details when input is empty; it never fabricates experience, employers, or skills.
- Methodology explicitly states it does not guarantee external ATS or interview outcomes.

## Measured Performance
- `ats_score` latency: **`p50=0.01ms`**, **`p95=0.01ms`** (0 LLM tokens).
