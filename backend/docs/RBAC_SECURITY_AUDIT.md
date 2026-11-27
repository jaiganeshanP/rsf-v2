# RBAC, MULTI-TENANCY, AND SECURITY AUDIT

**Project:** Role Skill Framework (RSF)  
**Reference Document:** Enterprise Role and Skill Intelligence Platform PRD v3.0  
**Audit Date:** 2026-11-21  
**Auditor:** Antigravity Autonomous Audit Team  

---

## 1. Multi-Tenant Isolation Architecture

RSF employs a strict multi-tenant relational architecture where tenant boundaries are enforced at the database query layer via mandatory `company_id` foreign keys and authenticated session context injection.

### 1.1 Tenant Directory & Verification
The platform was tested against three seeded enterprise tenants operating across diverse industries, plus an isolated unattached public/sandbox tenant:

1. **FinEdge Dynamics (`C001`)**: Banking & Financial Technology (4 departments, 12 published roles, 106 active mappings).
2. **MediCore Systems (`C002`)**: Healthcare & Clinical Informatics (4 departments, 12 published roles, 88 active mappings).
3. **CloudNova Technologies (`C003`)**: Cloud Infrastructure & AI Platforms (4 departments, 12 published roles, 74 active mappings).
4. **Public Sandbox (`company_id = NULL`)**: Unattached public visitors and entry-level candidates generating preview frameworks.

### 1.2 Cross-Tenant Access Boundary Verification
Automated test case `TC03` in `e2e/management-uat.spec.ts` verifies strict cross-tenant denial:
- **Scenario:** An HR Administrator belonging to FinEdge (`hr.finedge@rsf.local`, tenant `C001`) attempts to access role `R013` (Clinical Data Analyst) belonging to MediCore (`C002`).
- **REST Response:** The backend intercepts the request and issues `HTTP 403 Forbidden` (`{"detail": "Access denied: Entity belongs to a different organisation"}`).
- **UI Behavior:** The frontend intercepts the error and renders an authoritative denial message: `Access denied: different organisation`. Zero clinical data or role metadata is leaked.

---

## 2. 8-Persona Role-Based Access Control (RBAC) Matrix

The table below details permissions across the 8 verified personas against the primary REST resource groups:

| Resource & Operation | Platform Admin | Org Admin | HR Admin | Dept Head | Manager | Employee | Expert Reviewer | Fresher / Public |
|---|---|---|---|---|---|---|---|---|
| **Platform Provisioning (`/admin/*`)** | **ALLOW** | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (401) |
| **Org Structure Management (`/org/companies`)** | **ALLOW** | **ALLOW** | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (401) |
| **Department Management (`/org/departments`)** | **ALLOW** | **ALLOW** | **ALLOW** | Read Only | Read Only | Read Only | Read Only | DENY (401) |
| **Job Roles & Descriptions (`/org/roles`)** | **ALLOW** | **ALLOW** | **ALLOW** | Draft Only | Read Only | Read Only | Read Only | Read (Public) |
| **Global Master Skills (`/skills`)** | **ALLOW** | Read Only | Read Only | Read Only | Read Only | Read Only | Read Only | Read Only |
| **Tenant Custom Skills (`/skills`)** | **ALLOW** | **ALLOW** | **ALLOW** | Propose | Read Only | Read Only | Review | Read Only |
| **Role-Skill Mapping Curation (`/org/role-skill-mappings`)** | **ALLOW** | **ALLOW** | **ALLOW** | Propose | Propose | Read Only | Read Only | Read Only |
| **Lifecycle Archive & Restore (`.../archive`, `.../restore`)** | **ALLOW** | **ALLOW** | **ALLOW** | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (401) |
| **Governance Decision & Approval (`.../proposals/{id}/review`)** | **ALLOW** | **ALLOW** | **ALLOW** | DENY (403) | DENY (403) | DENY (403) | DENY (403) | DENY (401) |
| **Employee Roster Management (`/org/employees`)** | **ALLOW** | **ALLOW** | **ALLOW** | Read (Dept) | Read (Team) | Self Only | Read (Assigned)| DENY (401) |
| **Self-Assessment (`/org/assessments` [Self-assessed])** | Read Only | Read Only | Read Only | Read Only | Read Only | **ALLOW** | Read Only | **ALLOW** |
| **Validated Competency Assessment (`...` [Validated])** | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** (Team) | **DENY (403)**| **ALLOW** | DENY (403) |
| **Career Aspirations (Set & View)** | DENY (Priv) | DENY (Priv)| DENY (Priv)| DENY (Priv)| Shared Only| **ALLOW (Self)**| DENY (Priv) | **ALLOW (Self)** |
| **Workforce Headcount Planning (`/planning/*`)** | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** (Dept)| Read Only | DENY (403) | Read Only | DENY (401) |
| **Framework Evolution Review (`/evolution/*`)** | **ALLOW** | **ALLOW** | **ALLOW** | Read Only | Read Only | Read Only | **ALLOW** | DENY (401) |
| **AI Framework Generation (`/frameworks/generate`)** | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** | **ALLOW** | **DENY (403)**| **ALLOW** | **ALLOW (Sandbox)** |

---

## 3. Direct Unauthorized API Penetration Testing

Automated negative security tests (`test_management_governance_rbac.py` and `e2e/management-uat.spec.ts`) verified the following security controls:

### 3.1 Unauthenticated Access Protection (401 Unauthorized)
- Requests to protected endpoints without an `Authorization: Bearer <token>` header or with an expired token return standard `HTTP 401 Unauthorized`.
- Error payload conforms to RFC 7807 Problem Details:
  ```json
  {
    "type": "urn:problem-type:unauthorized",
    "title": "Unauthorized",
    "status": 401,
    "detail": "Invalid or expired authentication token",
    "instance": "/api/v1/admin/reconciliation"
  }
  ```

### 3.2 Privilege Escalation Defense: Assessment Validation (403 Forbidden)
- An authenticated employee (`emp.finedge@rsf.local`) attempted to post an assessment rating with `provenance: "Validated"`.
- The endpoint evaluates `current_user.role` and immediately raises `HTTP 403 Forbidden` (`detail: "Employees cannot validate their own proficiency"`).
- Test Result: **VERIFIED PASS**.

### 3.3 Enterprise Role Framework Generation Guard (403 Forbidden)
- An authenticated corporate employee attempted to invoke the AI framework generator (`POST /api/v1/frameworks/generate`).
- The backend evaluates `current_user.company_id is not None and current_user.role == "employee"` and returns `HTTP 403 Forbidden` ("Employees cannot generate role frameworks. View published role requirements in My Skills or Career Navigator.").
- Test Result: **VERIFIED PASS**.

---

## 4. Critical Privacy Invariants

### 4.1 Employee Career Aspiration Privacy (§16 CM-10)
- **Rule:** An employee's aspirational target roles and mobility readiness scores are private to the individual employee by default.
- **Verification:**
  1. Employee `E001` configured an aspiration for role `R002` with `is_shared: false`.
  2. Direct manager `mgr.finedge@rsf.local` queried `/api/v1/mobility/aspirations/team`.
  3. The response payload returned an empty list for `E001`.
  4. Once `E001` updated the aspiration to `is_shared: true`, the manager was granted read access.
- **Test Result:** **VERIFIED PASS**.

### 4.2 Cohort Privacy Suppression ($n < 5$) (§17 FR-018, §22 RE-16)
- **Rule:** In workforce intelligence, skill coverage heatmaps, and framework evolution impact analytics, any aggregated reporting cell representing fewer than 5 individual employees must be suppressed (masked) to prevent de-anonymization.
- **Verification:**
  1. Department summary queries in MediCore and FinEdge evaluated department cohorts with headcount $< 5$.
  2. The API returned `null` / `"suppressed"` for individual proficiency distributions.
  3. Playwright test `workforce-intelligence.spec.ts` asserted the suppression badge on screen.
- **Test Result:** **VERIFIED PASS**.

### 4.3 Immutable Pixel ID Invariant (§8 PX-01–07)
- **Rule:** A Pixel ID formatted `PX-<role_id>-<skill_id>` must remain permanently immutable across role title renames, framework re-versions, and archive/restore cycles.
- **Verification:**
  1. Mapping `PX-R026-S049` (Frontend Developer $\rightarrow$ jQuery) was archived.
  2. The parent role `R026` was renamed to "Frontend Developer UAT rename".
  3. Mapping was restored.
  4. Querying `/org/role-skill-mappings/PX-R026-S049` confirmed the Pixel ID remained strictly `PX-R026-S049`.
  5. Retired identifier `RS0001` was queried and resolved via the crosswalk table to `PX-R001-S001`.
- **Test Result:** **VERIFIED PASS**.

---

## 5. Security Audit Conclusion

The Role Skill Framework satisfies all multi-tenant isolation, role-based permission boundaries, and employee privacy invariants specified in PRD v3.0. Zero cross-tenant data leaks or unauthorized privilege escalation vectors were detected during automated testing.

