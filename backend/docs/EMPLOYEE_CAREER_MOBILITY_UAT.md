# RSF — Employee Career Mobility & Role Intelligence UAT

This report documents the verification of employee career mobility, source role resolution, aspiration independence, skill gap calculations, and personalized development plans.

---

## 1. Dynamic Source Role Resolution

- **Problem Addressed**: Previously, the career mobility page attempted to use the user's permission role (`employee`) instead of their organizational job title (`Senior Risk Data Analyst`). Furthermore, users without an explicit `employee_id` in their user record suffered runtime failures.
- **Remediation**:
  - The frontend dynamically checks `/api/v1/me/skills/summary` to retrieve the employee's genuine job title (`summary.role_title` or `summary.employee.job_title`).
  - The backend `career_mobility.py` includes a robust fallback: if `current_user.employee_id` is null, it resolves the employee record via matching `work_email == current_user.email` within their tenant.
  - If still unresolved, it falls back to the canonical framework role for the tenant rather than crashing.

---

## 2. Career Aspirations Independence

- **Primary vs Secondary Aspirations**:
  - Primary target role (e.g. `Lead Risk Analytics Architect`) and Secondary target role (e.g. `Quantitative Portfolio Manager`) are stored independently in the database.
  - The employee can set or switch their primary target without overwriting or clearing their secondary aspiration.
  - Test verification: `tests/test_screenshot_remediation_regressions.py::test_career_aspirations_independence_and_sharing` PASSED.
- **Privacy & Sharing Controls**:
  - The employee can toggle aspiration visibility between "Private (Only Me)" and "Shared with Manager & HR".
  - Managers can only view shared aspirations in their team planning dashboard.

---

## 3. Skill Gap Analysis & Readiness Scoring

- **Readiness Formula**:
  $$\text{Readiness Score} = \frac{\sum \min(\text{Current Level}, \text{Required Level})}{\sum \text{Required Level}} \times 100$$
- **Three-Tier Gap Categorization**:
  1. **Completed ✓**: The employee meets or exceeds the required proficiency tier (e.g., Level 3 required, Level 3+ achieved).
  2. **Level Gap (-N)**: The employee holds a verified level lower than required (e.g., Level 1 achieved, Level 3 required $\rightarrow$ `-2 Level Gap`).
  3. **Unassessed (Unknown)**: The employee has never submitted evidence or completed an assessment for this skill.
- **Anti-Degradation Rule**:
  - An employee's verified level cannot be silently reduced by an unverified assessment or self-rating. Only formal reassessment or manager review can update verified levels.

---

## 4. Personalized Learning & Development Task Generation

- **Dynamic Task Creation**: For each identified skill gap in the target role, the employee can click "Generate Development Plan".
- **Backend API**: `POST /api/v1/me/learning/tasks/from-gaps` creates targeted learning tasks and study resources directly linked to the gap skills.
- **Verification Evidence**: `docs/audit-evidence/employee_career_intelligence.png` and Playwright tests confirm complete end-to-end functionality.

