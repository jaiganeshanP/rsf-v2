# Role Skill Framework (RSF) — Role & Permission Matrix

**Version:** 3.0 Enterprise  
**Enforcement Layer:** FastAPI OAuth2 Bearer Tokens, `ROLE_PERMISSIONS` dictionary, PostgreSQL `CheckConstraint("ck_users_role")`

---

## 1. System Role Definition & Constraints

In PostgreSQL, the `users` table enforces supported roles via the `ck_users_role` constraint:
```sql
CONSTRAINT ck_users_role CHECK (
    role IN (
        'platform_admin',
        'super_admin',
        'org_admin',
        'hr_admin',
        'dept_head',
        'manager',
        'employee',
        'expert',
        'executive',
        'analyst'
    )
)
```

---

## 2. Granular Permissions by Role

| Permission Key | Description | Super Admin | Org Admin | HR Admin | Dept Head | Manager | Employee | Expert Reviewer | Executive / Analyst |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `org:read_all` | Read organizations across all tenants |  |  |  |  |  |  |  |  |
| `org:manage` | Configure tenant settings & root structure |  |  |  |  |  |  |  |  |
| `org:dept:read` | Read department tree within tenant scope |  |  |  |  |  |  |  |  |
| `org:team:read` | Read direct/indirect reports in team hierarchy |  |  |  |  |  |  |  |  |
| `org:employees:read` | Read all employee records within tenant |  |  |  |  |  |  |  |  |
| `org:employees:write`| Onboard/edit employees within tenant |  |  |  |  |  |  |  |  |
| `org:roles:manage` | Create, version, and edit job architecture |  |  |  |  |  |  |  |  |
| `data_mgmt:read` | Read skills, roles, taxonomies, dictionaries |  |  |  |  |  |  |  |  |
| `data_mgmt:write` | Create/import skills, batch JDs, synonyms |  |  |  |  |  |  |  |  |
| `data_mgmt:delete` | Purge or hard-delete data management records |  |  |  |  |  |  |  |  |
| `mapping:propose` | Propose changes to role-skill mappings (Maker)|  |  |  |  |  |  |  |  |
| `mapping:approve` | Approve changes to role-skill mappings (Checker)|  |  |  |  |  |  |  |  |
| `library:review` | Review global skill library additions/aliases |  |  |  |  |  |  |  |  |
| `assessment:self` | Take self-assessments, attach personal evidence|  |  |  |  |  |  |  |  |
| `assessment:write` | Author, configure, or assign assessments |  |  |  |  |  |  |  |  |
| `assessment:validate`| Grade rubrics, evaluate evidence submissions |  |  |  |  |  |  |  |  |
| `learning:self` | Access personal tasks, update streak milestones|  |  |  |  |  |  |  |  |
| `learning:manage` | Assign development tasks, customize roadmaps |  |  |  |  |  |  |  |  |
| `learning:read` | View development tasks and catalogs |  |  |  |  |  |  |  |  |
| `intelligence:read`| Access workforce capability heatmaps ($n \ge 5$)|  |  |  |  |  |  |  |  |
| `planning:read` | View macro workforce plans and scenarios |  |  |  |  |  |  |  |  |
| `planning:scenario:create`| Model headcount and skill demand scenarios |  |  |  |  |  |  |  |  |
| `archive:read` | Access historical snapshots and audit logs |  |  |  |  |  |  |  |  |
| `archive:write` | Archive inactive role-skill mappings |  |  |  |  |  |  |  |  |

---

## 3. Maker-Checker Governance & Safety Rules

1. **Strict Non-Self-Approval:**  
   When a user proposes a mapping change (`MappingChangeProposal`), their `user.id` is stamped in `requested_by`. Even if the user holds `mapping:approve` permissions (e.g., HR Admin or Org Admin), they are forbidden from reviewing or approving their own proposal (`HTTP 403 Forbidden`). Only an independent checker or Super Admin can sign off.
2. **Tripartite Separation:**  
   An employee (`assessment:self`) cannot validate their own proficiency. Only a manager (`assessment:validate`) or certified expert reviewer (`expert`) can stamp a validated proficiency level.
3. **Executive Safe Sandbox:**  
   Executive and Analyst accounts are explicitly stripped of write/mutate permissions (`mapping:propose`, `mapping:approve`, `data_mgmt:write`, `org:manage`). They possess read-only access to intelligence and the ability to simulate non-destructive planning scenarios.
4. **Fresher Permissive Browsing:**  
   Fresher users (including unauthenticated guests and newly registered employees without an HR-assigned `employee_id`) are granted read access to public/published roles, skills, and diagnostic assessments without triggering 403 blocks.

## 30 November 2026 scoped regression evidence

The seeded platform administrator completed both Framework Change Management browser workflows. The tests verified tenant-scoped import history, wrong-tenant input rejection, pending state before publication and authorized visibility after publication. The framework generator browser retest verified authorized access to a curated draft and an approved knowledge-base framework using their returned IDs.
