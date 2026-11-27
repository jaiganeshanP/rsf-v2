# Phase 7 Deliverable 06: Employee, Manager, and HR Operational Workflows

## 1. Overview of Enterprise Scenarios

This document diagrams and validates the core end-to-end operational scenarios connecting Employees, Managers, and HR Administrators across the RSF platform.

---

## 2. Sequence Diagrams

### 2.1 Scenario A: Employee Skill Journey & Audit Visibility
```mermaid
sequenceDiagram
    actor Employee
    participant Browser as Next.js Client (/me/skills/journey)
    participant API as FastAPI Router (/api/v1/me/skills)
    participant DB as PostgreSQL (employee_skill_history)

    Employee->>Browser: Opens /me/skills/journey
    Browser->>API: GET /api/v1/me/skills/journey (JWT bearer)
    API->>DB: Query employee_skill_assessments & role_skill_mappings
    API->>DB: Query employee_skill_history (chronological order)
    DB-->>API: Return assessment records & historical audit events
    API-->>Browser: 200 OK (journey list with previous, current, required, approvers)
    Browser-->>Employee: Renders progression timeline with gap closure status pills
```

---

### 2.2 Scenario B: Learning Task Completion & Invariant Protection
```mermaid
sequenceDiagram
    actor Employee
    participant Browser as Next.js Client (/me/learning)
    participant API as FastAPI Router (/api/v1/me/learning)
    participant DB as PostgreSQL (learning_tasks & assessments)

    Employee->>Browser: Clicks "Submit Deliverable" on Task
    Browser->>API: POST /api/v1/me/learning/tasks/{id}/submit (notes, minutes)
    API->>DB: UPDATE learning_tasks SET status='submitted', progress_percent=100
    DB-->>API: Task state updated
    API-->>Browser: 200 OK (Task marked submitted)
    Note over API,DB: INVARIANT: employee_skill_assessments is NOT touched!
    Employee->>Browser: Reloads /me/skills/summary
    Browser->>API: GET /api/v1/me/skills/summary
    API->>DB: Query validated proficiency
    DB-->>API: Validated proficiency is unchanged
    Browser-->>Employee: Displays Task as complete, but validated skill level remains unchanged
```

---

### 2.3 Scenario C: Overdue Learning Engine and Escalation
```mermaid
sequenceDiagram
    actor Manager
    participant OverdueEngine as Background Overdue Engine
    participant DB as PostgreSQL (learning_tasks & notifications)
    actor Employee

    Manager->>DB: Assigns Learning Task with Due Date (due_date = D)
    Note over OverdueEngine: Time advances past due_date (D + 14 days)
    OverdueEngine->>DB: SELECT tasks WHERE status != 'completed' AND due_date < NOW()
    OverdueEngine->>DB: Calculate days_overdue (14 days)
    OverdueEngine->>DB: Set escalation_tier = 'manager_followup' / 'hr_escalated'
    OverdueEngine->>DB: INSERT INTO employee_notifications (task overdue alert)
    Employee->>DB: GET /api/v1/me/learning/overdue
    DB-->>Employee: Returns overdue tasks with active escalation warning
```

---

### 2.4 Scenario D: Demonstrated Project Evidence & Atomic Manager Approval
```mermaid
sequenceDiagram
    actor Employee
    participant Browser as Next.js Client (/me)
    participant API as FastAPI Router (/api/v1/me/proficiency-requests)
    participant DB as PostgreSQL
    actor Manager

    Employee->>Browser: Fills Project Evidence Modal (Repo URL, Project Description)
    Browser->>API: POST /api/v1/me/proficiency-requests
    API->>DB: INSERT INTO proficiency_change_requests (status='pending')
    DB-->>API: Created (request_uid)
    
    Manager->>API: GET /api/v1/managers/proficiency-requests
    API->>DB: SELECT pending requests for team
    DB-->>Manager: Returns request queue
    
    Manager->>API: POST /api/v1/managers/proficiency-requests/{uid}/approve
    Note over API: RBAC Check: Manager ID != Employee ID (Self-approval blocked)
    rect rgb(240, 255, 240)
        Note over API,DB: BEGIN ATOMIC TRANSACTION
        API->>DB: UPDATE proficiency_change_requests SET status='approved'
        API->>DB: UPSERT employee_skill_assessments (assessed_level = new_level)
        API->>DB: INSERT employee_skill_history (previous_level, new_level, source, approver)
        API->>DB: INSERT employee_notifications (approval alert)
        Note over API,DB: COMMIT TRANSACTION
    end
    API-->>Manager: 200 OK (Approved)
```

---

### 2.5 Scenario E: Framework Governance Evolution & Employee Notification
```mermaid
sequenceDiagram
    actor HR as HR Admin
    participant Governance as Framework Governance API (/framework/versions)
    participant DB as PostgreSQL (job_roles & role_skill_mappings)
    participant Notification as Notification Dispatcher
    actor Employee

    HR->>Governance: POST /api/v1/framework/versions/{pixel_id}/publish
    Governance->>DB: Create snapshot of new version (version_id = 'v2.1')
    Governance->>DB: Detect diff (new skill S065 added, S001 level raised from L2 to L3)
    Governance->>DB: Find affected employees assigned to this role
    Governance->>Notification: Dispatch employee_notifications (role requirements updated)
    Employee->>Governance: GET /api/v1/me/skills/changes
    Governance-->>Employee: Displays new skill requirements and recommended validation action
```
