# Multi-tenant and RBAC audit

18 November 2026. Backend checks, not menu visibility, enforce access.

Verified/fixed boundaries: company-scoped role details; owned import batches; HR company skills versus platform global administration; existing mapping proposal/review authorisation; generated snapshot detail/export ownership; employee aspiration ownership; manager assigned-team sharing (including target-role sharing); reason-logged HR career access; HR/admin company analytics; unassigned employee/manager denial for scoped records; read-only audited preview.

Organisation registration creates one company and its administrator atomically; clients cannot request platform privilege. Department parents and employee bindings must belong to the same organisation. New user roles are constrained to the authorised set. Mapping review does not publish stale proposals against changed source values.

Demo correction: FinEdge’s manager account is linked to a real synthetic manager employee; CloudNova HR is included in idempotent demo seed configuration. The live production-style data was not reset to apply these demo fixtures. Browser mutation tests use a separate disposable database.

Evidence: `backend/tests/test_management_governance_rbac.py`; existing multi-org, assessment, evidence, career and workforce test modules; complete pytest XML and browser UAT artifacts. Browser tests run against real local APIs without mocked responses.

Known limits: this is not a penetration test or production security certification. JWT logout remains stateless, deployment TLS/rate limiting/retention/SSO and legal/privacy approvals are not verified. Platform-wide configuration and every PRD tenant lifecycle operation are not complete. Additional approvers for skip-level/track-change moves are not implemented; such moves are blocked rather than silently self-approved. Historical/global sample counts are distinct from permission to inspect another tenant’s role-level history.
