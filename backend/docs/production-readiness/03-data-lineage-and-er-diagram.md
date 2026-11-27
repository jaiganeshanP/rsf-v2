# Phase 7 Deliverable 03: Data Lineage and Entity-Relationship Design

## 1. Complete End-to-End Data Lineage

The data lineage traces evidence and requirements from canonical market definitions through employee historical progress.

```mermaid
flowchart LR
    A["Market Evidence / Import Workbooks"] --> B["Canonical Skill Taxonomy (canonical_skills)"]
    B --> C["Role & Skill Mapping (role_skill_mappings)"]
    C --> D["Published Organization Framework (job_roles & Pixel IDs)"]
    D --> E["Employee Role Assignment (employees)"]
    E --> F["Demonstrated Project Evidence (proficiency_change_requests)"]
    F --> G["Manager Verification & Sign-off"]
    G --> H["Validated Assessment (employee_skill_assessments)"]
    H --> I["Immutable Audit History (employee_skill_history)"]
    I --> J["Readiness & Gap Engine (share_met_percent)"]
    J --> K["Development & Learning Tasks (learning_tasks)"]
    K --> L["Career Mobility & Transferable Skills"]
```

---

## 2. Entity-Relationship Diagram

```mermaid
erDiagram
    COMPANIES ||--o{ EMPLOYEES : employs
    COMPANIES ||--o{ JOB_ROLES : defines
    JOB_ROLES ||--o{ ROLE_SKILL_MAPPINGS : requires
    CANONICAL_SKILLS ||--o{ ROLE_SKILL_MAPPINGS : maps_to
    EMPLOYEES ||--o{ EMPLOYEE_SKILL_ASSESSMENTS : achieves
    CANONICAL_SKILLS ||--o{ EMPLOYEE_SKILL_ASSESSMENTS : evaluated_for
    EMPLOYEES ||--o{ EMPLOYEE_SKILL_HISTORY : audits
    CANONICAL_SKILLS ||--o{ EMPLOYEE_SKILL_HISTORY : tracks_history
    EMPLOYEES ||--o{ PROFICIENCY_CHANGE_REQUESTS : requests
    CANONICAL_SKILLS ||--o{ PROFICIENCY_CHANGE_REQUESTS : targets_skill
    EMPLOYEES ||--o{ LEARNING_TASKS : executes
    CANONICAL_SKILLS ||--o{ LEARNING_TASKS : develops_skill
    EMPLOYEES ||--o{ EMPLOYEE_NOTIFICATIONS : alerts

    EMPLOYEES {
        string id PK
        string company_id FK
        string full_name
        string email
        string role_id FK
        string manager_id FK
    }

    JOB_ROLES {
        string id PK
        string company_id FK
        string title
        string department_id
        string job_family
        string version_id
        string status
    }

    CANONICAL_SKILLS {
        string id PK
        string name
        string category
        string domain
        int max_level
    }

    ROLE_SKILL_MAPPINGS {
        int id PK
        string role_id FK
        string skill_id FK
        int required_level
        string importance
    }

    EMPLOYEE_SKILL_ASSESSMENTS {
        int id PK
        string company_id FK
        string employee_id FK
        string skill_id FK
        int assessed_level
        string provenance
        string assessor_name
        timestamp assessed_on
    }

    EMPLOYEE_SKILL_HISTORY {
        uuid id PK
        string company_id FK
        string employee_id FK
        string skill_id FK
        int previous_level
        int new_level
        string change_source
        uuid evidence_id
        string approved_by
        timestamp effective_at
        timestamp created_at
    }

    PROFICIENCY_CHANGE_REQUESTS {
        uuid id PK
        string request_uid UK
        string company_id FK
        string employee_id FK
        string skill_id FK
        int current_level
        int requested_level
        string project_name
        text project_description
        string repository_url
        text supporting_documents
        text explanation
        string status
        string assigned_reviewer_id FK
        text reviewer_feedback
        timestamp reviewed_at
        timestamp created_at
    }

    LEARNING_TASKS {
        int id PK
        string company_id FK
        string employee_id FK
        string skill_id FK
        string title
        text description
        string task_type
        string priority
        string status
        int progress_percent
        string assigned_by
        date due_date
        timestamp submitted_at
        text evidence
        string review_status
        text manager_feedback
    }
```

---

## 3. Data Integrity Invariants

1. **Canonical Identifier Invariant:** `S001` through `S065` and canonical role IDs (`R001`, `R004`, etc.) are permanent reference keys.
2. **Tenant Isolation Invariant:** Every employee query and skill record is scoped by `company_id`. No query across tenant boundaries is permitted without multi-tenant global administrative roles.
3. **Audit History Invariant:** Every change to `employee_skill_assessments.assessed_level` creates an immutable corresponding entry in `employee_skill_history`.
4. **Non-Equivalence Invariant:** `learning_tasks.status == 'completed'` changes learning progress metrics, but NEVER writes to `employee_skill_assessments` or `employee_skill_history`.
