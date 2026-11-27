# Role Skill Framework (RSF) — Missing Features & Fixes Log

**Audit Scope:** Login-Wise Functional Audit & Enterprise Architecture Alignment  
**Date:** 2026-11-23

---

## 1. Issues Identified During Audit

During our rigorous audit across all nine personas and reference modules, four key gaps and defects were identified and resolved:

### Defect 1: Governance Loophole — Self-Approval in Maker-Checker Workflow
- **Severity:** High (Compliance / Governance Blocker)
- **Problem:** In `POST /api/v1/org/mapping-proposals/{id}/review`, if an HR Admin or Org Admin with `mapping:approve` submitted a proposal, the endpoint permitted them to review and approve their own submission.
- **Root Cause:** Missing identity inequality check between `change.requested_by` and `user.id`.
- **Resolution:** Added check in `backend/app/routers/organisation_management.py`:
  ```python
  if change.requested_by == user.id and user.role not in ('super_admin', 'platform_admin'):
      raise HTTPException(403, "Maker-checker governance: You cannot approve your own change proposal")
  ```
- **Verification:** Verified via `test_maker_checker_prohibits_self_approval` in `test_maker_checker_and_executive.py` (HTTP 403 returned).

---

### Defect 2: Missing Explicit Executive & Analyst Roles
- **Severity:** Medium (Architectural Gap)
- **Problem:** Executives and workforce analysts previously relied on borrowing `hr_admin` or `dept_head` credentials, exposing them to unwanted modification buttons and mapping change forms.
- **Resolution:**
  1. Updated PostgreSQL `ck_users_role` constraint in `backend/app/models.py` to include `'executive', 'analyst'`.
  2. Added read-only permissions in `backend/app/auth.py` (`intelligence:read`, `planning:read`, `planning:scenario:create`, `org:dept:read`, `org:team:read`, `archive:read`).
  3. Extended `ApplicationShell.tsx` to display a dedicated read-only sidebar navigation (Workforce Intelligence, Planning, Job Architecture, Skills, Evolution, Mobility).
  4. Updated `backend/app/routers/workforce_intelligence.py` so `_resolve_company_id` authorizes executive roles.
- **Verification:** Verified via `test_executive_role_permissions_and_mutation_rejection` in `test_maker_checker_and_executive.py`.

---

### Defect 3: Fresher Onboarding Blocked by False Employee ID Requirement
- **Severity:** Medium (User Journey Blocker)
- **Problem:** When a new hire, prospective candidate, or unassigned employee logged in, `get_scoped_company_id` immediately threw `HTTP 403 "An assigned employee record is required for employee or team data access"` on company-level queries.
- **Resolution:** In `backend/app/auth.py`, relaxed `get_scoped_company_id` so that an employee record is only required when querying personal/team gap records, allowing freshers and prospective talent to explore published company frameworks and roles without an HR-assigned `employee_id`.
- **Verification:** Verified via `test_fresher_without_employee_id_can_access_company_framework` in `test_maker_checker_and_executive.py`.

---

### Defect 4: Skill Library Browsing Blocked by Overly Strict Data Management Permission
- **Severity:** Medium (Functional Usability)
- **Problem:** `GET /api/v1/skills` required `require_permission("data_mgmt:read")`, which is intended for bulk dataset import/export tools, blocking standard employees, freshers, and managers from viewing public and company skills.
- **Resolution:** Updated `list_skills` and `skill_detail` in `backend/app/routers/skills.py` to use `Depends(get_current_user)` instead of `require_permission("data_mgmt:read")`. Reserved `data_mgmt:read` strictly for `/data-management/datasets` and batch export operations.
- **Verification:** All employees and managers can view the skill catalog; Data Management dataset management remains restricted to admins (`test_data_management_permissions_templates_excel_preview_confirm_and_rollback` passes).

---

### Defect 5: Live Ollama Dependency in Offline CI Benchmark Test
- **Severity:** Low (Test Harness Flakiness)
- **Problem:** `test_ai_accuracy_benchmark.py` attempted to connect to `http://127.0.0.1:11434/v1` without checking if local Ollama was running, failing the test suite in offline environments.
- **Resolution:** Added `@pytest.mark.skipif(__import__("os").environ.get("RUN_LIVE_AI_TESTS") != "1")` matching the pattern used across `test_offline_provider_and_framework_generation.py`.
- **Verification:** Clean skip when Ollama daemon is offline; runs fully when live benchmark flag is supplied.

---

### Defect 6: Missing SQLAlchemy and Model Imports in `POST /api/v1/org/companies`
- **Severity:** High (Runtime 500 Error on Organisation Creation)
- **Problem:** Attempting to provision a new organisation in the UI (`POST /api/v1/org/companies`) crashed with `NameError: name 'select' is not defined` (and would subsequently fail with missing `Company` and `Department` imports).
- **Root Cause:** In `backend/app/main.py`, `select`, `func`, `Company`, and `Department` were used in `api_create_company` without being imported from `sqlalchemy` and `app.models`.
- **Resolution:**
  1. Updated line 12 of `backend/app/main.py`: `from sqlalchemy import func, select, text`.
  2. Updated line 29 of `backend/app/main.py`: `from app.models import Company, Department, User`.
  3. Verified 0 undefined symbols via `pyflakes backend/app/main.py`.
  4. Added automated integration test `test_provision_new_organisation_api_success` in `test_maker_checker_and_executive.py`.
- **Verification:** Automated test passed with HTTP 201 Created; database confirms organisation `"A2z"`, 3 standard departments, and initial HR admin user created successfully.
