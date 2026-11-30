# Phase 7 Deliverable 02: Enterprise System Architecture

## 1. System Architecture Overview

The Role Skill Framework (RSF) is designed as a high-integrity, multi-tenant enterprise intelligence platform. The architecture cleanly separates presentation, business logic, orchestration, and persistence, maintaining PostgreSQL as the single source of truth with strict transaction guarantees.

```mermaid
flowchart TD
    subgraph ClientLayer["Frontend Client Layer (Next.js 15 App Router)"]
        UI_Me["/me (Employee Growth Dashboard)"]
        UI_Journey["/me/skills/journey (Progression Timeline)"]
        UI_Learning["/me/learning (Task Workspace & Submission)"]
        UI_Changes["/me/skills/changes (Framework Evolution)"]
        UI_Manager["/manager (Manager Validation Queue)"]
        UI_Mobility["/mobility (Cross-Domain Career Paths)"]
        UI_Admin["/admin & /governance (Framework Governance)"]
    end

    subgraph APIGateway["API Gateway & Middleware Layer"]
        CORS["CORS & Request Context Middleware"]
        AuthMid["JWT Authentication & RBAC Policy Enforcement"]
        TenantFilter["Tenant Isolation Scope (company_id)"]
    end

    subgraph ServiceLayer["Backend Application Layer (FastAPI & SQLAlchemy 2.0)"]
        RouterMe["Me & Growth Intelligence Router (/api/v1/me/skills)"]
        RouterLearning["Learning & Overdue Engine (/api/v1/me/learning)"]
        RouterProficiency["Proficiency Request & Approval Router (/api/v1/me/proficiency-requests)"]
        RouterGovernance["Framework Version Governance (/api/v1/framework/versions)"]
        ReadinessEngine["Readiness & Gap Calculation Engine (deterministic)"]
        MobilityEngine["Cross-Domain Skill Transferability Engine"]
    end

    subgraph PersistenceLayer["Authoritative Persistence Layer (PostgreSQL)"]
        T_Users["users & employees"]
        T_Roles["job_roles & role_skill_mappings"]
        T_Skills["canonical_skills & taxonomy_nodes"]
        T_Assessments["employee_skill_assessments"]
        T_History["employee_skill_history (Immutable Audit Trail)"]
        T_Requests["proficiency_change_requests (Evidence Workflow)"]
        T_Tasks["learning_tasks (Development Execution)"]
        T_Notifications["employee_notifications (Escalation Alerts)"]
    end

    ClientLayer --> APIGateway
    APIGateway --> ServiceLayer
    ServiceLayer --> PersistenceLayer
```

---

## 2. Component Subsystems

### 2.1 Frontend Subsystem (Next.js 15 App Router)
- **Role & Persona Partitioning:** Ordinary employees access `/me`, `/me/skills/journey`, `/me/learning`, `/me/skills/changes`, `/mobility`, and `/learning/streaks`. Internal AI-generation, catalog discovery, and global taxonomy editing controls are strictly restricted to managers and platform administrators.
- **State Management & Data Synchronization:** React Query (`@tanstack/react-query`) handles query caching, background revalidation, and optimistic mutation rollbacks.
- **Design Tokens & Accessibility:** Tailwind CSS utility styling with high-contrast accessibility tags, keyboard navigability (WCAG 2.1 AA), and zero synthetic dummy arrays.

### 2.2 Backend Subsystem (FastAPI 0.115+)
- **Dependency Injection:** Centralized `get_db` yielding transactional SQLAlchemy sessions, and `get_current_user` enforcing active JWT token validation.
- **Authorization & Scoping:** Tenant isolation is enforced in every database query filter: `company_id == current_user.company_id`. Cross-tenant queries are blocked at the engine layer.
- **Calculation Determinism:** Skill gaps, readiness percentages, and skill overlap metrics are computed deterministically without probabilistic or non-reproducible calculations.

### 2.3 Persistence Subsystem (PostgreSQL)
- **Relational Integrity:** Foreign keys across `employees`, `job_roles`, `canonical_skills`, `employee_skill_assessments`, and `employee_skill_history`.
- **Additive History Table:** `employee_skill_history` provides an append-only event stream ensuring historical ratings cannot be lost or destructively overwritten.
- **ACID Transaction Safeguards:** All approvals execute in atomic transactions—simultaneously updating request state, recording the assessment, and appending to the history ledger.

## Verified local framework routing, 30 November 2026

```mermaid
flowchart LR
  Browser --> FastAPI
  FastAPI --> Authorization
  Authorization --> Lookup["PostgreSQL framework lookup"]
  Lookup -->|Reusable authorized framework| Result
  Lookup -->|Miss| Ollama["Ollama qwen2.5:1.5b"]
  Ollama -->|Unavailable| OpenRouter["Free OpenRouter fallback"]
  Ollama --> Validation["Structured validation"]
  OpenRouter --> Validation
  Validation --> Persistence["PostgreSQL draft and provenance"]
  Persistence --> Result
  Persistence --> Review["Review, approval and publication"]
```

Local HTTP evidence covers generation, persistence and reuse. The live cloud probe returned HTTP 429.

## Hosting configuration still required

Provision production PostgreSQL, Redis and SMTP during the authorized VPS stage. Replace the development JWT secret and database credentials with managed secrets, configure a separate credential-encryption key, and disable demo accounts, email testing, and reset-link disclosure. Restrict CORS to the company frontend origin. Require verified TLS for external services and keep the local Ollama endpoint private. Configure the company domain, reverse proxy, HTTPS certificates, firewall, monitoring and backup policy on the VPS.

The local SMTP wire test confirmed acceptance by an isolated TCP sink. Authentication rejection and missing-host failure also passed. Company SMTP delivery and the Redis broker remain separate hosting checks. Redis backs the optional collection worker and scheduler, and the main API remains available when Redis is unconfigured.
