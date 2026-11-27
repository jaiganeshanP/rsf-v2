# RoleSkillMap Changelog

All notable changes to the RoleSkillMap platform will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.6.0] - 2026-11-16

### Added
- **Phase 1 – Employee Evidence Collection & Local NLP Skill Extraction**:
  - Empirical evidence submission supporting raw CV text, GitHub profile URL, portfolio URL, and structured employment history records.
  - Context-aware local NLP and regex extraction engine mapping claimed competencies to the official 65 ABC Technologies skills (`S001`–`S065`).
  - Privacy-preserving GDPR consent mechanism (`ai_consent_granted=False` ensures zero external AI transmission; CV processed exclusively via local deterministic parsing).
  - HR employment tenure verification with hard platform governance: **employment duration alone NEVER certifies technical proficiency levels**.
- **Phase 2 – Adaptive Diagnostic Assessment Engine**:
  - Calibrated diagnostic generation yielding exactly 10 questions per declared skill mapped directly to claimed proficiency (L1–L5) and prerequisite competencies.
  - Practical execution tasks, coding challenges, and rubric-based evaluation for Level 3 and above.
  - Enforced configurable 80% passing score threshold per skill.
- **Phase 3 – Competency Recognition & Anti-Degradation Guarantee**:
  - Diagnostic pass ($\ge 80\%$): recognizes tested competency, verifies prerequisite coverage when assessed, and skips redundant foundation modules in personalized roadmaps.
  - Diagnostic failure ($< 80\%$): identifies failed subskills, offers lower-level diagnostic (e.g. L2 after failing L3), and schedules targeted foundation learning.
  - **Inviolable Anti-Degradation Invariant**: Failing a diagnostic NEVER degrades, overwrites, or erases existing higher verified proficiency.
- **Phase 4 – Experience-Aware Role Gap Analysis**:
  - Experience-aware role gap calculation distinguishing demonstrated competencies, unvalidated claims, and missing foundation competencies.
  - Evaluates seniority tiers (fresher, mid, senior, lead, principal) based on verified tenure and role difficulty.
- **Phase 5 – PostgreSQL Database Model Hardening (Migration 0011)**:
  - Created migration `0011_prior_skill_recognition` adding 6 new PostgreSQL tables: `employee_evidence_submissions`, `employee_employment_records`, `employee_skill_claims`, `diagnostic_assessments`, `diagnostic_skill_results`, and `competency_recognition_audits`.
  - Schema expanded to exactly **74 base tables** across development and test databases.
- **Phase 6 – Frontend Prior Skill Recognition Portal**:
  - Implemented `/learning/validation` supporting multi-tab workflows:
    - Tab 1: Evidence Submission (CV paste, GitHub/portfolio links, employment history builder, declared skill picker, AI consent toggle).
    - Tab 2: Extracted & Normalized Claims review with extraction confidence scores and source badges.
    - Tab 3: Interactive Adaptive Diagnostic Runner with 10 questions per skill, 80% benchmark fill helper, and grading breakdown.
    - Tab 4: Experience-Aware Role Gap breakdown and personalized roadmap generator.
    - Tab 5: HR Employment History Verification interface.
  - Navigation header updated with dedicated "Skill Validation" link.
- **Phase 7 – Comprehensive Automated Verification**:
  - 85 backend pytest tests passed (100% pass rate in 110s).
  - Next.js production build succeeded with 0 TypeScript and 0 ESLint errors.
  - Playwright E2E browser tests: 8 passed in 23.2s.

---

## [0.5.0] - 2026-11-16

### Added
- **Phase 0 – Audit & Reusable Assessment Infrastructure**:
  - Audited existing assessment history models (`EmployeeSkillAssessment`) and verified proficiency mechanisms.
  - Preserved all historical assessment data, sources, and Excel workbook reconciliation idempotency.
- **Phase 1 – Assessment Management**:
  - Implemented configurable Assessment definitions (`assessments`) supporting multiple assessment types (`quiz`, `exam`, `practical`, `interview`, `peer_review`).
  - Implemented skill-based assessment mapping (`assessment_skills`) supporting multi-skill evaluations, target proficiency levels, and weighted scoring.
  - Implemented multi-format Question Management (`assessment_questions`) supporting `single_choice`, `multiple_choice`, `open_ended`, and `code_challenge`.
  - Configurable passing score thresholds (`passing_score_percent`), attempt limits (`max_attempts`), and time limits (`time_limit_minutes`).
- **Phase 2 – Scheduling & Assignment**:
  - Implemented time-windowed assessment sessions (`assessment_schedules`) with start time, end time, proctored flag, and timezone-aware scheduling (`timezone`).
  - Implemented employee assignments (`assessment_assignments`) tracking due dates, mandatory status, attempts used, and highest score achieved.
- **Phase 3 – Assessment Attempt Lifecycle**:
  - Designed robust `assessment_attempts` lifecycle supporting 7 discrete states: `NOT_STARTED`, `IN_PROGRESS`, `SUBMITTED`, `EXPIRED`, `UNDER_REVIEW`, `PASSED`, and `FAILED`.
  - Automatic expiration calculation based on `time_limit_minutes` and active session resumption.
  - Enforced attempt limits preventing unauthorized duplicate attempts once `max_attempts` is reached.
- **Phase 4 – Hybrid Evaluation & Anti-Degradation Rule**:
  - Automated grading engine for objective question types (`single_choice`, `multiple_choice`, `true_false`).
  - Manager manual rubric evaluation workflow (`/api/v1/assessments/attempts/{attempt_uid}/evaluate`) for subjective/open-ended questions with question-by-question scoring and written feedback.
  - **Strict Anti-Degradation Rule**: Passing an assessment creates or updates verified `EmployeeSkillAssessment` records with `Validated` or `Manager assessed` provenance; **unverified or failed assessment attempts NEVER overwrite, degrade, or diminish existing higher verified proficiency**.
- **Phase 5 – Security, Isolation & Answer Key Protection**:
  - Multi-tenant data isolation enforced by `company_id` across all endpoints (HTTP 403 Forbidden for cross-organisation access).
  - Role-based access control enforcing permissions across `employee`, `manager`, `hr_admin`, and `platform_admin`.
  - **Answer Key Protection**: Student role requests to retrieve attempt details (`AssessmentQuestionStudentOut`) strictly redact correct answers and grading rubrics.
  - Immutable audit trail (`assessment_audit_logs`) recording assessment creation, scheduling, attempt launch, submission, and evaluation.
- **Phase 6 – Frontend Assessment Portal & Workflow Integration**:
  - Created `/assessments`: Dashboard with "Assigned to Me", "Assessment Catalog", and "Scheduled Sessions" tabs.
  - Created `/assessments/[attemptUid]`: Interactive exam-taking runner with live remaining countdown timer, auto-submit on expiration, question navigator, and submission confirmation modal.
  - Created `/assessments/[attemptUid]/result`: Transcript and score card displaying pass/fail outcome, score %, verified skill promotion badge, and evaluator feedback.
  - Integrated Manager Dashboard (`/manager`): Added "Pending Assessment Reviews" section and direct evaluation modal with question responses, rubric score inputs, and verified proficiency toggle.
  - Top navigation updated in `Header.tsx` with dedicated "Assessments" portal link.
- **Phase 7 – Automated Verification**:
  - Migration `0009_assessment_management` applied to PostgreSQL dev (`roleskillmap`) and test (`roleskillmap_test`) databases, reaching exactly 67 tables.
  - Added 6 end-to-end integration tests in `backend/tests/test_v050_assessment_management.py`.
  - Complete pytest test suite: 61 passed, 1 skipped, 0 failed (100% pass rate).
  - Next.js production build: 20/20 routes compiled cleanly with 0 TypeScript/ESLint errors.

---

## [0.4.1] - 2026-11-16

### Added
- **Phase 1 – Daily Learning Task Queue (`/learning/tasks`)**:
  - Implemented standalone interactive task queue displaying today's tasks, pending backlog, completed tasks, and skipped tasks.
  - Interactive stopwatch study timer with live elapsed minutes tracking (Start $\rightarrow$ Pause $\rightarrow$ Complete Task).
  - Modal workflows: Task Completion modal logging actual study minutes and learner reflection notes; Skip Task modal with reason logging.
  - Adaptive one-click rescheduling action that shifts overdue tasks forward to future calendar dates without learner penalty or streak reset.
  - Real-time summary strip calculating scheduled tasks, pending queue, completed tasks, and study minutes (Estimated vs Actual Done).
  - Overdue warning banner with one-click bulk adaptive rescheduling.
- **Phase 2 – Employee Learning Streak Dashboard (`/learning/streaks`)**:
  - Implemented 365-day SVG/CSS activity heatmap (53 weeks $\times$ 7 days) displaying 5 intensity levels based on live PostgreSQL activity.
  - Interactive hover card on calendar cells displaying formatted date, minutes studied, and activity count.
  - Primary KPI summary cards: Current Streak (with flame animation), Longest Streak, Total Learning Hours, and Streak Freezes available (/ 2).
  - Milestone Credentials & Badges showcase for all 5 official milestones (Fast Starter, Weekly Champion, Habit Builder, Dedicated Scholar, Master Learner) with earned/locked states and requirement criteria.
- **Phase 3 – Manager Dashboard (`/manager`)**:
  - Created manager team oversight portal gated by role permissions (`manager`, `admin`, `org_admin`, `hr_admin`, `super_admin`).
  - Scoped data access: automatically filters employees to direct reports (`Employee.manager_id == current_user.employee_id`) or organisation-wide for administrators.
  - Direct-report employee cards rendering mandatory competency coverage %, overall coverage %, categorized readiness level (`Job-Ready`, `High Potential`, `Development Required`, `Assessment Incomplete`), and unassessed competency warning alert.
  - Team summary KPI metrics: Direct Reports count, Team Average Readiness %, Promotion-Ready count, and Pending Assessments count.
  - Direct navigation to inspect role standards and view employee gap analysis & roadmaps.
- **Phase 4 – Database Hardening (Migration `0008_database_hardening`)**:
  - Added foreign key constraint `fk_users_employee_id: users.employee_id -> employees.id ON DELETE SET NULL` with index `ix_users_employee_id`.
  - Normalized competency categories by seeding standard categories and adding `skills.category_slug VARCHAR(64) REFERENCES categories(slug) ON DELETE RESTRICT` with index `ix_skills_category_slug` and backfilling all 65 skills.
  - Created unified `role_responsibilities` table (`id`, `job_role_id`, `company_id`, `task_number`, `responsibility_text`, `importance`, `created_at`) with foreign keys to `job_roles(id)` and `companies(id)` on delete CASCADE.
  - Safely migrated all 72 FCPR tasks into `role_responsibilities` while preserving existing records.
- **UI Tooltip Fix**:
  - Removed native browser `title="..."` attribute from `Required Level` cell, proficiency dots, and scale filter buttons in `frontend/src/app/frameworks/[pixelId]/page.tsx`, eliminating the overlapping black browser tooltip while preserving the rich white dev hover card.
  - Created reusable component `frontend/src/components/ProficiencyBadgeTooltip.tsx` and definitions in `frontend/src/lib/proficiency.ts`.
  - Integrated `ProficiencyBadgeTooltip` into `frontend/src/app/org/roles/[roleId]/page.tsx` and `frontend/src/app/org/gaps/[employeeId]/[roleId]/page.tsx`.
- **Top Navigation Integration**:
  - Updated `frontend/src/components/Header.tsx` adding navigation items for Tasks (`/learning/tasks`), Streaks (`/learning/streaks`), and Manager (`/manager`).
- **Comprehensive v0.4.1 Automated Test Suite**:
  - Added `backend/tests/test_v041_hardening_and_dashboards.py` verifying Migration 0008 foreign keys, manager scoping and isolation, daily task queue operations, and streak heatmap data.

### Tested & Verified
- 56/56 backend integration tests passing 100% on live PostgreSQL 14.17 in 100.82s.
- Next.js production build compiling 15/15 static and dynamic routes cleanly with 0 TypeScript errors.

---

## [0.4.0] - 2026-11-16

### Added
- **Database Schema & Migrations**:
  - Created and applied Alembic migration `0006_universal_taxonomy` registering all 13 missing universal career and taxonomy tables.
  - Created and applied Alembic migration `0007_learning_module` adding `learning_resources`, `learning_plans`, `learning_plan_items`, `learning_tasks`, `learning_activities`, and `employee_streaks`.
  - Enforced strict foreign key constraints, cascade rules, and indexes across PostgreSQL databases `roleskillmap` and `roleskillmap_test`.
- **Learning Roadmap Engine (Module 4)**:
  - Multi-stage learning roadmap generation based on official gap analysis (`get_employee_role_gaps`).
  - Three-tier progression model:
    - Stage 1: Immediate / Prerequisites (mandatory skills with gap $\ge 2$ or core foundational competencies).
    - Stage 2: Core Role Skills (mandatory skills with gap $= 1$).
    - Stage 3: Advanced / Specialised Skills (preferred, developmental, or Level 4–5 competencies).
  - Deterministic study hour estimation formula calibrated to competency gap size and skill difficulty multiplier.
  - Integration with curated official ABC Technologies learning resources.
- **Daily Learning Tasks & Adaptive Rescheduling (Module 5)**:
  - Micro-learning task slicing (15, 30, 45, 60 minutes) mapped to daily employee commitments.
  - Task types: `reading` (concepts), `practice` (guided labs), `quiz` (checks), `project` (deliverables), `review` (deep dives).
  - Adaptive scheduler (`POST /api/v1/learning/tasks/reschedule`) that shifts overdue pending tasks forward to future calendar dates without learner penalty or streak reset.
- **Learning Activity & Streak Engine (Module 6)**:
  - Activity logging with immutable audit records (`LearningActivity`).
  - Daily threshold validation ($\ge 15\text{ minutes}$ or completed structured task).
  - Timezone-safe daily boundary tracking preventing duplicate same-day streak inflation.
  - Streak freeze / grace period mechanism: automatically protects 1 missed day if a freeze is available; replenishes 1 freeze every 14 active days (capped at 2).
  - 365-day GitHub-style activity heatmap endpoint (`GET /api/v1/learning/activity-heatmap`) with 5 intensity levels.
  - Milestone motivational badges: Fast Starter (3 days), Weekly Champion (7 days), Habit Builder (14 days), Dedicated Scholar (30 days), Master Learner (100 days).
- **Assessments & Career Readiness Indicators (Module 7)**:
  - Multi-source assessment workflows supporting `Self-assessed`, `Manager assessed`, and `Validated` official provenances.
  - Transparent career readiness calculation (`GET /api/v1/org/employees/{id}/career-readiness/{role_id}`):
    - Mandatory competency coverage %.
    - Overall competency coverage %.
    - Assessment coverage %.
    - Transparent handling of unassessed competencies (never replaces missing evaluations with zero or assumed failure).
    - Categorized readiness levels: `Job-Ready`, `High Potential`, `Development Required`, and `Assessment Incomplete`.
- **Provider-Independent AI Service (Module 8)**:
  - Abstract base provider `LLMProvider` in `app/ai/provider.py`.
  - Configurable `OpenAICompatibleLLMProvider` supporting standard OpenAI endpoints, Ollama, vLLM, LocalAI, OpenRouter, and Groq.
  - Deterministic `StubLLMProvider` containing 50+ role templates.
  - Automated retry with exponential backoff on transient HTTP errors (429, 500, 502, 503).
  - Graceful fallback: when the AI endpoint is unreachable or times out, the service transparently serves from the verified deterministic catalog without failing or blocking core workflows.
- **Next.js Frontend Integration**:
  - Integrated Career Readiness Indicator badge and warning banner into Role Explorer & Gap Analysis page (`/org/gaps/[employeeId]/[roleId]`).
  - Added interactive "Generate Learning Roadmap" action button with daily commitment selector (15, 30, 45, 60 mins).
  - Rendered multi-stage roadmap breakdown with progress indicators and curated learning resource cards.

### Changed
- Hardened multi-organisation RBAC permissions in `app/auth.py` and `ck_users_role` check constraint, supporting `super_admin`, `org_admin`, `hr_admin`, `manager`, and `employee`.
- Fixed collection crawler deduplication precedence to properly recognize validated duplicates.
- Added `"typecheck": "tsc --noEmit"` script to `frontend/package.json`.

### Fixed
- Fixed PostgreSQL `UndefinedTable` error by creating migration `0006_universal_taxonomy`.
- Fixed Alembic `StringDataRightTruncation` by strictly enforcing revision string lengths $\le 32\text{ characters}$.
- Cleaned up unused imports and ESLint warnings across Next.js pages.

### Tested & Verified
- 52 backend integration tests passing 100% on live PostgreSQL 14.17.
- Next.js production build compiling 12/12 static and dynamic routes cleanly with 0 TypeScript errors.

