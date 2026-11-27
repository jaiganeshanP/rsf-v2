# Phase 7 Deliverable 05: REST API Contracts Specification

## 1. Overview

All API endpoints are hosted under `/api/v1/` on the FastAPI backend, protected by JWT bearer authentication, multi-tenant company filters, and role-based permissions.

---

## 2. Employee Skill Intelligence Endpoints (`/api/v1/me/*`)

### 2.1 `GET /api/v1/me/skills/summary`
Returns personalized employee dashboard overview with KPI cards and competency metrics.
- **Auth:** Any authenticated employee.
- **Response `200 OK`:**
  ```json
  {
    "employee": {
      "id": "EMP-001",
      "full_name": "Alex Mercer",
      "role_id": "R004",
      "role_title": "Backend Developer",
      "department": "Engineering"
    },
    "metrics": {
      "overall_validated_proficiency": 2.8,
      "current_role_readiness_percent": 80.0,
      "completed_development_activities": 4,
      "skills_improved_this_month": 2,
      "newly_required_skills_count": 1,
      "pending_manager_approvals_count": 1,
      "overdue_learning_tasks_count": 0
    },
    "next_recommended_action": {
      "action_type": "submit_project_evidence",
      "skill_id": "S001",
      "skill_name": "Python Programming",
      "title": "Submit Python Project Evidence"
    },
    "skills": [...]
  }
  ```

### 2.2 `GET /api/v1/me/skills/journey`
Returns chronological, immutable skill progression records and timeline.
- **Response `200 OK`:**
  ```json
  {
    "employee_id": "EMP-001",
    "journey": [
      {
        "skill_id": "S001",
        "skill_name": "Python Programming",
        "previous_validated_level": 1,
        "current_validated_level": 3,
        "required_level": 3,
        "self_reported_level": 3,
        "validation_status": "validated",
        "learning_status": "completed",
        "framework_status": "existing_requirement",
        "evidence_summary": "Production microservice refactoring in PR #104",
        "approved_by": "Manager Jane Doe",
        "effective_at": "2026-11-15T10:30:00Z"
      }
    ]
  }
  ```

### 2.3 `GET /api/v1/me/skills/{skill_id}/history`
Returns complete immutable transition log for a specific skill.

### 2.4 `GET /api/v1/me/learning/tasks` & `GET /api/v1/me/learning/overdue`
Returns employee's assigned learning tasks, progress, overdue status, and escalation tiers (`standard`, `manager_followup`, `hr_escalated`).

### 2.5 `POST /api/v1/me/learning/tasks/{id}/start` & `POST /api/v1/me/learning/tasks/{id}/submit`
Transitions task state from `assigned` to `in_progress` and from `in_progress` to `submitted` with evidence notes and time spent.

---

## 3. Project Proficiency Change Request Endpoints

### 3.1 `POST /api/v1/me/proficiency-requests`
Submits demonstrable project evidence for formal level promotion.
- **Payload:**
  ```json
  {
    "skill_id": "S001",
    "requested_level": 3,
    "project_name": "High Throughput Ingestion Pipeline",
    "project_description": "Architected async Kafka ingestion service handling 10k eps.",
    "repository_url": "https://github.com/org/ingest-svc",
    "supporting_documents": "Design spec and benchmark run logs",
    "explanation": "Demonstrated Level 3 concurrent architecture competency."
  }
  ```

### 3.2 `GET /api/v1/managers/proficiency-requests`
Manager queue of pending proficiency submissions scoped to direct reports or department.

### 3.3 `POST /api/v1/managers/proficiency-requests/{request_uid}/approve`
Atomically approves the request, updates `employee_skill_assessments`, appends to `employee_skill_history`, and creates an employee notification.
- **Guard:** Self-approval forbidden (HTTP 403).

### 3.4 `POST /api/v1/managers/proficiency-requests/{request_uid}/reject` & `/request-evidence`
Rejects or requests additional evidence with feedback text.

---

## 4. Framework Governance Endpoints (`/api/v1/framework/*`)

- `GET /api/v1/framework/versions`: Lists historical published snapshots of role frameworks.
- `GET /api/v1/framework/changes`: Lists skill changes between framework versions.
- `POST /api/v1/framework/versions/{pixel_id}/publish`: Publishes new framework revision and logs diff.
- `GET /api/v1/framework/changes/{pixel_id}/impact`: Computes employee impact across company roles.
