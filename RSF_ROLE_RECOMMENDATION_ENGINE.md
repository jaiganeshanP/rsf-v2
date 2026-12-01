# RSF Role Recommendation Engine

## Integration & Contextual Navigation
- **Engine**: `recommend_roles_for_candidate` (`backend/app/services/role_recommendation_engine.py`) evaluates canonical skills, validated `EmployeeSkillAssessment` records, previous job titles, years of experience, and fresher/experienced seniority mode.
- **Separation of Scores**: Outputs `compatibility_score` separately from `market_attractiveness_score`, with explicit explanations, `matching_skills`, and `missing_skills`.
- **Non-Auto-Switching Target Role**: `auto_switched_role` is always `False`; users confirm or retain their target via `POST /api/career-studio/roles/confirm-target` backed by `EmployeeCareerAspiration`.
- **Contextual Click-Through Actions**: Every recommended role provides direct links to:
  - `View Framework` (`/org/roles/{roleId}`)
  - `View Skill Gaps` (`/org/gaps/{employeeId}/{roleId}`)
  - `Explore Career Path` (`/mobility?roleId={roleId}`)
  - `Fulfil My Gap` (`/learning/path/{employeeId}/{roleId}`)
  - `Create Tailored CV` (`/resume-studio?roleId={roleId}&roleName=...`)
  - `Explore Opportunities` (`/me?roleId={roleId}#internal-opportunities`)

## Measured Performance & Verification
- `role_recommend_api` (PostgreSQL + FastAPI): **`p50=4.54ms`**, **`p95=6.40ms`** (0 LLM tokens).
- Verified in browser for both Fresher without CV and Experienced employee with CV (`frontend/e2e/career-studio-acceptance.spec.ts`).
