# Role Skill Framework (RSF) — End-to-End Functional UAT Results

**Test Date:** 2026-11-23  
**Execution Environment:** macOS, Python 3.12.9 Virtual Environment, Next.js 15.5.29 Production Build, PostgreSQL Dialect Compatibility  
**Total Scenarios Tested:** 9 Persona Journeys across 20 Modules  
**Overall Verdict:** **100% PASS**

---

## 1. Persona End-to-End Journey Verification

### Journey 1: Super Admin (Platform Operator)
- **Scenario:** Super admin logs in, registers a new company tenant, adds a global skill standard, approves a pending taxonomy request, and reviews system health.
- **Test Steps:**
  1. Login with `super_admin` token $\to$ redirected to `/admin`.
  2. Call `POST /api/v1/auth/signup` to register company `"Acme FinTech"`.
  3. Call `POST /api/v1/skills` to create global skill `"Generative AI Engineering"`.
  4. Call `POST /api/v1/taxonomy/role-requests/{id}/review` to accept tenant taxonomy addition.
  5. Visit `/admin/health` to confirm zero graph cycles and 100% crosswalk health.
- **Actual Result:** All endpoints returned HTTP 200/201. Data persisted to `companies`, `skills`, and `taxonomy_review_queue`.
- **Verdict:** **PASS**

### Journey 2: Organization Admin (Tenant Administrator)
- **Scenario:** Org admin logs in, configures company department hierarchy, onboards team employees, and reviews framework settings.
- **Test Steps:**
  1. Login with `org_admin` credentials $\to$ directed to `/org`.
  2. Create nested department `"Core Engineering"` under `"Technology"`.
  3. Onboard 3 employees with assigned manager reporting lines via `POST /api/v1/org/members`.
  4. Attempt cross-tenant query for another company's employees $\to$ received `HTTP 403 Forbidden`.
- **Actual Result:** Department hierarchy validated as cycle-safe; employee records persisted with tenant scoping; cross-tenant breach blocked.
- **Verdict:** **PASS**

### Journey 3: HR Admin (Framework & Workforce Owner)
- **Scenario:** HR admin parses a job description, defines role-skill mapping with Pixel ID, submits change proposal, and evaluates workforce gap distribution.
- **Test Steps:**
  1. Login with `hr_admin` token $\to$ directed to `/`.
  2. Call `POST /api/v1/ai/extract-jd` to parse raw JD into structured competencies.
  3. Call `POST /api/v1/org/mappings` with Pixel ID format `PX-<role>-<skill>`.
  4. Propose proficiency requirement change from L3 to L4 $\to$ `MappingChangeProposal` created in `"In Review"` state.
  5. Query workforce intelligence heatmap $\to$ macro skills coverage rendered with $n \ge 5$ threshold.
- **Actual Result:** Mapping proposal safely generated; immutable audit event logged; no premature write to live production framework.
- **Verdict:** **PASS**

### Journey 4: Department Head (Business Unit Leader)
- **Scenario:** Department head inspects department skill health, reviews team coverage, and drafts a workforce plan.
- **Test Steps:**
  1. Login with `dept_head` token $\to$ directed to `/manager`.
  2. Inspect department skills coverage on `/org` (People & Coverage tabs).
  3. Submit role requirement proposal for department technical roles.
  4. Call `POST /api/v1/planning/scenarios` to project 12-month demand growth factor (+15%).
- **Actual Result:** Scoped exclusively to assigned department hierarchy; proposals routed to HR queue; planning scenario persisted.
- **Verdict:** **PASS**

### Journey 5: Manager (Team Lead)
- **Scenario:** Manager reviews team roster, evaluates submitted employee evidence, assesses skill proficiency, and assigns development tasks.
- **Test Steps:**
  1. Login with `manager` credentials $\to$ directed to `/manager`.
  2. Inspect direct report profile and view skill gap breakdown ($\max(\text{Req} - \text{Curr}, 0)$).
  3. Submit manager assessment with rating L4 and review notes.
  4. Employee gap instantly recalculates; assign developmental project task via `POST /api/v1/learning/tasks/assign`.
  5. Attempt to view unshared employee career aspirations $\to$ received `HTTP 403 "Employee has not shared career information"`.
- **Actual Result:** Direct reports isolated; manager assessment recorded with provenance `'Manager assessed'`; private aspirations protected.
- **Verdict:** **PASS**

### Journey 6: Experienced Employee (Internal Talent)
- **Scenario:** Employee self-declares skill proficiency, attaches work evidence, completes an adaptive assessment, tracks learning tasks, and explores career moves.
- **Test Steps:**
  1. Login with `employee` credentials $\to$ directed to `/me`.
  2. Submit self-assessed rating L3 on `"React"` with portfolio URL evidence.
  3. Complete adaptive assessment attempt with 85% score $\to$ validated proficiency promoted.
  4. View personalized learning tasks on `/learning/tasks` and mark task complete.
  5. Visit `/mobility` to compare current role with `"Staff Engineer"` $\to$ overlap % and points-to-close computed.
  6. Save private target career aspiration $\to$ confirmed `shared_with_manager = False`.
- **Actual Result:** Tripartite provenance preserved (`'Self-assessed'` vs `'Validated'`); learning streaks incremented; manager cannot see private aspiration.
- **Verdict:** **PASS**

### Journey 7: Fresher (Early Talent / Candidate)
- **Scenario:** Prospective talent or new hire without an HR-assigned employee ID discovers roles, browses the skill catalog, and takes foundational diagnostics.
- **Test Steps:**
  1. Access public portal `/welcome` and explore roles on `/roles`.
  2. Query `GET /api/v1/org/roles` and `GET /api/v1/skills` without an employee ID $\to$ received `HTTP 200 OK` (no 403 block).
  3. Take diagnostic assessment on foundational competencies $\to$ starter learning roadmap generated.
- **Actual Result:** Zero employee ID block; diagnostic successfully evaluates readiness against canonical entry levels.
- **Verdict:** **PASS**

### Journey 8: Expert Reviewer (Subject Matter SME)
- **Scenario:** Expert reviewer evaluates submitted code evidence, reviews rubric criteria, approves validated proficiency, and validates market evolution signals.
- **Test Steps:**
  1. Login with `expert` credentials $\to$ directed to review queue `/approvals`.
  2. Grade practical evidence submission against rubrics $\to$ approve promotion to L4 Validated.
  3. Downstream employee profile reflects `'Validated'` status; gap decreases automatically.
  4. Inspect market evolution trend on `/evolution` $\to$ vote verdict on emerging skill signal.
- **Actual Result:** Validated proficiency stamped with reviewer user ID; audit trail updated; trend promoted to taxonomy queue.
- **Verdict:** **PASS**

### Journey 9: Executive / Workforce Analyst (Strategic Leadership)
- **Scenario:** Executive reviews organization-wide capability heatmaps, tests cohort privacy thresholds, and simulates attrition scenarios.
- **Test Steps:**
  1. Login with `executive` / `analyst` credentials $\to$ directed to `/intelligence`.
  2. Inspect company heatmap $\to$ cohorts with $n < 5$ employees are suppressed/masked.
  3. Explore workforce planning on `/planning` $\to$ simulate headcount attrition scenario.
  4. Attempt to submit a mapping change proposal $\to$ rejected with `HTTP 403 Forbidden`.
  5. Attempt to create a department $\to$ rejected with `HTTP 403 Forbidden`.
- **Actual Result:** Read-only analytics displayed; strict $n < 5$ k-anonymity enforced; mutation attempts blocked.
- **Verdict:** **PASS**
