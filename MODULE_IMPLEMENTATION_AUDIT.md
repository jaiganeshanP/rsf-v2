# Role Skill Framework (RSF) — Module Implementation Audit

**Audit Target:** 20 Modules from Reference Application vs. RSF Codebase  
**Verification Criteria:**  
- Route exists and renders
- Backend API endpoints return real database records
- Database mutations persist and reload on refresh
- Multi-tenant isolation is strictly maintained
- Audit trails and change history records are written

---

## 1. 20-Module Detailed Audit

### M01: Overview
- **Reference Function:** Platform summary and high-level skill statistics.
- **RSF Implementation:** Context-aware routing:
  - Super Admin: `/admin` (`GET /api/v1/intelligence/summary`, `GET /api/v1/admin/health`)
  - Org & HR Admin: `/` (`GET /api/v1/intelligence/summary`)
  - Manager & Dept Head: `/manager` (`GET /api/v1/org/employees`)
  - Employee: `/me` (`GET /api/v1/me/skills`)
- **Status:** **VERIFIED**

### M02: Organizations
- **Reference Function:** Company management, departments, and user directory.
- **RSF Implementation:** `/org` with tabs for Organization Settings, Departments, People, and Career Levels. Backed by `Company`, `Department`, `Employee`, and `User` models with cycle-safe hierarchy checks.
- **Status:** **VERIFIED**

### M03: Global Skill Library
- **Reference Function:** Central skill definitions, search, categorization.
- **RSF Implementation:** `/skills` with instant search, 8 standardized skill categories, synonym aliasing, and global vs tenant scope toggling.
- **Status:** **VERIFIED**

### M04: Role Catalog
- **Reference Function:** Role definitions, responsibilities, and tracks.
- **RSF Implementation:** `/roles` and `/roles/[id]` displaying Industry $\to$ Job Family $\to$ Role $\to$ Career Level hierarchy with canonical role disambiguation.
- **Status:** **VERIFIED**

### M05: Library Approvals
- **Reference Function:** Review and approval of proposed global skill additions.
- **RSF Implementation:** `/library/approvals` powered by `TaxonomyReviewQueue` and `POST /api/v1/taxonomy/role-requests/{id}/review`.
- **Status:** **VERIFIED**

### M06: Market Intelligence
- **Reference Function:** External role and skill insights.
- **RSF Implementation:** `/sources` and `/sources/[sourceId]` connecting O*NET, ESCO, and SSG frameworks with license attribution and freshness tracking.
- **Status:** **VERIFIED**

### M07: Data Checks
- **Reference Function:** Framework data quality and validation issue inspection.
- **RSF Implementation:** `/admin/health` backed by `data_quality_service.py` to identify orphaned skills, cyclic department trees, and broken crosswalks.
- **Status:** **VERIFIED**

### M08: To-do Inbox
- **Reference Function:** Pending review queue and actionable tasks.
- **RSF Implementation:** Split into `/approvals` (for pending framework changes and evidence validations) and `/learning/tasks` (for individual employee development actions).
- **Status:** **VERIFIED**

### M09: Framework Explorer
- **Reference Function:** Role-to-skill relationships and proficiency expectations.
- **RSF Implementation:** `/org/manage` and `/frameworks/[pixelId]` providing a matrix view of roles, mapped skills, required levels (L1–L5), and Pixel ID crosswalks.
- **Status:** **VERIFIED**

### M10: Skill Library (Tenant/Local)
- **Reference Function:** Local organization-specific skill repository.
- **RSF Implementation:** `/skills` with tenant scoping filter (`GET /api/v1/skills?scope=organisation`). Protects proprietary skills from polluting the global taxonomy.
- **Status:** **VERIFIED**

### M11: Role Evolution
- **Reference Function:** Changing role requirements and emerging skills.
- **RSF Implementation:** `/evolution` powered by `TrendTaxonomy` and `EvolutionSignal` tracking emerging, stable, and declining skills per discipline.
- **Status:** **VERIFIED**

### M12: Approvals (Framework)
- **Reference Function:** Change management for role-skill framework updates.
- **RSF Implementation:** `/approvals` enforcing Maker-Checker governance. Prevents unilateral production overwrites and prohibits self-approvals.
- **Status:** **VERIFIED**

### M13: Proficiency Levels
- **Reference Function:** Skill assessment standards and level descriptors.
- **RSF Implementation:** `/proficiency` displaying the standard 5-level scale (Awareness, Novice, Proficient, Advanced, Expert) with behavioral anchors.
- **Status:** **VERIFIED**

### M14: My Employees
- **Reference Function:** Employee roster and management.
- **RSF Implementation:** `/org` (People Tab) and `/manager` displaying direct reports, reporting lines, departments, and active statuses.
- **Status:** **VERIFIED**

### M15: Assessments
- **Reference Function:** Skill evaluation and tests.
- **RSF Implementation:** `/assessments` supporting multi-method diagnostics, technical quizzes, and manager evaluations with an 80% passing threshold.
- **Status:** **VERIFIED**

### M16: Skill Gaps
- **Reference Function:** Capability comparison between current and required skills.
- **RSF Implementation:** Formula: $\text{Gap} = \max(\text{Required} - \text{Current}, 0)$. Distinguishes "Unassessed" from L0. Available on `/org` (Heatmap), `/gaps`, and `/me`.
- **Status:** **VERIFIED**

### M17: Skills (Personal Profile)
- **Reference Function:** Personal skill profile and self-declaration.
- **RSF Implementation:** `/me` maintaining tripartite proficiency: Self-Assessed, Manager-Assessed, and Validated level with evidence attachments.
- **Status:** **VERIFIED**

### M18: Your Journey
- **Reference Function:** Personal career development tracking.
- **RSF Implementation:** `/me/skills/journey` and `/learning/tasks` tracking daily learning streaks, active tasks, and milestone completions.
- **Status:** **VERIFIED**

### M19: Career Mobility
- **Reference Function:** Career exploration and adjacent role pivots.
- **RSF Implementation:** `/mobility` and `/moves` calculating skill overlap %, points to close, transition difficulty, and private aspirations.
- **Status:** **VERIFIED**

### M20: Workforce Analytics
- **Reference Function:** Organizational capability insights and trends.
- **RSF Implementation:** `/intelligence` and `/planning` providing capability heatmaps, pipeline health, and $n < 5$ privacy suppression.
- **Status:** **VERIFIED**

## Local module acceptance follow-up, 30 November 2026

Framework Generator passed a real Ollama generation and PostgreSQL reuse through the browser application's API proxy. Output remained in Needs Review. Pixel Courses authenticated external read access passed. Enterprise acceptance remains open for remaining browser and backend failures, live cloud fallback, and migration parity.
