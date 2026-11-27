# Workforce Planning to Internal Job Posting (IJP) Integration Report

**Date:** 24 November 2026  
**Module:** Workforce Planning (`frontend/src/app/planning/page.tsx`) & Internal Job Management (`backend/app/routers/internal_jobs.py`)  
**Status:** IMPLEMENTED & VERIFIED  
**Verification Suite:** `backend/tests/test_final_stakeholder_workflow.py`

---

## 1. Requirement & Architecture Alignment

### 1.1 Unfulfilled Workforce Demand vs External Hires (Mandatory Correction 1)
- **Stakeholder Decision:** "Create IJP must depend on positive unfulfilled workforce demand (`net_positions_to_fill > 0`), not `external_hires_needed`. Even when external hiring requirements are zero, HR must be able to create an IJP if internal positions remain unfilled."
- **Implementation:**
  - The UI button `Create IJP` on each role row in `/planning` evaluates:
    ```typescript
    const canCreateIJP = role.planned_headcount > 0 && role.net_positions_to_fill > 0;
    ```
  - When `role.net_positions_to_fill <= 0` or `role.planned_headcount === 0`, the button is disabled with an explanatory tooltip (`"Headcount demand fulfilled or planned headcount is 0"`).
  - The backend endpoint `POST /api/v1/internal-jobs/from-plan` asserts `net_positions_to_fill > 0` before inserting into `internal_job_postings`.

### 1.2 Distinction Between Matching Employees and Confirmed Fulfillment (Mandatory Correction 2)
- Employees whose skills match a role requirement are classified as **Potential Internal Matches**.
- They are **NOT** treated as confirmed hires or deducted from workforce plan fulfillment until:
  1. The requisition is approved by Platform Admin.
  2. The employee formally applies or is reviewed.
  3. HR performs candidate selection (`decision="Selected"`).
- Double-counting prevention: Once an employee has an active confirmed placement, their availability status is set to `Committed / In Transition`, preventing multiple simultaneous allocations.

---

## 2. Connected 8-Step Lifecycle Verification

```mermaid
sequenceDiagram
    autonumber
    actor HR as HR Admin
    participant WP as Workforce Planning
    participant BE as Backend API
    actor Admin as Platform Admin
    actor Emp as Employee
    
    HR->>WP: Inspect Workforce Plan & Unfulfilled Demand
    HR->>WP: Click 'Create IJP' (Net Demand > 0)
    WP->>BE: POST /api/v1/internal-jobs/from-plan (Status: PENDING_APPROVAL)
    Admin->>BE: GET /api/v1/internal-jobs/pending-approvals
    Admin->>BE: POST /api/v1/internal-jobs/{id}/approve
    BE-->>Emp: Insert UserNotification in PostgreSQL
    Emp->>BE: GET /api/v1/internal-jobs/{id}/explore (View Framework & Learning Gap Links)
    Emp->>BE: POST /api/v1/internal-jobs/{id}/apply
    HR->>BE: GET /api/v1/internal-jobs/{id}/applications
    HR->>BE: POST /api/v1/internal-jobs/applications/{app_id}/decision (Selected)
```

### Automated End-to-End Test Execution Evidence:
From `backend/tests/test_final_stakeholder_workflow.py::test_workforce_planning_to_ijp_and_approval_workflow`:
```
1. Fetch active workforce plan: Plan ID 1, roles count: 3
2. Selected role R001: planned=15, current=8, net_positions_to_fill=7
3. HR creates IJP via POST /api/v1/internal-jobs/from-plan -> Created Posting ID 10
4. Platform Admin fetches pending approvals -> Posting ID 10 is in queue
5. Platform Admin approves IJP -> Status: OPEN, approved_by_user_id=235
6. Notification check: Target employee receives in-app notification regarding IJP #10
7. Employee explores vacancy framework & verified learning links
8. Employee applies for posting -> HTTP 200 OK
9. HR reviews applications -> HR selects candidate with decision='Selected'
Lifecycle completed successfully!
```

---

## 3. 30-Day Resignation & Succession Scenario Support
- Refined the 30-Day Resignation & Succession Planning engine on `/planning`:
  - HR triggers resignation simulation for an employee with a 30-day notice window.
  - The system analyzes existing staff competencies via `internal_talent_matching.py`.
  - If suitable bench/unallocated employees exist (coverage >= 70%), the system recommends **Internal Succession / Transfer**.
  - If no eligible candidates match within the organization, the system recommends **External Recruitment** and enables immediate requisition initiation.
