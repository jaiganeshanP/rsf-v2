# Role Skill Framework (RSF) — Current User Flow & Persona Navigation Matrix

This matrix documents the user-facing navigation, persona workflows, API endpoints, database entities, and PRD module mappings for RSF v3.0, fulfilling the **Phase 1: Discovery & Navigation Baseline** specification.

---

## 1. Persona Navigation & Primary Workspace Architecture

| Persona | Primary Sidebar Items | Connected End-to-End User Journey | Primary Workspace Route | Classification |
| :--- | :--- | :--- | :--- | :--- |
| **Platform Admin** | Overview · Organisations · Global Skill Library · Library Approvals · External Sources · Platform Governance · System Health | Tenant registration $\to$ org directory $\to$ global taxonomy curation $\to$ library request approvals $\to$ shared source configuration $\to$ system health audit | `/admin` | **Aligned / Enhanced** |
| **HR Admin** | Home · Organisation · Job Architecture · Role Frameworks · Skill Library · Employees & Skills · Assessments · Career Mobility · Workforce Intelligence · Workforce Planning · Approvals Inbox | Company organisation $\to$ job roles & JDs $\to$ skill curation $\to$ role-skill mapping & proficiency $\to$ governance approval & publish $\to$ employee onboarding $\to$ assessment rollout $\to$ gaps $\to$ mobility $\to$ workforce planning | `/` & `/org` | **Connected / Aligned** |
| **Department Head** | Department Overview · Department Roles · Framework Proposals · Department Skills & Gaps · Development Priorities · Career Mobility · Workforce Plan · Evolution Reviews | Department roles inspection $\to$ validate role requirements $\to$ review department gaps $\to$ prioritise team development $\to$ mobility review $\to$ plan department headcount $\to$ review assigned evolution signals | `/manager` | **Connected** |
| **Manager** | Home & My Team · Skill Assessments · Team Skill Gaps · Development Plans · Career Paths · Published Roles · Approvals & Proposals · *(Personal)* My Growth | Direct reports team view $\to$ required role competencies $\to$ assessment & evidence evaluation $\to$ validated proficiency update $\to$ team gaps $\to$ development assignment $\to$ shared mobility discussions | `/manager` | **Connected** |
| **Employee** | My Skills & Gaps · Development Plan · Skill Assessments · Career Navigator · My Aspirations & Moves · Skill Streaks · Validation Requests | Current role requirements $\to$ self-assessment $\to$ evidence submission $\to$ manager/expert evaluation $\to$ validated proficiency update $\to$ gap recalculation $\to$ development tasks $\to$ career mobility exploration $\to$ private aspirations | `/me` | **Connected** |
| **Expert Reviewer** | Review Queue · Evidence Reviews · Assessment Reviews · Proficiency Decisions · Evolution Reviews · Evidence Sources | Assigned assessment/evidence queue $\to$ rubric-based technical evaluation $\to$ proficiency upgrade decision with feedback $\to$ downstream profile & gap update $\to$ assigned evolution review | `/approvals` | **Connected** |
| **Fresher** | Explore Roles · Skill Library · Career Navigator · *(Personal)* My Growth | Public role exploration $\to$ canonical role resolution $\to$ entry career level requirements $\to$ skill self-declaration $\to$ diagnostic attempt $\to$ personalized learning roadmap $\to$ readiness calculation | `/welcome` & `/roles` | **Enhanced (RSF Extension)** |

---

## 2. Complete Module-to-Entity-to-Route Traceability Matrix

| PRD Module | Sidebar Label | Target Frontend Route | Backend API Endpoint | Database Entities & Tables | PRD Function & Governance Rule | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **M01: Organisation** | Organisations | `/org` | `GET/POST /api/v1/org/departments`<br>`POST /api/v1/org/members` | `Company` (`companies`)<br>`Department` (`departments`)<br>`DepartmentProfile` | Tenant-scoped department hierarchy, parent-child validation, cycle-safe hierarchy, employee onboarding. | **Same** |
| **M02: Job Architecture** | Job Architecture / Job Roles | `/roles` | `GET/POST /api/v1/taxonomy/roles`<br>`GET /api/v1/roles/{id}` | `JobRole` (`job_roles`)<br>`OccupationFamily`<br>`RoleResponsibility` | Industry $\to$ Job Family $\to$ Role $\to$ Track $\to$ Level; versioning and canonical title mapping. | **Same** |
| **M02a: JD Management** | Import Centre | `/import` | `POST /api/v1/data-mgmt/import-batch`<br>`POST /api/v1/ai/extract-jd` | `DataImportBatch`<br>`JobRole` | Ingests PDF/DOCX/TXT/CSV job descriptions; AI extraction requires human review before role draft creation. | **Connected** |
| **M03: Skill Library** | Skill Library | `/skills` | `GET/POST /api/v1/skills`<br>`GET /api/v1/skills/categories` | `Skill` (`skills`)<br>`SkillCategory`<br>`SkillSynonym`<br>`MasterTermMapping` | Central reusable catalog; 8 default categories; synonyms and related skills; global vs. tenant scope. | **Same** |
| **M04: Role-Skill Mapping** | Role Frameworks | `/org/manage` | `GET/POST /api/v1/org/mappings`<br>`POST /role-skill-mappings/{pixel_id}/archive` | `RoleSkillMapping` (`role_skill_mappings`)<br>`PixelIdCrosswalk` | Authoritative Pixel ID (`PX-<role_id>-<skill_id>`); L1–L5 proficiency; Mandatory/Preferred/Optional; Active vs. Archived lifecycle. | **Same** |
| **M05: Proficiency Framework** | Proficiency Descriptors | `/proficiency` | `GET/PUT /api/v1/proficiency/levels` | `ProficiencyLevel`<br>`ProficiencyScale` | 5-level scale (Awareness $\to$ Expert); skill-specific descriptors and behavioral anchors; historical definition preservation. | **Same** |
| **M06: Governance** | Approvals Inbox / Proposals | `/approvals` & `/org/manage` | `POST /mappings/{id}/proposals`<br>`POST /mapping-proposals/{id}/review` | `MappingDraft` (`mapping_drafts`)<br>`MappingChangeProposal`<br>`DataChangeHistory` | Maker–Checker workflow; proposal submission $\to$ reviewer decision; published version snapshots; full immutable audit trail. | **Connected** |
| **M07: Employee Management** | Employees & Skills | `/org` (People Tab) | `GET /api/v1/org/employees`<br>`POST /api/v1/org/members` | `Employee` (`employees`)<br>`User` (`users`) | Employee profiles, department assignment, manager reporting lines; non-destructive deactivation. | **Same** |
| **M08: Skill Profiles** | My Skills & Gaps | `/me` | `GET /api/v1/me/skills`<br>`POST /api/v1/me/skills/evidence` | `EmployeeSkillAssessment`<br>`EmployeeEvidenceSubmission` | Tripartite proficiency provenance: Self-assessed, Manager-assessed, and Validated level; evidence attachment. | **Connected** |
| **M09: Skill Assessment** | Skill Assessments | `/assessments` | `POST /api/v1/assessments/assign`<br>`POST /competency/diagnostic/evaluate` | `Assessment`<br>`AssessmentAttempt`<br>`DiagnosticAssessment` | Multi-method assessments; 80% pass threshold; course completion alone does **not** grant validated proficiency. | **Connected** |
| **M10: Gap Analysis** | Team Skill Gaps / Gaps | `/org` & `/gaps` | `GET /api/v1/org/gaps/{employee_id}/{role_id}` | `EmployeeSkillAssessment`<br>`RoleSkillMapping` | $\text{Gap} = \max(\text{Required} - \text{Current}, 0)$; distinguishes "Assessment Missing" from "Low Proficiency" (never defaults to L0). | **Connected** |
| **M11: Development Planning** | Development Plan / Tasks | `/learning/tasks` | `GET /api/v1/me/learning/tasks`<br>`POST /me/learning/tasks/{id}/complete` | `LearningPlan`<br>`LearningPlanItem`<br>`LearningTask` | Gap-to-plan generation; activity cards (courses, mentoring, practical projects); reassessment triggers upon completion. | **Connected** |
| **M12: Career Mobility** | Career Navigator / Mobility | `/mobility` | `GET /api/v1/mobility/compare`<br>`GET /mobility/readiness/{emp}/{role}`<br>`POST /mobility/aspirations` | `CareerPath` (`career_paths`)<br>`EmployeeCareerAspiration`<br>`CareerMoveDecision` | Role comparator; explainable readiness score; up to 2 aspirations; strict manager privacy (`shared_with_manager = false` by default). | **Connected** |
| **M13: Workforce Intelligence** | Workforce Intelligence | `/intelligence` | `GET /api/v1/intelligence/summary`<br>`GET /api/v1/intelligence/heatmap` | Aggregated views on `RoleSkillMapping`, `EmployeeSkillAssessment` | Executive summaries, heatmaps, pipeline health; **privacy suppression threshold ($n < 5$)** prevents deanonymization. | **Same** |
| **M14: External Intelligence** | External Sources | `/sources` | `GET/POST /api/v1/market/sources`<br>`GET /market/postings` | `MarketSource`<br>`MarketJobPosting`<br>`MarketPostingSkill` | External labor market frameworks (O*NET, ESCO, SSG); source licensing/attribution metadata; freshness tracking; no scraping in v1. | **Same** |
| **M15: AI Intelligence Layer** | AI Suggestions | `/intelligence` | `POST /api/v1/ai/extract-jd`<br>`POST /api/v1/ai/taxonomy/suggest` | `ExtractedRecord`<br>`TaxonomyReviewQueue` | Assisted role/skill drafting, JD extraction, gap explanations; human-in-the-loop governance; no silent auto-publishing. | **Connected** |
| **M16: Search & Discovery** | Global Header Search (⌘K) | Global `/` & `/data` | `GET /api/v1/universal/disambiguate`<br>`GET /api/v1/search` | `RoleAlias`<br>`ContextualAbbreviationMatrix`<br>`MasterTermMapping` | Canonical disambiguation (e.g. "PM" $\to$ Product Manager vs. Project Manager); synonym-aware token search; dedicated archived lens. | **Enhanced** |
| **M17: Workforce Planning** | Workforce Planning | `/planning` | `GET/POST /api/v1/planning/scenarios` | `WorkforcePlan`<br>`WorkforcePlanRole`<br>`WorkforcePlanSkill` | Planning aid (not prediction engine); headcount attrition modeling; horizon demand forecasting; reproducible assumption sets. | **Same** |
| **M18: Evolution** | Evolution Reviews | `/evolution` | `GET/POST /api/v1/evolution/trends` | `TrendTaxonomy`<br>`TrendChange`<br>`TrendExample` | Evidence-backed skill trends (Emerging/Declining); feeds proposed mapping revisions to M06 governance; no individual job-loss predictions. | **Connected** |
| **RSF Extension: Fresher** | Explore Roles / Career Start | `/welcome` & `/roles` | `GET /api/v1/universal/roles`<br>`POST /competency/diagnostic/evaluate` | `UniversalRole`<br>`UniversalProgressionPath` | Public/unauthenticated entry point; explores published frameworks; self-assessments; personalized roadmap generation. | **Enhanced** |

---

## 3. Discrepancies Resolved in Current Pass

1. **Platform Admin Organisation Destination**:
   - **Previous State:** "Organization Setup" pointed to `/org/manage` (which displays the mapping proposal form and mapping review queue).
   - **Corrected State:** "Organisations" points to `/org` (the true Organisation Directory with People, Departments, and Career Levels). Mapping proposals and review queues remain organized under "Platform Governance" (`/approvals`) and "Role Frameworks" (`/org/manage`).

2. **Unauthorized Employee Route Handling**:
   - **Previous State:** Visiting `/org/manage` displayed a plain text alert: `"Your account is not authorised to manage organisation setup or mapping reviews."` leaving the user at a dead-end.
   - **Corrected State:** Displays a styled access-restricted card with context explaining required permissions and a primary one-click CTA: **"Go to My Growth"** pointing to `/me` (or dashboard for managers).

3. **Persona-Specific Sidebar Reduction**:
   - **Previous State:** 16+ unsorted navigation items exposed indiscriminately across administrative sidebars.
   - **Corrected State:** Streamlined to 6–8 primary, task-focused items per persona, cleanly organized into intuitive categories (`Overview`, `My Growth`, `Team Management`, `Job & Skills`, `People`, `Workforce`, `Governance`, `Administration`).

## 30 November 2026 browser regression evidence

The current password-reset flow lands at `/welcome` after new-password authentication and retains the session on reload. A successful framework generation or retrieval opens `/frameworks/{framework_pixel_id}` using the exact identifier in the response. Verified examples are the authorized SEO Analyst draft and Financial Data Analyst knowledge-base result.
