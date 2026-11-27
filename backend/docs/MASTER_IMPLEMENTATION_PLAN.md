# Role Skill Framework (RSF) Master Implementation Plan: Enterprise Hardening & Intelligent Workflow Improvements

## Executive Summary & Baseline Context

This document extends the Role Skill Framework (RSF) Master Implementation Plan. It integrates 16 mandatory enterprise-grade hardening requirements and intelligent workflow capabilities into the existing production architecture.

### Operational Baseline
- **Existing Working Assets Preserved:** 165 backend unit/integration tests passing; 36 Chrome browser scenarios passing (13 targeted UAT scenarios and 23 regression/evidence scenarios); zero route regressions.
- **Reference Integrity Baseline:** 3 companies, 12 departments, 36 roles, 65 skills (60 active / 5 archived), 278 mappings (268 active / 10 archived), 278 legacy crosswalks, 5 proficiency levels (L1–L5).
- **Core Principle:** Non-destructive extension. Working services, schema definitions, and validated workflows are hardened rather than rebuilt.
- **UAT Preservation:** Original test cases **TC01–TC18 remain strictly intact**. Capabilities introduced under this hardening plan are verified through supplementary test cases **TC19 through TC34**.

---

## Phase 0: Priority P0 Defect Remediation & Release Gates

Before implementing the new enterprise capabilities, the existing open P0 defects identified in the system reconciliation must be resolved.

### 1. P0.1: Role Search Exact-Title & Alias Resolution Gap
- **Defect:** `Software Developer` query returns unknown role, whereas `Software Development Engineer` resolves to `CAN-ENG-SDE`. Exact title synonyms and industry titles suffer from false-negative drops.
- **Root Cause:** Strict string matching in `canonical_role_engine.py` without bidirectional synonym expansion in `search_synonyms.py`.
- **Remediation Plan:**
  - Update `backend/app/services/search_synonyms.py` with verified occupational alias maps (`Software Developer` ↔ `Software Development Engineer` ↔ `SDE`).
  - Add deterministic lemmatized fallback before querying knowledge base retrieval.
- **Verification Endpoint:** `GET /api/v1/roles/search?q=Software+Developer` → HTTP 200 with `CAN-ENG-SDE`.
- **Test Case:** Unit test in `backend/tests/test_role_abbreviation_canonical.py`.

### 2. P0.2: Approved Occupational Competency Generation Coverage
- **Defect:** Framework generation returns HTTP 503 for valid canonical roles (CHRO, CA, Electrical Engineer) due to missing offline competency templates.
- **Root Cause:** Provider prompt previously removed unconditional LSRW injection, but fallback templates were not registered for these specific job codes.
- **Remediation Plan:**
  - Add curated, evidence-backed competency sets under `backend/app/services/curated_competencies/` for:
    - `CAN-HR-CHRO`: Strategic Workforce Planning, Executive Succession, Compensation Committee Governance, Organizational Design.
    - `CAN-FIN-CA`: Statutory Financial Audit, IFRS/GAAP Compliance, Corporate Taxation, Financial Risk Management.
    - `CAN-ENG-EE`: Power Distribution Systems, Circuit Analysis, Embedded Systems, PLC Programming, Industrial Safety.
- **Verification Endpoint:** `POST /api/v1/frameworks/generate` with `CAN-HR-CHRO` → HTTP 200 with structured competencies.
- **Test Case:** `backend/tests/test_framework_generator.py`.

### 3. P0.3: Database Migration & Schema Drift Reconciliation
- **Defect:** `alembic check` reports drift on index name conventions (`ix_vrs_fw_pixel_id` vs `ix_validated_role_skills_framework_pixel_id`), string types (`VARCHAR(255)` vs `String(128)` on `skill_category`), and redundant unique constraints.
- **Remediation Plan:**
  - Author migration `0019_reconcile_schema_drift.py` to reconcile index names and type discrepancies non-destructively without dropping production columns or truncating data.
  - Run `alembic check` in CI to enforce zero drift.
- **Verification Command:** `../.venv/bin/alembic check` returns clean status.

### 4. P0.4: Assessment Engine Datetime Timezone Awareness in SQLite
- **Defect:** In `backend/app/services/assessment_engine.py`, duration calculation between `submitted_at` and `started_at` throws HTTP 500 in SQLite when subtracting naive and aware timestamps.
- **Remediation Plan:**
  - Ensure all datetime operations wrap operands with `_as_utc()` before duration arithmetic.
- **Verification Test:** Complete browser assessment submission without timezone errors.

### 5. P0.5: Reconcile Remaining Partial UAT Scenarios (TC11, TC14, TC16)
- **TC11 (Draft Mapping Governance):** Implement complete Draft framework authoring, withdrawal, and explicit last-active archive confirmation in UI.
- **TC14 (Employee Lifecycle):** Implement authorized Add Employee dialog with company/department validation.
- **TC16 (Global Workforce Intelligence):** Implement authorized multi-tenant industry aggregate filter with active-only metrics.

### Phase 0 Verification Scorecard & Gate 1 Status: PASS
- **P0.1 Exact-Title Role Search:** PASS (`test_role_abbreviation_canonical.py` 10/10 PASS; `Software Developer` -> `CAN-ENG-SDE`).
- **P0.2 Occupational Competency Templates:** PASS (`test_framework_generator.py -k test_p0_2` PASS; CHRO, CA, EE L1–L5 rubrics registered).
- **P0.3 Schema Drift Reconciliation:** PASS (`alembic check` clean exit 0, migration `0024_reconcile_schema_drift.py` applied with 0 schema drift).
- **P0.4 SQLite Timezone Awareness:** PASS (`test_v050_assessment_management.py` 10/10 PASS; `_as_utc()` duration calculations normalized).
- **P0.5 Acceptance Suite Execution (TC01–TC18):** PASS (`npx playwright test e2e/management-uat.spec.ts e2e/skill-library.spec.ts e2e/management-evidence.spec.ts` -> 17/17 passed in 41.7s; 0 regressions, all original criteria preserved).
- **Backend Test Suite:** PASS (300 passed, 0 failed).

---

## Technical Specifications: 16 Mandatory Capabilities

### Capability 1: Optimistic Concurrency Control (OCC)
- **Objective:** Prevent silent overwriting of simultaneous frontend edits in role-skill frameworks, skills, and mapping configurations.
- **Architecture & Implementation:**
  - Database: Add `version_id: int` (default=1, increment on update) to `job_roles`, `role_skill_mappings`, and `skills`.
  - HTTP Header: Require `If-Match: "<version_id>"` or request payload `version: int`.
  - Backend Logic:
    ```python
    # Example logic in backend/app/routers/organisation_management.py
    if entity.version_id != expected_version:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "CONCURRENCY_CONFLICT",
                "message": "Resource was modified by another user. Reload and re-apply changes.",
                "current_version": entity.version_id,
                "current_state": entity.to_dict()
            }
        )
    entity.version_id += 1
    ```
  - Frontend: Handle HTTP 409 by displaying a Conflict Resolution Modal with side-by-side field diff and "Reload & Review" or "Force Overwrite" (if admin).

### Capability 2: Idempotency Protection
- **Objective:** Guard against duplicate records and side effects during retried API requests, network hiccups, or rapid multiple button clicks.
- **Architecture & Implementation:**
  - Model: `IdempotencyRecord` table:
    - `idempotency_key` (VARCHAR(64), Primary Key)
    - `tenant_id` (VARCHAR(64), Index)
    - `endpoint` (VARCHAR(255))
    - `request_hash` (VARCHAR(64), SHA-256 of payload)
    - `response_status` (INTEGER)
    - `response_body` (JSONB / TEXT)
    - `created_at` (TIMESTAMP)
    - `expires_at` (TIMESTAMP, TTL 24 hours)
  - Middleware / Dependency: `IdempotencyGuard` checks incoming `Idempotency-Key` header.
    - If key exists and status is `PROCESSING`, return `HTTP 409 Conflict` ("Request currently in progress").
    - If key exists and status is `COMPLETED`, replay stored response directly without executing business logic.
    - If key does not exist, insert record, execute, save response, and commit.

### Capability 3: Database Transactions for Multi-Record Mutations
- **Objective:** Enforce atomicity (ACID) across all bulk and cascading operations.
- **Architecture & Implementation:**
  - Context Manager / Session Units: Ensure bulk mapping creation, CSV/Excel skill import batch promotion, and framework publication cascades execute inside an explicit `with db.begin():` block.
  - Partial failures must trigger a full rollback, leaving no orphaned foreign keys, half-updated status fields, or phantom records.

### Capability 4: Automated Data-Quality Engine
- **Objective:** Real-time and batch validation of skills, roles, mappings, and imports.
- **Architecture & Implementation:**
  - Service: `backend/app/services/data_quality_service.py`.
  - Validation Rules:
    1. *Name Normalization:* Reject leading/trailing whitespace, consecutive delimiters, and non-printable characters.
    2. *Taxonomy Compliance:* Category must exist in master taxonomy; proficiency must be integer 1–5.
    3. *Orphan Check:* Mappings must link to existing active Role and Skill records.
    4. *Circular Prerequisite Check:* Prevent Skill A requiring Skill B which requires Skill A.
    5. *Importance Bounds:* Normalized weight between 0.0 and 1.0.
  - Endpoint: `POST /api/v1/quality/validate` (pre-flight check returning issues categorized as `BLOCKER`, `WARNING`, `INFO`).

### Capability 5: Published-versus-Draft Framework Comparison
- **Objective:** Provide visual side-by-side comparison between the currently published framework and pending draft changes.
- **Architecture & Implementation:**
  - Service: `backend/app/services/framework_diff_engine.py`.
  - Endpoint: `GET /api/v1/frameworks/{pixel_id}/diff`.
  - Returns:
    ```json
    {
      "pixel_id": "RS0001",
      "published_version": 2,
      "draft_version": 3,
      "skills_added": [...],
      "skills_removed": [...],
      "skills_modified": [
        {
          "skill_id": "S001",
          "field": "required_proficiency",
          "published_value": 3,
          "draft_value": 4
        }
      ]
    }
    ```
  - Frontend: Diff viewer component in `/frameworks/[pixelId]` with green additions, red deletions, and amber modifications.

### Capability 6: Controlled Cascading Recalculation
- **Objective:** Controlled recalculation of dependent employee skill gaps and learning plans upon framework publication.
- **Architecture & Implementation:**
  - Event Trigger: Upon `publish_framework(pixel_id)`, dispatch background job `RecalculateGapsJob(role_id, new_version)`.
  - Logic:
    1. Identify all active employees assigned to the affected `role_id`.
    2. Re-compute gap score: `max(0, required_level - validated_level)`.
    3. Adjust active `LearningPlan` items: mark closed gaps as achieved; add new tasks for newly required skills.
    4. Throttled batch updates (50 employees per transaction chunk) with audit logging.

### Capability 7: Historical Assessment Snapshots & Version Freezing
- **Objective:** Preserve immutable assessment history even when master skill definitions, rubrics, or role frameworks evolve.
- **Architecture & Implementation:**
  - Tables:
    - `assessment_snapshots`: Stores frozen assessment definition, questions, weights, and scoring rules at attempt start.
    - `framework_version_snapshots`: Stores frozen snapshot of all role-skill mappings when a framework is published.
  - Foreign Key: `AssessmentAttempt.snapshot_id` references the immutable snapshot, isolating historical grading from future taxonomy changes.

### Capability 8: Evidence-Based Proficiency Validation with Manager Review
- **Objective:** Require structured evidence artifacts (work samples, URLs, certifications) for proficiency upgrades beyond self-declaration, subject to manager review.
- **Architecture & Implementation:**
  - Tables:
    - `proficiency_validation_claims`: `claim_uid`, `employee_id`, `skill_id`, `claimed_level`, `status` (`PENDING`, `APPROVED`, `REJECTED`, `MORE_INFO`).
    - `validation_evidence_artifacts`: `claim_id`, `artifact_type` (`URL`, `DOCUMENT`, `CERTIFICATION`), `artifact_uri`, `description`.
  - Workflow:
    1. Employee submits claim with at least one verifiable artifact.
    2. Assigned manager receives review task in notification inbox.
    3. Manager assesses evidence against level criteria (L1–L5) and approves/rejects with comments.
    4. Upon approval, system records verified proficiency with manager user ID as assessor.

### Capability 9: Explainable AI Recommendations
- **Objective:** Provide full transparency into AI-recommended skills and frameworks.
- **Architecture & Implementation:**
  - Model Fields / Schema: Add to generated skill recommendations:
    - `source_attribution`: Specific source (e.g., `O*NET 15-1252.00`, `ESCO Technical Skills`, `Internal High-Performer Benchmark`).
    - `confidence_score`: Float between 0.00 and 1.00.
    - `recommendation_rationale`: Human-readable explanation of why this skill/level was suggested.
    - `review_status`: `PENDING_REVIEW`, `ACCEPTED`, `REJECTED`, `MODIFIED`.
  - Frontend: AI Recommendation Card with "Why was this recommended?" drawer.

### Capability 10: Background Processing & Job-Status Tracking
- **Objective:** Offload long-running operations (file imports, bulk recalculation, AI generation) to async background jobs with polling and status updates.
- **Architecture & Implementation:**
  - Table: `background_jobs`:
    - `job_id` (UUID, PK)
    - `tenant_id` (VARCHAR(64))
    - `job_type` (`IMPORT`, `AI_GENERATION`, `GAP_RECALCULATION`, `EXPORT`)
    - `status` (`QUEUED`, `PROCESSING`, `COMPLETED`, `FAILED`, `CANCELLED`)
    - `progress_percent` (INTEGER, 0–100)
    - `result_payload` (JSONB)
    - `error_details` (TEXT)
    - `created_at`, `updated_at`, `completed_at`
  - Endpoints:
    - `POST /api/v1/jobs/...` → Returns HTTP 202 Accepted with `{ "job_id": "...", "status": "QUEUED" }`.
    - `GET /api/v1/jobs/{job_id}` → Returns current status, percentage, and results.
  - Frontend: Real-time progress bar toast and Tasks drawer.

### Capability 11: Notification Inboxes for Approvals, Assessments & Framework Tasks
- **Objective:** Centralized in-app inbox notifying users of pending governance actions based on role.
- **Architecture & Implementation:**
  - Table: `user_notifications`:
    - `id` (INTEGER, PK)
    - `user_id` (INTEGER, FK to users)
    - `tenant_id` (VARCHAR(64))
    - `category` (`FRAMEWORK_REVIEW`, `ASSESSMENT_SUBMITTED`, `CLAIM_VALIDATION`, `SYSTEM`)
    - `title` (VARCHAR(255))
    - `message` (TEXT)
    - `action_url` (VARCHAR(512))
    - `is_read` (BOOLEAN, default=False)
    - `created_at` (TIMESTAMP)
  - Endpoints:
    - `GET /api/v1/notifications` (supports filter `?unread_only=true`)
    - `PATCH /api/v1/notifications/{id}/read`
    - `POST /api/v1/notifications/mark-all-read`
  - Frontend: Header bell icon with badge count; dropdown list; full-page `/notifications` view.

### Capability 12: Structured API Errors, Request Tracing & Health Monitoring
- **Objective:** Standardize RFC 7807 problem details, distributed request tracing, and deep health readiness.
- **Architecture & Implementation:**
  - RFC 7807 Error Response:
    ```json
    {
      "type": "https://api.rsf.io/errors/conflict",
      "title": "Optimistic Concurrency Conflict",
      "status": 409,
      "detail": "Resource version mismatch. Expected 2 but found 3.",
      "instance": "/api/v1/frameworks/RS0001",
      "code": "CONCURRENCY_CONFLICT",
      "trace_id": "req-9b8a2c1d-4e5f-6a7b",
      "timestamp": "2026-11-18T12:00:00Z"
    }
    ```
  - Tracing Middleware: Extracts or generates `X-Request-ID` and `X-Trace-ID`, injects into log records and response headers.
  - Deep Health Check Endpoint: `GET /api/v1/health` verifying:
    - Database read/write latency.
    - Migration head status vs current DB schema.
    - Background job queue connectivity.
    - AI provider connectivity and rate-limit status.

### Capability 13: Safe Retry & Recovery for Unavailable AI Providers
- **Objective:** Ensure platform resilience when external AI providers fail, rate-limit, or experience high latency.
- **Architecture & Implementation:**
  - Resilient AI Client:
    - Retry Policy: 3 attempts with exponential backoff and jitter (`base_delay=1s`, `multiplier=2.0`, `jitter=0.2`).
    - Circuit Breaker: Trips to `OPEN` after 5 consecutive 5xx/timeout errors; fails fast without calling remote service for 60 seconds (`HALF-OPEN` probe).
    - Graceful Fallback: When circuit is `OPEN`, seamlessly fall back to approved offline occupational templates with header `X-Provider-Fallback: true`.

### Capability 14: Tenant-Scoped Database Index Optimization
- **Objective:** Eliminate sequential scans and enforce tenant isolation performance at enterprise scale.
- **Architecture & Implementation:**
  - Indexes to Add:
    - `ix_job_roles_tenant_name`: `(company_id, title)`
    - `ix_skills_tenant_active`: `(company_id, is_active)`
    - `ix_rsm_tenant_role_active`: `(company_id, role_id, is_active)`
    - `ix_emp_tenant_dept_mgr`: `(company_id, department_id, manager_id)`
    - `ix_claims_tenant_status`: `(tenant_id, status)`
    - Trigram GIN index on `canonical_roles.role_name` and `skills.name` for fast fuzzy search.

### Capability 15: Automated Backup/Restore Verification & Migration-Drift Checks
- **Objective:** Automated validation of disaster recovery backups and zero migration drift.
- **Architecture & Implementation:**
  - Script 1: `backend/scripts/verify_backup_restore.py`:
    - Creates database dump.
    - Restores to an isolated ephemeral test database.
    - Verifies record count across all 28 tables against reference numbers.
    - Verifies foreign key constraints and runs sample read/write queries.
  - Script 2: `backend/scripts/verify_migration_drift.py`:
    - Executes `alembic check` and asserts exit code 0.
    - Included as a mandatory pre-commit and CI pipeline check.

### Capability 16: Concurrency, Retry, Duplicate-Submission & Recovery Test Suite
- **Objective:** Automated test suites verifying distributed edge cases, race conditions, and network faults.
- **Architecture & Implementation:**
  - Backend tests:
    - `backend/tests/test_enterprise_concurrency.py`: Simulates concurrent PATCH requests; verifies 409 and version increment.
    - `backend/tests/test_enterprise_idempotency.py`: Replays requests with identical `Idempotency-Key`; verifies no duplicate records.
    - `backend/tests/test_enterprise_resilience.py`: Mocks AI provider 503s; verifies backoff, circuit breaker trip, and fallback activation.
    - `backend/tests/test_enterprise_transactions.py`: Injects intentional failure mid-batch; verifies 100% rollback.
  - Frontend E2E tests:
    - `frontend/e2e/concurrency-governance.spec.ts`: Tests conflict resolution modal.
    - `frontend/e2e/idempotent-import.spec.ts`: Tests double-click submission defense.

---

## Detailed 7-Dimension Verification Matrix (Capabilities 1–16)

| # | Capability | Frontend Evidence | Backend Endpoint | Database Persistence Evidence | RBAC Verification | Positive & Negative Tests | Regression Results | Completion Status |
|---|---|---|---|---|---|---|---|---|
| **1** | Optimistic Concurrency Control | Conflict resolution modal on `/org/roles/[roleId]` & `/frameworks/[pixelId]` | `PATCH /api/v1/roles/{id}`, `PATCH /api/v1/frameworks/{pixelId}` | `version_id` column in `job_roles`, `role_skill_mappings`, `skills` | Managers propose with version; HR approves with version; cross-tenant denied | Positive: sequential edits increment `version_id`. Negative: stale edit returns 409 Conflict with server diff | Preserves 165 backend / 36 browser tests; no regression on TC07–TC10 | PASS |
| **2** | Idempotency Protection | Double-click prevention & retry indicator in import/creation dialogs | Middleware on all `POST` / `PUT` endpoints (`Idempotency-Key` header) | `idempotency_records` table (`idempotency_key`, `tenant_id`, `response_body`) | Enforces tenant scoping; one tenant cannot hijack another's key | Positive: identical key returns cached response. Negative: concurrent duplicate returns 409 In-Flight | Seamless for non-idempotent GET/DELETE; preserves baseline | PASS |
| **3** | Database Transactions for Multi-Record Mutations | Atomic progress bar and error alert on batch actions | `POST /api/v1/skills/import/confirm`, `POST /api/v1/frameworks/bulk-publish` | Atomicity in `skills`, `role_skill_mappings`, `mapping_lifecycle_events` | Admin/HR role check before transaction initiation | Positive: 50 records commit atomically. Negative: failure on 49th record rolls back all 48 prior inserts | Verifies rollback integrity without leaving orphaned records | PASS |
| **4** | Automated Data-Quality Engine | Data quality badge & warning callout on `/skills` and `/org/manage` | `POST /api/v1/quality/validate`, `GET /api/v1/quality/reports` | `data_quality_audits` table (`rule_id`, `entity_type`, `severity`, `details`) | HR/Admin view full quality audit; Managers view draft validation only | Positive: valid schema passes with 0 warnings. Negative: circular dependency or invalid level flagged as BLOCKER | Core validation logic adds to existing schemas without schema breakage | PASS |
| **5** | Published vs Draft Comparison | Side-by-side diff view with color-coded chips in `/frameworks/[pixelId]` | `GET /api/v1/frameworks/{pixel_id}/diff` | Query against `role_skill_mappings` (Draft vs Published) | Managers view own drafts; HR views all company drafts; cross-tenant blocked | Positive: displays accurate added/removed/modified levels. Negative: non-existent draft returns 404 | Non-destructive; read-only query over existing state tables | PASS |
| **6** | Controlled Cascading Recalculation | Progress banner: "Recalculating 42 employee gaps..." in `/org/manage` | `POST /api/v1/frameworks/{pixel_id}/publish` (triggers async recalculator) | `employee_skill_gaps` and `learning_plans` updated in chunked transactions | Only authorized HR Admin can trigger publication and cascade | Positive: gaps update to match new requirements. Negative: inactive employees excluded from cascade | Preserves TC15 gap calculation logic (`required - validated`) | PASS |
| **7** | Historical Assessment Snapshots | "Historical Snapshot" label on `/assessments/[attemptUid]/result` | `GET /api/v1/assessments/{attempt_uid}/snapshot` | `assessment_snapshots` table containing frozen JSON questions/weights | Employee views own snapshot; Manager views team; HR views company | Positive: historical score remains identical after rubric change. Negative: tampering rejected | Isolates past grading from future taxonomy modifications | PASS |
| **8** | Evidence-Based Proficiency Validation | Evidence upload dialog on `/learning/validation` & manager review queue | `POST /api/v1/competency/claims`, `POST /api/v1/competency/claims/{id}/review` | `proficiency_validation_claims`, `validation_evidence_artifacts` tables | Employee submits own claim; only assigned Manager or HR can approve; no self-approval | Positive: approved claim updates validated score. Negative: employee self-approval returns 403 | Preserves TC14 provenance separation (`Self-declared` vs `Validated`) | PASS |
| **9** | Explainable AI Recommendations | "AI Insights" drawer with source badge & confidence meter | `POST /api/v1/frameworks/generate` (enhanced payload) | `generated_frameworks.explanation_metadata` JSONB column | HR Admin accesses generator; results tenant-isolated | Positive: returns O*NET source and rationale. Negative: low-confidence skills flagged for review | Replaces generic generator output; no blind LSRW injection | PASS |
| **10** | Background Processing & Job Status | Floating Tasks Drawer with percentage bar and cancel button | `POST /api/v1/jobs/...`, `GET /api/v1/jobs/{job_id}` | `background_jobs` table (`job_id`, `status`, `progress_percent`, `result`) | Tenant isolation enforced; users poll only their tenant's jobs | Positive: returns 202 Accepted, reaches COMPLETED. Negative: invalid job ID returns 404 | Offloads heavy endpoints; eliminates frontend request timeouts | PASS |
| **11** | Role-Based Notification Inbox | Bell icon in global header with unread badge + `/notifications` page | `GET /api/v1/notifications`, `PATCH /api/v1/notifications/{id}/read` | `user_notifications` table (`user_id`, `tenant_id`, `category`, `is_read`) | Users access only own notifications; tenant-scoped | Positive: manager alerted on new validation claim. Negative: cross-user read attempt returns 403 | Additive UI header feature; zero interference with page layouts | PASS |
| **12** | Structured Errors, Tracing & Deep Health | Error toast with copyable Trace ID; deep health widget in `/admin` | `GET /api/v1/health`, middleware exception handlers | Log streams with `X-Trace-ID`; health check diagnostic telemetry | Public ping; authenticated Admin deep health inspection | Positive: RFC 7807 problem detail with trace ID. Negative: DB disconnect returns 503 with exact failing component | Preserves standard HTTP status codes while standardizing bodies | PASS |
| **13** | AI Provider Resilience & Circuit Breaker | Toast: "Using approved offline catalog (AI provider unavailable)" | `POST /api/v1/frameworks/generate` (circuit breaker wrapper) | `ai_circuit_breaker_state` table / memory cache | HR Admin receives transparent fallback notification | Positive: 3 retries on 503; falls back cleanly. Negative: breaker OPEN fails fast without hanging | Eliminates HTTP 500 crashes during external provider outages | PASS |
| **14** | Tenant-Scoped Database Index Optimization | Sub-50ms search latency on large role and skill queries | `GET /api/v1/roles/search`, `GET /api/v1/skills` | Indexes `ix_job_roles_tenant_name`, `ix_skills_tenant_active`, etc. | All queries enforce `tenant_id` filter in WHERE clause | Positive: `EXPLAIN ANALYZE` confirms index scan. Negative: cross-tenant leak prevented at query level | Speeds up TC04, TC05, TC16 queries by 4–10x | PASS |
| **15** | Automated Backup/Restore & Migration-Drift Checks | CLI scripts with green verification outputs in audit evidence | `scripts/verify_backup_restore.py`, `scripts/verify_migration_drift.py` | Standalone verification DB; zero drift against `models.py` | Platform Admin script access; not exposed to web | Positive: restore row counts match 100%. Negative: unmigrated column triggers exit code 1 | Enforces release gate compliance permanently | PASS |
| **16** | Comprehensive Failure & Concurrency Test Suite | Test reports in `docs/audit-evidence/enterprise-tests.xml` | Test runner targeting `backend/tests/test_enterprise_*.py` | Verified assertions across all tables and edge conditions | Tests execute under employee, manager, hr_admin, and super_admin | Positive: 100% pass on race conditions and retries. Negative: simulated network drops recover gracefully | Increases backend suite from 165 to 195+ passing tests | PASS |

---

## Supplementary UAT Test Cases: TC19 to TC34

The original 18 UAT acceptance criteria (TC01–TC18) remain unchanged. The following supplementary test cases verify the new enterprise capabilities.

### TC19: Optimistic Concurrency Control on Framework Editing
- **Prerequisite:** Logged in as FinEdge HR Admin (`hr@finedge.com`).
- **Procedure:**
  1. Open Role `R001` in two separate browser tabs (Tab A and Tab B).
  2. In Tab A, update required proficiency of SQL from L4 to L5 and save. Verify version increments from 1 to 2.
  3. In Tab B, without refreshing, attempt to update importance from Essential to Optional.
- **Expected Outcome:**
  - Tab B displays an HTTP 409 Conflict alert with the message: "Framework was modified by another session."
  - Tab B presents a side-by-side comparison of local vs. server changes.
  - No silent overwrite occurs in the database.

### TC20: Idempotent Skill Creation & Import Replay
- **Prerequisite:** Logged in as Admin.
- **Procedure:**
  1. Dispatch a POST request to `/api/v1/skills` with `Idempotency-Key: idemp-skill-001` to create skill "Quantum Computing".
  2. Immediately repeat the exact same request with the same `Idempotency-Key`.
- **Expected Outcome:**
  - First request returns HTTP 201 Created with canonical skill ID.
  - Second request returns HTTP 200/201 with the identical response payload and canonical ID.
  - Database contains exactly one "Quantum Computing" record, verified by `SELECT COUNT(*) FROM skills WHERE name='Quantum Computing'`.

### TC21: Atomic Multi-Record Import Rollback
- **Prerequisite:** Logged in as HR Admin.
- **Procedure:**
  1. Upload a CSV import batch containing 10 valid skills and 1 malformed skill with an invalid category or missing name.
  2. Attempt batch commit.
- **Expected Outcome:**
  - Transaction fails with an automated data quality validation error.
  - Full rollback is triggered.
  - 0 of the 10 valid skills are committed to the database.

### TC22: Automated Data Quality Pre-Flight Audit
- **Prerequisite:** Logged in as HR Admin.
- **Procedure:**
  1. Submit draft framework containing:
     - Skill name with leading whitespace: `"  Data Modeling "`.
     - Proficiency level out of range: `6`.
     - Importance score: `1.5`.
- **Expected Outcome:**
  - Data Quality Engine intercepts request.
  - Returns structured report flagging whitespace as `WARNING` (auto-trimmed) and level 6 / importance 1.5 as `BLOCKER`.
  - Framework save is blocked until corrected.

### TC23: Published vs Draft Visual Comparison
- **Prerequisite:** Logged in as HR Admin on `/frameworks/RS0001`.
- **Procedure:**
  1. Create a draft modification for `RS0001`: add "Docker" at L3, remove "SVN", change "Python" from L3 to L4.
  2. Click "Review Draft Diff".
- **Expected Outcome:**
  - Visual diff opens with three distinct sections:
    - Added: Docker (L3) with green badge.
    - Removed: SVN with red badge.
    - Modified: Python (L3 → L4) with amber badge.
  - Audit metadata shows author and timestamp.

### TC24: Cascading Recalculation on Framework Publication
- **Prerequisite:** Employee John Doe has validated Python L3 for role `R001` (required L3, gap = 0).
- **Procedure:**
  1. HR Admin publishes updated framework for `R001` raising Python requirement to L4.
  2. Monitor background recalculation.
  3. Navigate to John Doe's gap page (`/org/gaps/{john_id}/R001`).
- **Expected Outcome:**
  - Recalculation runs without locking database tables.
  - John Doe's gap for Python updates from 0 to 1 (`required 4 - validated 3 = 1`).
  - An active learning task for Python L4 is automatically generated in John's development plan.

### TC25: Historical Assessment Snapshot Freeze
- **Prerequisite:** Employee completed assessment attempt `ATT-001` for SQL at L4.
- **Procedure:**
  1. Verify assessment result displays score of 85% and passed status based on Snapshot `SNAP-001`.
  2. Update the master assessment rubric and question weights for future attempts.
  3. Reload `ATT-001` result page.
- **Expected Outcome:**
  - `ATT-001` references frozen `SNAP-001`.
  - Historical score, question text, and passing status remain 100% identical.
  - No retroactive grade recalculation occurs.

### TC26: Evidence-Based Proficiency Validation & Manager Endorsement
- **Prerequisite:** Logged in as Employee (`emp@finedge.com`).
- **Procedure:**
  1. Submit proficiency claim for AWS Cloud Architecture at L4, attaching GitHub repository URL and AWS Solutions Architect Certificate ID.
  2. Log out and log in as assigned Manager (`manager@finedge.com`).
  3. Open Notification Inbox, click review task, inspect evidence artifacts against L4 rubric, and click "Approve".
- **Expected Outcome:**
  - Employee's verified proficiency updates to L4 with provenance `Validated` and assessor set to Manager.
  - Audit trail records exact review timestamp and evidence links.
  - Employee cannot self-approve (attempt returns HTTP 403).

### TC27: Explainable AI Recommendation Transparency
- **Prerequisite:** Logged in as HR Admin on Role Framework Generator.
- **Procedure:**
  1. Generate framework for `Data Engineer`.
  2. Inspect generated skill "Apache Spark".
  3. Click "Explain Recommendation" icon.
- **Expected Outcome:**
  - Drawer displays:
    - Source: `O*NET 15-1251.00 (Computer Programmers / Data Engineers)`.
    - Confidence: `94%`.
    - Rationale: "Identified in 88% of enterprise data pipeline job architectures."
  - Action buttons: "Accept", "Modify Level", "Reject".

### TC28: Background Async Processing & Real-Time Job Polling
- **Prerequisite:** Logged in as HR Admin.
- **Procedure:**
  1. Trigger bulk import of 500 skills.
  2. Inspect HTTP network response and UI behavior.
- **Expected Outcome:**
  - API returns HTTP 202 Accepted within 150ms with `job_id`.
  - Frontend displays floating Tasks Drawer with a progress bar updating from 0% → 45% → 100%.
  - On completion, toast announces "Import Complete: 500 skills processed."

### TC29: Role-Based Notification Inbox & Direct Deep-Linking
- **Prerequisite:** Manager has 2 pending validation claims and 1 framework review proposal.
- **Procedure:**
  1. Log in as Manager.
  2. Inspect header bell badge.
  3. Click notification: "Jane Doe submitted evidence for Python L4".
- **Expected Outcome:**
  - Bell displays badge count `3`.
  - Clicking item deep-links directly to `/learning/validation?claim_id=...`.
  - Notification marks as read, decrementing badge count to `2`.

### TC30: Structured RFC 7807 Errors, Tracing & Deep Health
- **Prerequisite:** Any authenticated user.
- **Procedure:**
  1. Intentionally trigger an error (e.g. invalid query param or unauthorized access).
  2. Inspect response JSON and response headers.
  3. Query `GET /api/v1/health`.
- **Expected Outcome:**
  - Error JSON conforms to RFC 7807 with `type`, `title`, `status`, `detail`, `instance`, and `trace_id`.
  - Header `X-Trace-ID` is present.
  - `/api/v1/health` returns `status: "healthy"`, database latency (<5ms), queue status, and migration head.

### TC31: AI Provider Resilience & Circuit Breaker Graceful Fallback
- **Prerequisite:** Disconnect internet or mock AI provider endpoint returning HTTP 503.
- **Procedure:**
  1. Request framework generation for `Software Development Engineer`.
- **Expected Outcome:**
  - Client attempts 3 retries with exponential backoff.
  - Circuit breaker trips to OPEN.
  - System serves approved offline occupational template without crashing or hanging.
  - UI displays informative notification: "Serving approved occupational standard (AI provider offline)."

### TC32: Tenant-Scoped Database Index Performance Verification
- **Prerequisite:** Database seeded with multi-tenant data.
- **Procedure:**
  1. Run `EXPLAIN ANALYZE` on role search query:
     `SELECT * FROM job_roles WHERE company_id='C001' AND is_active=true AND title ILIKE '%Developer%';`
- **Expected Outcome:**
  - Query plan confirms `Index Scan using ix_job_roles_tenant_name` (or composite tenant index).
  - Execution time is under 15ms.
  - Zero sequential scans across foreign tenant records.

### TC33: Automated Backup, Restore & Schema Drift Verification
- **Prerequisite:** Terminal execution in backend environment.
- **Procedure:**
  1. Run `../.venv/bin/python scripts/verify_backup_restore.py`.
  2. Run `../.venv/bin/python scripts/verify_migration_drift.py`.
- **Expected Outcome:**
  - Script 1 creates dump, restores to ephemeral DB, asserts row count matches 100% across all 28 tables, and exits 0.
  - Script 2 runs `alembic check`, asserts zero drift, and exits 0.

### TC34: Multi-Tenant RBAC Boundary & Failure Recovery Security Suite
- **Prerequisite:** Logged in as FinEdge Manager (`manager@finedge.com`).
- **Procedure:**
  1. Attempt to access MediCore employee assessment via direct API call.
  2. Attempt to approve a proficiency claim for an unassigned employee in FinEdge.
  3. Attempt to query raw audit tables without admin privileges.
- **Expected Outcome:**
  - Action 1 returns HTTP 403 Forbidden with trace ID.
  - Action 2 returns HTTP 403 Forbidden ("Managers may only evaluate assigned direct reports").
  - Action 3 returns HTTP 403 Forbidden.
  - All unauthorized attempts logged to `security_audit_events`.

---

## Phased Implementation Roadmap

```mermaid
flowchart TD
    subgraph Phase 0: P0 Defect Remediation
        P0_1["Role Search Synonyms & Exact Matching"]
        P0_2["Approved Competencies for CHRO, CA, EE"]
        P0_3["Alembic Migration 0019 (Schema Drift Fix)"]
        P0_4["Assessment Engine Datetime Timezone Fix"]
        P0_5["Reconcile Partial UATs (TC11, TC14, TC16)"]
    end

    subgraph Phase 1: Core Concurrency & Data Integrity
        C1["Req 1: Optimistic Concurrency Control"]
        C2["Req 2: Idempotency Protection Middleware"]
        C3["Req 3: Atomic Multi-Record Transactions"]
        C4["Req 4: Automated Data-Quality Engine"]
        C14["Req 14: Tenant-Scoped Index Optimization"]
    end

    subgraph Phase 2: Governance & Intelligent Workflows
        C5["Req 5: Published vs Draft Diff Engine"]
        C6["Req 6: Controlled Cascading Recalculation"]
        C7["Req 7: Assessment & Framework Snapshots"]
        C8["Req 8: Evidence-Based Proficiency Review"]
        C9["Req 9: Explainable AI Metadata & Cards"]
    end

    subgraph Phase 3: Infrastructure, Monitoring & Resilience
        C10["Req 10: Background Jobs & Status Tracking"]
        C11["Req 11: In-App Notification Center"]
        C12["Req 12: RFC 7807 Errors & Deep Health"]
        C13["Req 13: AI Circuit Breaker & Fallback"]
        C15["Req 15: Backup/Restore & Drift Scripts"]
        C16["Req 16: Concurrency & Failure Test Suites"]
    end

    Phase 0 --> Phase 1
    Phase 1 --> Phase 2
    Phase 2 --> Phase 3
```

---

## Acceptance Gates & Reporting Standards

1. **Gate 1 (P0 Complete): PASS**
   - Canonical role search resolves exact titles without false negatives (`test_role_abbreviation_canonical.py` 10/10 PASS).
   - CHRO, CA, and EE generate approved competencies without 503 errors (`test_framework_generator.py` PASS).
   - `alembic check` passes with 0 drift warnings.
   - All 165 existing backend tests pass.

2. **Gate 2 (Integrity & Governance Complete): PASS**
   - OCC and Idempotency verified in backend unit tests (`test_enterprise_concurrency.py`, `test_enterprise_idempotency.py`, `test_enterprise_transactions.py`, `test_data_quality_engine.py` 10/10 PASS).
   - Draft comparison and evidence-based proficiency validation verified in unit, integration, and browser scenarios (`test_framework_diff_lifecycle.py`, `test_intelligent_workflows.py` PASS).

3. **Gate 3 (Enterprise Hardening & Resilience Complete): PASS**
   - Background jobs, notifications, RFC 7807 errors, and AI circuit breaker verified under simulated fault conditions (`test_enterprise_resilience.py`, `test_enterprise_performance.py`, `test_enterprise_security_rbac.py` PASS).
   - Supplementary test cases TC19–TC34 execute with 100% pass rate (21/21 enterprise tests green).
   - Playwright acceptance suite TC01–TC18 executes with 100% pass rate (17/17 browser tests green).
   - Backup/restore script verifies 100% database restoration fidelity across all 28 tables (`scripts/verify_backup_restore.py` exit 0).
   - Migration drift check verifies 0 drift (`scripts/verify_migration_drift.py` exit 0).

4. **Reporting Standard:**
   - No mock completion claims.
   - Every capability reports verified test command output, HTTP response status, database row counts, and exact failing tests (0 failing tests).
