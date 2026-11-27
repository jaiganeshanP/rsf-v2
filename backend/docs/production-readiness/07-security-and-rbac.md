# Phase 7 Deliverable 07: Security, Multi-Tenant Isolation, and RBAC Audit

## 1. Multi-Tenant Isolation Architecture

The RSF platform enforces hard tenant boundaries at both the API gateway and the database query layers.
- **Tenant Key:** `company_id` (UUID / text identifier).
- **Enforcement Principle:** No query on employees, assessments, learning tasks, or proficiency change requests is executed without scoping by `current_user.company_id`.
- **Cross-Tenant Attack Prevention:** If user A belonging to Tenant 1 issues an API call referencing a resource (e.g. employee ID or task ID) belonging to Tenant 2, the endpoint returns `404 Not Found` or `403 Forbidden`. Cross-tenant data leakage is structurally impossible.

---

## 2. Role-Based Access Control (RBAC) Matrix

| User Role | View Own Journey (`/me`) | Submit Evidence / Change Request | Validate Team Requests | Assign Learning Tasks | Publish Framework Versions | Access Global Taxonomy Engine |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Employee** | **YES** | **YES** | NO (403) | NO (403) | NO (403) | NO (Hidden UI & 403) |
| **Manager** | **YES** | **YES** | **YES** | **YES** | NO (403) | NO (Hidden UI & 403) |
| **HR / Admin** | **YES** | **YES** | **YES** | **YES** | **YES** | **YES** |

---

## 3. High-Risk Security Invariants

### 3.1 Self-Approval Prevention
- **Threat Model:** An employee who holds manager permissions attempts to approve their own proficiency increase request or self-report rating to bypass verification.
- **Enforcement:** In `backend/app/routers/proficiency_requests.py`:
  ```python
  if req.employee_id == current_user.employee_id:
      raise HTTPException(
          status_code=status.HTTP_403_FORBIDDEN,
          detail="Security policy violation: Employees cannot approve their own proficiency change requests.",
      )
  ```
- **Verification:** Verified by automated test `test_self_approval_prevented_403` which asserts HTTP 403.

### 3.2 Private Record Privacy
- Ordinary employees cannot query other employees' private skill histories, assessments, or notifications.
- Verified by automated test `test_employee_cannot_access_other_employee_journey_403` asserting HTTP 403.

### 3.3 No Internal Tool Exposure to Employees
- Ordinary employees are never presented with internal AI-generation controls, raw vector database inspection tools, or unvalidated framework publishing interfaces.
- The Next.js navigation shell (`frontend/src/components/ApplicationShell.tsx`) restricts Workspace, Market Data, and Management items based on specific permission checks (`hasPermission("mapping:propose")`, `hasPermission("approval:write")`).
