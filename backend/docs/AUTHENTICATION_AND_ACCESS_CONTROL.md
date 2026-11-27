# Authentication and Access Control Architecture – RoleSkillMap v0.4.0

**Date:** 2026-11-16  
**Status:** **ACTIVE & VERIFIED**  
**Security Level:** Multi-Tenant Role-Based Access Control (RBAC) with Strict Organization Data Isolation  

---

## 1. Security Architecture Overview

RoleSkillMap enforces zero-trust multi-tenancy and role-based access control across all API endpoints and data layers. Organization-level data isolation prevents unauthorized cross-tenant data leaks.

### User Roles Hierarchy

| Role Identifier | Role Name | Scope | Capabilities |
|-----------------|-----------|-------|--------------|
| `super_admin` / `platform_admin` | Super Admin | Global / Cross-Org | Manage global config, framework imports, web crawler engine, view all orgs |
| `org_admin` | Organisation Admin | Assigned Org | Manage org employees, org roles, departments, approved records |
| `hr_admin` | HR Admin | Assigned Org | View workforce skills, manage verified assessment records |
| `manager` | Manager | Assigned Team | View authorized team members (`manager_id`), review assessment history, perform assessments |
| `employee` | Employee | Self Only | View own profile, target role requirements, own skill gaps, personal learning plans |

---

## 2. Authentication Mechanics

### A. Password Hashing
- Algorithm: `bcrypt` with dynamic work factor salt (`gensalt()`).
- Verification: Constant-time comparison preventing timing attacks.

### B. Token Lifecycle & JWT Strategy
- **Standard:** Stateless JWT with `HS256` signature.
- **Claims:**
  - `sub`: User ID (int)
  - `email`: Normalized email string
  - `role`: Role enum identifier
  - `company_id`: Scoped Organization ID (null for Super Admin)
  - `employee_id`: Linked Employee ID (for manager/employee roles)
  - `iat`: Issued at timestamp
  - `exp`: Configurable expiration window (default 24 hours)

### C. Password Reset Flow
- Single-use, short-lived reset tokens (15-minute expiration).
- Bound to dynamic password fingerprint (`_password_fingerprint(user.hashed_password)`).
- When a password changes, all prior reset links are instantly invalidated.
- Generic response prevents email enumeration attacks.

---

## 3. Organization & Team Data Isolation Rules

### Rule 1: Scoped Company ID Enforcement
Endpoints scoped under `/api/v1/org/...` call `get_scoped_company_id(current_user)`.
- If user is `platform_admin` or `super_admin`, company scoping is optional.
- If user is any other role and lacks an assigned `company_id`, access is rejected with `403 Forbidden`.
- Any database query filtering employees or roles strictly bounds `company_id == scoped_company_id`.

### Rule 2: Manager Direct-Report Team Scoping
Managers can only query:
- Direct team reports where `Employee.manager_id == current_user.employee_id`.
- The manager's own record (`Employee.id == current_user.employee_id`).
- Accessing an employee outside the manager's team raises `403 Forbidden: Access denied: managers may view only their team members' gap analysis`.

### Rule 3: Employee Self-Service Privacy
Employees can only query:
- Their own employee record (`Employee.id == current_user.employee_id`).
- Attempting to inspect another employee's gaps or assessments raises `403 Forbidden: Access denied: employees may view only their own gap analysis`.

---

## 4. Verification Evidence

Verified via automated test suite in `tests/test_multi_org_rbac.py`:
- `test_multi_org_and_role_isolation`: **PASSED**
  1. Super Admin sees all employees across all orgs (4 employees).
  2. Org Admin sees only Org A employees (3 employees).
  3. HR Admin sees only Org A employees (3 employees).
  4. Manager sees only their team members (`EMP-M1` and `EMP-E1`).
  5. Employee sees only their own record (`EMP-E1`).
  6. Cross-org employee gap access rejected with `403 Forbidden`.
  7. Cross-employee gap access by regular employee rejected with `403 Forbidden`.
  8. Cross-team gap access by manager rejected with `403 Forbidden`.

