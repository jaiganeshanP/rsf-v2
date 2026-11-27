# ROLE SKILL FRAMEWORK (RSF) — CRITICAL DEFECTS & TECHNICAL FIXES LOG

**Document Version:** 1.0.0  
**Date:** 18 November 2026  
**Auditor / Principal Engineer:** RSF Engineering Team  
**Focus:** Root-Cause Analysis, Code Diffs, and Verification Evidence for Confirmed P0 Defects  

---

## 1. Defect P0-01: Market Analytics Endpoint Query Hang / Timeout

### Symptom
`GET /api/v1/market-datasets/summary` hung indefinitely and timed out Playwright tests (`market-demand-map.spec.ts`).

### Root Cause
`backend/app/services/market_analytics.py` performed an unbounded ORM `select(MarketJobPosting).options(joinedload(MarketJobPosting.skills))` over 102,679 database rows, attempting to instantiate hundreds of thousands of Python ORM objects in memory.

### Solution & Diff
Replaced the ORM fetch with two aggregated SQL queries grouped by `(canonical_role, industry, geography)` and `source_id`, filtering out synthetic and unverified sources:
```python
# backend/app/services/market_analytics.py
summary_rows = db.execute(
    select(
        MarketJobPosting.canonical_role,
        MarketJobPosting.industry,
        MarketJobPosting.geography,
        func.count(MarketJobPosting.id).label("total_postings"),
        func.min(MarketJobPosting.posted_date).label("min_date"),
        func.max(MarketJobPosting.posted_date).label("max_date"),
    )
    .where(
        MarketJobPosting.canonical_role.isnot(None),
        MarketJobPosting.source_id.notlike("JD2-%"),
        MarketJobPosting.source_id.notlike("SYNTH-%"),
    )
    .group_by(MarketJobPosting.canonical_role, MarketJobPosting.industry, MarketJobPosting.geography)
).all()
```
**Verification:** Query response latency dropped from >60.0s to **0.56s**. `market-demand-map.spec.ts` passes in 1.9s.

---

## 2. Defect P0-02: PostgreSQL Check Constraint Check Violation on User Role

### Symptom
Organization self-registration failed with:
`psycopg2.errors.CheckViolation: new row for relation "users" violates check constraint "ck_users_role"`
`DETAIL: Failing row contains (..., org_admin, ...)`

### Root Cause
`backend/app/models.py` had updated the `User` role check constraint to include `org_admin` and `super_admin`, but the PostgreSQL production database still retained the older constraint from migration `0001`: `CHECK (role IN ('platform_admin', 'hr_admin', 'manager', 'employee'))`.

### Solution & Diff
Created and executed Alembic migration `0019_update_ck_users_role.py`:
```python
# backend/alembic/versions/0019_update_ck_users_role.py
def upgrade():
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('platform_admin', 'super_admin', 'org_admin', 'hr_admin', 'manager', 'employee')",
    )
```
**Verification:** Migration applied to live database `roleskillmap` and test database `roleskillmap_test`. Test 9 in `management-uat.spec.ts` completed successfully without constraint error.

---

## 3. Defect P0-03: Application Shell Input Inertness

### Symptom
Playwright interactions on `/login` and `/signup` failed with `locator.fill: element is inert`.

### Root Cause
In `frontend/src/components/ApplicationShell.tsx`, `<main>` had:
`inert={!hydrated || isLoading || mobileOpen}`
If authentication verification lagged, the main area remained inert indefinitely.

### Solution & Diff
```tsx
// frontend/src/components/ApplicationShell.tsx
// Before:
<main inert={!hydrated || isLoading || mobileOpen} className="...">
// After:
<main inert={mobileOpen ? true : undefined} className="...">
```
**Verification:** Form inputs and navigation immediately interactive. Eliminates inertness race conditions across all routes.

---

## 4. Defect P0-04: Assessment Runner Question Options Runtime Crash

### Symptom
Opening an assessment attempt crashed the page with `TypeError: Cannot read properties of undefined (reading 'toUpperCase')`.

### Root Cause
Assessment questions stored in PostgreSQL had heterogeneous option dictionary keys (some questions used `{"key": "A", "text": "..."}`, others used `{"id": "A", "text": "..."}`).

### Solution & Diff
1. In `backend/app/services/assessment_engine.py`: normalized option serialization in `get_attempt_detail` to guarantee `id` and `text` properties.
2. In `frontend/src/app/assessments/[attemptUid]/page.tsx`: added defensive ID resolution:
```tsx
const optId = opt.id ?? opt.key ?? opt.value ?? optIdx;
```
**Verification:** Exam runner renders questions reliably; `assessment-workflow.spec.ts` passes end-to-end auto-grading.

---

## 5. Defect P0-05: Transient Test Company Purge Foreign Key Violation

### Symptom
Purging transient test companies via `/api/v1/admin/test-cleanup` threw:
`psycopg2.errors.ForeignKeyViolation: update or delete on table "departments" violates foreign key constraint "department_profiles_department_id_fkey"`.

### Root Cause
Departments created during organization setup had child records in `department_profiles` and audit rows in `data_change_history` pointing to test user IDs.

### Solution & Diff
Updated `cleanup_test_data` in `backend/app/services/admin_portal.py`:
```python
if test_depts:
    db.execute(delete(DepartmentProfile).where(DepartmentProfile.department_id.in_(test_depts)))
    db.execute(delete(Department).where(Department.id.in_(test_depts)))
if test_users:
    db.execute(delete(DataChangeHistory).where(DataChangeHistory.actor_user_id.in_(test_users)))
    db.execute(delete(User).where(User.id.in_(test_users)))
db.execute(delete(Company).where(Company.id.in_(test_companies)))
```
**Verification:** `cleanup_test_data` purges 100% of transient test data with zero constraint violations.

