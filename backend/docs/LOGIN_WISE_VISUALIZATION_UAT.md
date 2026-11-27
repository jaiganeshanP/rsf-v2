# RSF — Login-Wise Visualization & UAT Verification

This report documents the User Acceptance Testing (UAT) for each of the 9 persona logins in the Role Skill Framework application. All flows were verified with browser automation and real PostgreSQL backend services.

---

## 1. Persona 1: Platform Super Admin (`superadmin@platform.demo`)

- **Route**: `/welcome`, `/superadmin`, `/admin/governance`
- **Greeting**: "Good [morning/afternoon/evening], Platform Super Admin"
- **Title**: "Super Admin Command Center"
- **Role Badge**: "Platform Super Admin"
- **Visualizations**:
  - **Hero**: Global Skill Taxonomy Distribution across Enterprise Domains (Bar chart displaying skills per domain).
  - **Supporting Chart 1**: Tenant Distribution by Industry (Doughnut / Pie breakdown of FinEdge, HealthPulse, RetailNext).
  - **Supporting Chart 2**: Emerging vs Declining Skill Trends (Bar comparison of rising skills e.g., AI/ML vs declining legacy skills).
  - **Contextual Insights**: AI-Powered System Diagnostics, Duplicate Pixel ID monitor, Unapproved Framework Alerts.
- **Controls & Actions**:
  - Provision New Tenant Modal (Only visible to Platform / Super Admin).
  - View Global Skill Taxonomy link.
  - Audit Trail inspection link.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p1-superadmin.png` (PASS)

---

## 2. Persona 2: Organization Admin (`admin@finedge.demo` / `orgadmin@finedge.demo`)

- **Route**: `/welcome`, `/org`, `/org/manage`
- **Greeting**: "Good [morning/afternoon/evening], FinEdge Admin"
- **Title**: "Organisation Administration"
- **Role Badge**: "Organisation Admin"
- **Visualizations**:
  - **Hero**: Workforce Architecture & Department Skill Coverage (Radar / Multi-bar chart showing coverage across departments).
  - **Supporting Chart 1**: Framework Role Completeness (Ratio of published roles to total defined roles).
  - **Supporting Chart 2**: Active Mapped Skills by Proficiency Tier.
  - **Contextual Insights**: Missing Level Guidance alert if unmapped roles exist; Real compliance readiness index.
- **Controls & Actions**:
  - Department filter (Risk, Technology, Operations).
  - Onboard Member action (scoped to tenant `C001`).
  - Framework roles inspection.
  - Scoped data exports (CSV / XLSX restricted to `C001`).
  - *Unauthorized Platform Tenant Creation hidden and rejected with 403.*
- **Verification Evidence**: `docs/audit-evidence/dashboard-p2-orgadmin.png` (PASS)

---

## 3. Persona 3: HR Admin (`hr@finedge.demo`)

- **Route**: `/welcome`, `/intelligence`, `/frameworks`
- **Greeting**: "Good [morning/afternoon/evening], Priya Sharma"
- **Title**: "Strategic HR Workforce Intelligence"
- **Role Badge**: "HR Administrator"
- **Visualizations**:
  - **Hero**: Workforce Skill-Gap Heatmap across Departments and Roles.
  - **Supporting Chart 1**: Critical Role Readiness vs Talent Deficit Index.
  - **Supporting Chart 2**: Learning Onboarding Trajectory and Completion Velocity.
  - **Contextual Insights**: High-risk skill deficits highlighted with automated intervention recommendations.
- **Controls & Actions**:
  - Department and Role filter selectors.
  - Trigger Framework Generation workflow.
  - Export Skill Gap Audit.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p3-hradmin.png` (PASS)

---

## 4. Persona 4: Department Head (`depthead@finedge.demo`)

- **Route**: `/welcome`, `/intelligence`
- **Greeting**: "Good [morning/afternoon/evening], Marcus Vance"
- **Title**: "Department Capability Intelligence"
- **Role Badge**: "Department Head (Risk Analytics)"
- **Visualizations**:
  - **Hero**: Department Capability Distribution across Sub-teams (Risk Models, Compliance Analytics).
  - **Supporting Chart 1**: Skill Benchmarking vs Company Baseline.
  - **Supporting Chart 2**: 90-Day Skill Evolution Trends within the department.
- **Controls & Actions**:
  - Sub-team drill-down selector.
  - Department resource gap prioritization.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p4-depthead.png` (PASS)

---

## 5. Persona 5: Manager (`manager@finedge.demo`)

- **Route**: `/welcome`, `/manager`, `/assessments`
- **Greeting**: "Good [morning/afternoon/evening], Sarah Jenkins"
- **Title**: "Team Capability Matrix & Reviews"
- **Role Badge**: "Engineering Manager"
- **Visualizations**:
  - **Hero**: Team Skill Matrix & Competency Heatmap (Rows: Direct Reports; Columns: Critical Role Skills).
  - **Supporting Chart 1**: Team Proficiency Distribution (Foundational, Intermediate, Advanced, Expert).
  - **Supporting Chart 2**: Pending Proficiency Validations & Review Queue Velocity.
- **Controls & Actions**:
  - Direct report selector.
  - Inline Proficiency Assessment Approval / Rejection modal.
  - Maker-checker compliance check: Self-approval prohibited.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p5-manager.png` (PASS)

---

## 6. Persona 6: Employee (`employee@finedge.demo`)

- **Route**: `/welcome`, `/me`, `/mobility`
- **Greeting**: "Good [morning/afternoon/evening], Alex Chen"
- **Title**: "Personal Skill DNA & Career Readiness"
- **Role Badge**: "Senior Analyst"
- **Visualizations**:
  - **Hero**: Personal Skill DNA Radar (Self-assessed vs Verified vs Target Role benchmark).
  - **Supporting Chart 1**: Target Role Readiness Breakdown (`Senior Risk Data Analyst` match score: 78%).
  - **Supporting Chart 2**: Skill Gap Level Breakdown (`Completed ✓`, `Unassessed (Unknown)`, `-1 Level Gap`).
- **Gamification Removal Proof**:
  - Streak flame badge: **ABSENT**.
  - Gamification calendar: **ABSENT**.
  - Daily login streak counter: **ABSENT**.
  - Real task completion velocity: **PRESENT & VERIFIED**.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p6-employee.png` (PASS)

---

## 7. Persona 7: Fresher (`fresher@finedge.demo`)

- **Route**: `/welcome`, `/me`, `/learning/tasks`
- **Greeting**: "Good [morning/afternoon/evening], Rahul Verma"
- **Title**: "Career Launchpad & Learning Roadmap"
- **Role Badge**: "Graduate Trainee"
- **Visualizations**:
  - **Hero**: Foundational Skill Acquisition & Onboarding Trajectory.
  - **Supporting Chart 1**: Core Role Milestones & Learning Module Completion.
  - **Supporting Chart 2**: Peer Cohort Benchmark Index.
- **Controls & Actions**:
  - Start Onboarding Task button.
  - Request Mentorship / Competency Review.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p7-fresher.png` (PASS)

---

## 8. Persona 8: Expert Reviewer (`expert@finedge.demo`)

- **Route**: `/welcome`, `/learning/validation`
- **Greeting**: "Good [morning/afternoon/evening], Dr. Aris Thorne"
- **Title**: "Skill Validation & Governance Intelligence"
- **Role Badge**: "Domain Expert Reviewer"
- **Visualizations**:
  - **Hero**: Validation Queue Distribution by Domain and Skill Cluster.
  - **Supporting Chart 1**: Review Turnaround Velocity (24h SLA compliance).
  - **Supporting Chart 2**: Inter-Rater Reliability & Verification Accuracy score.
- **Controls & Actions**:
  - Validation queue item selector.
  - Evidence review and rubric grading drawer.
  - Endorse / Revise / Reject decision controls.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p8-expert.png` (PASS)

---

## 9. Persona 9: Executive / Analyst (`executive@finedge.demo`)

- **Route**: `/welcome`, `/intelligence`, `/planning`
- **Greeting**: "Good [morning/afternoon/evening], Elena Rostova"
- **Title**: "Executive Workforce Strategy & Planning"
- **Role Badge**: "Chief Strategy Officer"
- **Visualizations**:
  - **Hero**: Strategic Enterprise Capability Index vs Market Demand.
  - **Supporting Chart 1**: Scenario Simulation Projection (Headcount vs Skill Need).
  - **Supporting Chart 2**: Talent Mobility Inflow / Outflow Flowchart.
- **Privacy & Governance**:
  - Differential Privacy ($n \ge 5$) enforced on all workforce aggregations.
  - Read-only strategic access; mutation controls disabled.
- **Verification Evidence**: `docs/audit-evidence/dashboard-p9-executive.png` (PASS)

