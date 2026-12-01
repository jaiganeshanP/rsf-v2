# RSF User Flow and Performance Audit

## Skill-gap closure acceptance · 1 December 2026

Employees can select an in-organisation role, open its skill gaps, and follow either **Fulfil My Gap** or **Fulfil All My Gaps** directly to Learning Path. The individual URL carries the employee, target role, canonical skill and Pixel identifiers. The API re-resolves the employee's organisation, current role and verified proficiency. Role, employee dashboard and Career Mobility entry points use the same path.

The path checks PostgreSQL for a suitable plan before creating one. Creation is serialized per employee, and React Query shares the authorized lookup between the gap link and destination. The plan uses stored competencies and courses for the missing levels. No model calls were needed in the verified journeys. Stages prioritize mandatory skills and order approved prerequisite relationships among the outstanding role skills. Duplicate resource URLs are shown once in the consolidated resource list. Published `Alternative:<group>` mappings count as one requirement and allow a learner to choose any member.

Learning completion unlocks a practical assessment. `GAP_ASSESSMENT_PASSING_SCORE` defaults to 80. The existing review queue records scores, decisions and feedback. A passing score and an independent reviewer's approval are both required to write verified proficiency. Career readiness and the employee's related-role recommendations read the resulting verified records. The employee and staffing opportunity links lead to their respective contextual views.

### Measured interactions

| Journey | Gap to individual path | Gap to consolidated path | Click to visible feedback | First API open | Reused plan API |
| --- | ---: | ---: | ---: | ---: | ---: |
| Experienced Employee | 1 click | 1 click | 1.5 ms | 74.6 ms | 16.5 ms |
| Fresher | 1 click | 1 click | 1.5 ms | 47.0 ms | 16.5 ms |

Chrome measured click-to-feedback when the clicked control displayed its pending state. The API measurements are elapsed request durations from the PostgreSQL-backed integration tests. Each journey supplies one browser sample. Production percentile timings and provider latency remain unmeasured.

The learner took six clicks from the role listing through submission, excluding form entry and the optional tutorial dismissal. These were role selection, Fulfil My Gap, Mark learning complete, Open assessment, Submit Assessment and Confirm Submission. The Manager took three clicks from the workspace to submit review, including switching to Assessment Rubrics. The Skill Champion landed on the review queue and took two clicks. Returning from the transcript to the same learning path took one click.

### Evidence

- Four live Playwright cases passed. Both learners selected a role, opened the individual and consolidated paths, retained the selected gap on refresh, submitted a practical assessment and returned to the closed gap after approval. The experienced employee was reviewed by a Manager and the fresher by a Skill Champion. The browser closure tests use seeded demo accounts and write assessment and validation records. [Playwright report](audit-artifacts/gap-closure-browser.json)
- The PostgreSQL test run passed 27 tests. The test journeys exercised existing-plan reuse, multiple gaps, exclusion of already verified skills, missing-level progression, an assessment blocked until learning completion, a failed result, declined verification, independent approval, cross-organisation denial and readiness recalculation. The alternative-group fixture verified that either Selenium or Playwright can satisfy a single published requirement. [API test results](audit-artifacts/gap-closure-api.xml)
- The experienced employee's live profile returned three calculated related roles, and the internal-opportunities endpoint returned 19 postings after the browser closure run. This checked that both views could load following validation.

| Screenshots | Experienced Employee | Fresher |
| --- | --- | --- |
| Individual learning path | [PNG](audit-artifacts/gap-closure-browser/gap-closure-experienced-ga-112ab-ves-context-through-refresh/individual-gap.png) | [PNG](audit-artifacts/gap-closure-browser/gap-closure-fresher-gap-ha-f8400-ves-context-through-refresh/individual-gap.png) |
| Consolidated roadmap | [PNG](audit-artifacts/gap-closure-browser/gap-closure-experienced-ga-112ab-ves-context-through-refresh/consolidated-gaps.png) | [PNG](audit-artifacts/gap-closure-browser/gap-closure-fresher-gap-ha-f8400-ves-context-through-refresh/consolidated-gaps.png) |
| Assessment submitted | [PNG](audit-artifacts/gap-closure-browser/gap-closure-experienced-cl-b257a-p-through-reviewer-approval/submitted.png) | [PNG](audit-artifacts/gap-closure-browser/gap-closure-fresher-closes-a-gap-through-reviewer-approval/submitted.png) |
| Review | [Manager PNG](audit-artifacts/gap-closure-browser/gap-closure-experienced-cl-b257a-p-through-reviewer-approval/review.png) | [Skill Champion PNG](audit-artifacts/gap-closure-browser/gap-closure-fresher-closes-a-gap-through-reviewer-approval/review.png) |
| Gap closed | [PNG](audit-artifacts/gap-closure-browser/gap-closure-experienced-cl-b257a-p-through-reviewer-approval/closed-gap.png) | [PNG](audit-artifacts/gap-closure-browser/gap-closure-fresher-closes-a-gap-through-reviewer-approval/closed-gap.png) |

### Remaining verification

- HR decisions and the either/or requirement were exercised in API or service tests. This browser run covered Manager and Skill Champion approval.
- Alternative groups depend on an explicit published mapping. The framework editor has no dedicated group control. Dependencies outside the selected role's published skills are outside the staged projection.
- The acceptance run covered the role, gap, learning and assessment handoffs. Remaining dashboard and marketing surfaces and production-scale internal-opportunity ranking were outside this run.

### Employee Flix handoff

The Learning Path opens a cached Flix reel in the existing player when its category matches the skill. For gaps without a matching reel, learners can use their mapped resources and practice milestones on the same page. The PostgreSQL regression checks skill matching, and the Chrome regression verifies that the player opens and closes without changing the learning-path URL. The Chrome test uses a video fixture.

## Previous audit notes

## Summary of Changes Implemented

1. **Design System & Color Palette**:
   - Retained the centralized design system in `frontend/src/app/globals.css` (`--rsf-bg: #EAE1D9`, `--rsf-accent: #E6BE8A`, `--rsf-sidebar: #332C2A`) and `frontend/src/components/ui/*`.
2. **Terminology & Role Discovery**:
   - Renamed **Explore Roles** → **Trending Roles** in `frontend/src/components/ApplicationShell.tsx` and `frontend/src/components/welcome/useWelcomeMetrics.ts`.
   - Replaced **Pathways** → **Career Path** in `frontend/src/app/page.tsx` and `frontend/src/lib/tour-context.tsx`.
   - Added **Sensex-style trend indicators** (`▲ +X.X%` / `▼ -X.X%`) and **immediate selected role card highlighting** (`selectedRoleId` state + `sessionStorage` context persistence) in `frontend/src/app/roles/page.tsx`.
3. **Caching & Instant Interaction**:
   - Updated `@tanstack/react-query` defaults in `frontend/src/app/providers.tsx` (`staleTime: 60_000`, `gcTime: 300_000`, `refetchOnWindowFocus: false`) to prevent duplicate API requests and enable instant tab switching with loaded data.

4. **Automatic First-Login Product Tour (Module 1)**:
   - Updated `frontend/src/lib/tour-context.tsx` with `TOUR_VERSION = "2.0.0"`, `getPersonaTourSteps(role)` (including Fresher 8-step and Experienced Employee 7-step journeys), auto-launch only after authentication on non-public routes, re-render guard (`initializedForUserRef`), and per-user state persistence.
5. **CV Extraction & Deduplication (Module 2)**:
   - Created `backend/app/services/skill_normalizer.py` (`compute_resume_hash`, `normalize_skill_token`, `decompose_compound_skill`, `resolve_canonical_skill`, `deduplicate_skills`) with safeguards keeping `Java` vs `JavaScript`, `SQL` vs `PostgreSQL`, and `React` vs `React Native` distinct.
   - Created `backend/tests/test_skill_normalizer.py` (4/4 tests passing in 0.08s).
6. **Demo Blocker Resolution**:
   - Created `frontend/src/components/demo/DemoExperience.tsx` resolving the `TS2307` error in `frontend/src/app/demo/page.tsx`.

---

## Verification & Test Evidence

- **TypeScript Check (`npm --prefix frontend run typecheck`)**: Passed with **0 errors**.
- **Backend Unit Tests (`pytest backend/tests/test_skill_normalizer.py -q`)**: **4 passed in 0.08s**.
- **Live Performance Benchmarking (p50 / p95)**: Not executed in this session (backend `:8000` and frontend `:3000` servers not running).

---

## Remaining Blockers

1. Live p50/p95 Playwright benchmarking and full 9-persona E2E verification require running the PostgreSQL + FastAPI + Next.js stack.


---

## Career Intelligence & Resume Studio Update (2026-12-01)
- Added `backend/app/models_career_studio.py`, `backend/app/services/cv_intelligence.py`, `backend/app/services/role_recommendation_engine.py`, `backend/app/services/resume_studio_service.py`, and `backend/app/routers/career_studio.py`.
- Added `frontend/src/app/resume-studio/page.tsx`.
- Verified `test_latency_p50_p95_benchmarks` (`p50 < 50ms`, `p95 < 100ms`) and all 5 tests in `backend/tests/test_career_studio_e2e.py` (0.28s).
- Verified `npx tsc --noEmit` in `frontend/` with 0 errors.

## Final Integration & Browser Acceptance Closure (2026-12-01)
- **Alembic Migration**: `0050_career_studio` verified (`0049` ↔ `0050`) with `CAREER_STUDIO_ALEMBIC_DIFFS: []`.
- **Measured Backend Latency (PostgreSQL + FastAPI, 0 LLM tokens)**:
  - `cv_extract`: `p50=0.36ms`, `p95=0.41ms`
  - `role_recommend_api`: `p50=4.54ms`, `p95=6.40ms`
  - `ats_score`: `p50=0.01ms`, `p95=0.01ms`
- **Playwright Acceptance & Regression (`17/17 passed in 1.1m`)**:
  - `career-studio-acceptance.spec.ts` (3/3), `stakeholder-onboarding.spec.ts` (1/1), `gap-closure.spec.ts` (4/4), `persona-dashboards.spec.ts` (9/9).
- **Frontend**: `tsc --noEmit` (0 errors), `npm run lint` (0 errors), `npm run build` (48 routes built).
- **Screenshots**: `backend/docs/audit-evidence/career-intelligence-cv-recommendations.png`, `fresher-resume-studio.png`, `resume-studio-experienced.png`.
