# RSF — Multi-Tenant Organization & RBAC Verification Report

This report documents the security audit and regression verification of tenant provisioning, multi-tenant data isolation, role-based access control (RBAC), and export authorization scoping in the Role Skill Framework.

---

## 1. Tenant Provisioning Architecture

### Platform Admin vs Organization Admin Boundary
- **Platform Provisioning**: Only `platform_admin` and `super_admin` are permitted to execute `POST /api/v1/org/companies` to register new organizations.
- **Organization Admin Rejection**: Any attempt by an `org_admin` or lower role to create a new company is rejected immediately with HTTP `403 Forbidden`:
  ```json
  {
    "detail": "Only platform administrators can register new enterprise organizations."
  }
  ```
- **Duplicate Prevention**: Company name uniqueness is enforced with case-insensitive whitespace-trimmed lookups. Attempting to provision a company with an existing name returns HTTP `409 Conflict`:
  ```json
  {
    "detail": "An organization with this name already exists."
  }
  ```
- **Initial Administrator Provisioning**: When an organization is created, an initial administrator account is automatically generated. The email must be globally unique; duplicates return HTTP `409 Conflict`. The admin role is explicitly assigned `org_admin` and tied directly to the newly created `company_id`.

---

## 2. Server-Side Multi-Tenant Data Isolation

- **Tenant Scoping**: All queries for departments, employees, framework roles, skill proficiencies, and review requests are strictly filtered by the authenticated user's `company_id`.
- **Client Input Distrust**: Even if a malicious request supplies a mismatched `company_id` query parameter or body payload, the backend enforces:
  - If the user is an `org_admin`, their operational scope is clamped to `current_user.company_id`.
  - Attempts to read or modify another company's records are rejected with HTTP `403 Forbidden` or `404 Not Found`.
- **Cross-Tenant Test Verification**:
  - `admin@finedge.demo` (Tenant `C001`) attempted to access employee records of HealthPulse (`C002`). Result: Rejected.
  - `admin@healthpulse.demo` (Tenant `C002`) attempted to modify framework mappings of FinEdge (`C001`). Result: Rejected.
  - Test suite `tests/test_multi_org_rbac.py` and `tests/test_screenshot_remediation_regressions.py` passed with 100% compliance.

---

## 3. Scoped Export Authorization

- **Export Routes**: `/api/v1/org/export/csv` and `/api/v1/org/export/xlsx`.
- **RBAC Matrix for Exports**:
  - `super_admin`: Permitted to export global or scoped tenant data.
  - `org_admin` / `hr_admin`: Permitted to export data strictly within their own `company_id`.
  - `dept_head`: Permitted to export only their own department data.
  - `manager`: Permitted to export only direct reports.
  - `employee` / `fresher`: Mutation and bulk export rejected with HTTP `403 Forbidden`.
- **Differential Privacy ($n \ge 5$)**: Exported aggregations suppress any grouping with fewer than 5 members to eliminate re-identification risk.

---

## 4. Maker-Checker Dual Authorization Governance

- **Self-Approval Prohibition**: The creator of a skill mapping or framework cannot approve or validate their own submission.
- **Enforcement**:
  - `tests/test_maker_checker_and_executive.py` verified that an admin attempting to approve their own draft mapping receives HTTP `403 Forbidden` with `"Maker-Checker violation: creators cannot approve their own submissions"`.
  - Approval succeeds only when a distinct authorized reviewer (e.g., `expert` or peer `org_admin`) executes the approval action.

