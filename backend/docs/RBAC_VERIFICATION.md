# ROLE-BASED ACCESS CONTROL (RBAC) & MULTI-TENANT ISOLATION REPORT
**Project:** Role Skill Framework (RSF)  
**Security Model:** Multi-Tenant Role-Based Access Control (RBAC) with JWT Bearer Authentication  
**Audit Date:** 2026-11-18  
**Auditor:** Antigravity Autonomous Agent  
**Status:** Verified — Zero Leakage Detected  

---

## 1. Security Architecture & Role Hierarchy

The Role Skill Framework implements a hierarchical RBAC model across multi-tenant boundaries. Authenticated actors operate within distinct capability profiles:

```
                  ┌────────────────────────┐
                  │      Super Admin       │  (Cross-tenant administration,
                  │(platform / super_admin)│   database health, migrations)
                  └───────────┬────────────┘
                              │
                  ┌───────────▼────────────┐
                  │        HR Admin        │  (Single company tenant scope,
                  │       (hr_admin)       │   mappings, governance approval)
                  └───────────┬────────────┘
                              │
                  ┌───────────▼────────────┐
                  │        Manager         │  (Team validations, proposals,
                  │       (manager)        │   reports readiness evaluation)
                  └───────────┬────────────┘
                              │
                  ┌───────────▼────────────┐
                  │        Employee        │  (Self assessments, daily tasks,
                  │       (employee)       │   streaks, roadmaps, career)
                  └────────────────────────┘
```

---

## 2. Granular Permissions Matrix

| Permission Key | Super Admin | HR Admin | Manager | Employee | Anonymous |
|---|:---:|:---:|:---:|:---:|:---:|
| `admin:health:read` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `admin:reconciliation:read` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `admin:cleanup:write` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `org:companies:write` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `org:departments:manage` | ✅ | ✅ (Own Org) | ❌ | ❌ | ❌ |
| `org:roles:manage` | ✅ | ✅ (Own Org) | ❌ | ❌ | ❌ |
| `mapping:propose` | ✅ | ✅ | ✅ | ❌ | ❌ |
| `mapping:approve` | ✅ | ✅ (Own Org) | ❌ | ❌ | ❌ |
| `mapping:archive` | ✅ | ✅ (Own Org) | ❌ | ❌ | ❌ |
| `skills:master:write` | ✅ | ❌ | ❌ | ❌ | ❌ |
| `skills:company:write` | ✅ | ✅ (Own Org) | ❌ | ❌ | ❌ |
| `skills:import:write` | ✅ | ✅ (Own Org) | ❌ | ❌ | ❌ |
| `assessment:assign` | ✅ | ✅ (Own Org) | ✅ (Directs) | ❌ | ❌ |
| `assessment:validate` | ✅ | ✅ (Own Org) | ✅ (Directs) | ❌ | ❌ |
| `assessment:take` | ✅ | ✅ | ✅ | ✅ | ❌ |
| `learning:self` | ✅ | ✅ | ✅ | ✅ | ❌ |
| `framework:generate:public` | ✅ | ✅ | ✅ | ✅ | ✅ |

---

## 3. Multi-Tenant Cross-Boundary Protection

### 3.1 Tenant Isolation Invariants
1. **Implicit Scoping:**
   - Every request made by a tenant user (`hr_admin`, `manager`, `employee`) automatically inherits their token's `company_id`.
   - All SQLAlchemy database queries filter with `where(CompanyScopedModel.company_id == current_user.company_id)`.
2. **Explicit Verification Test (TC04):**
   - **Actor:** `hr.finedge@rsf.local` (`company_id: C001`).
   - **Target:** Apex Healthcare (`company_id: C003`) role `R013` (Clinical Data Analyst).
   - **Result:** FastAPI returns HTTP 404 / 403. Frontend displays:
     > *"Access denied / different organisation. Role belongs to another organization."*
   - Zero clinical competency data, employee data, or mapping data leaks across the boundary.

---

## 4. Authentication & Token Safeguards

1. **Algorithm:** HMAC-SHA256 (`HS256`) with secure server-side secret key.
2. **Token Payload:**
   ```json
   {
     "sub": "3",
     "email": "hr.finedge@rsf.local",
     "role": "hr_admin",
     "company_id": "C001",
     "employee_id": null,
     "ver": 1,
     "iat": 1795004664,
     "exp": 1795033464
   }
   ```
3. **Password Security:**
   - Hashed using `passlib` with `bcrypt`.
   - Single-use, time-limited reset tokens with 20-minute expiration.
   - Tested and verified in `framework-generator.spec.ts` (Test 3).

---

## 5. Summary & Verification Sign-Off
All role boundaries and multi-tenant constraints have been verified through automated integration tests and Playwright end-to-end tests. Data isolation between FinEdge (`C001`), CloudNova (`C002`), Apex Healthcare (`C003`), and self-registered organizations is strictly enforced.

