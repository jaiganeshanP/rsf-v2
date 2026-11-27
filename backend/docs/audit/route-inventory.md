# Phase 1: API & Frontend Route Inventory

**Audit Date:** 2026-11-20  
**Evaluator:** RSF Enterprise Systems Team  
**Scope:** Complete catalog of Backend API Endpoints & Frontend Application Pages

---

## 1. Backend API Routes Inventory

| Prefix / Module | Method | Endpoint | Authorization / Scope | Existing Status | Target Phase Alignment |
|---|---|---|---|---|---|
| **Auth** | POST | `/api/v1/auth/signup` | Public | **PASS** | Existing |
| **Auth** | POST | `/api/v1/auth/token` | Public | **PASS** | Existing |
| **Auth** | GET | `/api/v1/auth/me` | Authenticated User | **PASS** | Existing |
| **Auth** | POST | `/api/v1/auth/logout` | Authenticated User | **PASS** | Existing |
| **Auth** | POST | `/api/v1/auth/forgot-password` | Public (Enumeration protected) | **PASS** | Existing |
| **Auth** | POST | `/api/v1/auth/reset-password` | Token Validated | **PASS** | Existing |
| **Frameworks** | POST | `/api/v1/roles/generate` | Authenticated (Rate-limited) | **PASS** | Existing |
| **Frameworks** | GET | `/api/v1/roles/{role_id}` | Authenticated | **PASS** | Existing |
| **Frameworks** | GET | `/api/v1/frameworks/{pixel_id}` | Authenticated | **PASS** | Existing |
| **Frameworks** | GET | `/api/v1/frameworks/{pixel_id}/export` | Authenticated | **PASS** | Existing |
| **Frameworks** | GET | `/api/v1/frameworks/{pixel_id}/diff` | Authenticated | **PASS** | Phase 6 |
| **Frameworks** | POST | `/api/v1/frameworks/{pixel_id}/publish`| HR / Platform Admin | **PASS** | Phase 6 |
| **Competency** | GET | `/api/v1/skills/{skill_id}/competencies`| Authenticated | **PASS** | Existing |
| **Validation** | POST | `/api/v1/validation/evidence` | Employee Self | **PASS** | Existing |
| **Validation** | POST | `/api/v1/validation/claims/{claim_uid}/request-review` | Employee Self | **PASS** | Phase 4 |
| **Validation** | GET | `/api/v1/validation/review-requests` | Manager / Assessor | **PASS** | Phase 4 |
| **Validation** | POST | `/api/v1/validation/claims/{claim_uid}/validate` | Manager / Assessor | **PASS** | Phase 4 |
| **Learning** | POST | `/api/v1/learning/roadmaps/generate` | Employee Self / Manager Scope | **PASS** | Existing |
| **Learning** | GET | `/api/v1/learning/tasks/daily` | Employee Self | **PASS** | Phase 3 |
| **Learning** | POST | `/api/v1/learning/tasks/{task_id}/complete`| Employee Self | **PASS** | Phase 3 |
| **Learning** | POST | `/api/v1/learning/tasks/{task_id}/skip`| Employee Self | **PASS** | Phase 3 |
| **Learning** | POST | `/api/v1/learning/tasks/reschedule`| Employee Self | **PASS** | Phase 3 |
| **Mobility** | GET | `/api/v1/mobility/compare` | Authenticated | **PASS** | Phase 5 |
| **Mobility** | GET | `/api/v1/mobility/readiness/{employee_id}/{target_role_id}` | Employee Self / Manager / HR | **PASS** | Phase 5 |
| **Mobility** | POST | `/api/v1/mobility/aspirations` | Employee Self | **PASS** | Phase 5 |
| **Mobility** | POST | `/api/v1/mobility/decisions` | Manager / HR Scope | **PASS** | Phase 5 |
| **Workforce** | GET | `/api/v1/workforce-intelligence/summary`| Manager / HR / Admin | **PASS** | Existing |
| **Workforce** | GET | `/api/v1/workforce-intelligence/heatmap`| Manager / HR / Admin | **PASS** | Existing |
| **Taxonomy** | GET | `/api/v1/taxonomy/occupations` | Authenticated | **PASS** | Existing |
| **Taxonomy** | GET | `/api/v1/taxonomy/roles` | Authenticated | **PASS** | Existing |
| **Taxonomy** | GET | `/api/v1/taxonomy/skills` | Authenticated | **PASS** | Existing |
| **Org** | GET | `/api/v1/org/employees` | HR / Manager Scope | **PASS** | Existing |
| **Org** | GET | `/api/v1/org/employees/{id}/gaps/{role_id}`| Authorized Scope | **PASS** | Existing |
| **Org** | POST | `/api/v1/org/assessments` | Assessor Scope | **PASS** | Existing |
| **Employee Journey** | GET | `/api/v1/me/skills/summary` | Employee Self | **MISSING** | **Phase 2 (To Implement)** |
| **Employee Journey** | GET | `/api/v1/me/skills/journey` | Employee Self | **MISSING** | **Phase 2 (To Implement)** |
| **Employee Journey** | GET | `/api/v1/me/skills/{skillId}/history`| Employee Self | **MISSING** | **Phase 2 (To Implement)** |
| **Employee Journey** | GET | `/api/v1/me/skills/changes` | Employee Self | **MISSING** | **Phase 2 (To Implement)** |
| **Employee Journey** | GET | `/api/v1/me/skills/remaining` | Employee Self | **MISSING** | **Phase 2 (To Implement)** |
| **Learning Workspace**| GET | `/api/v1/me/learning/tasks` | Employee Self | **MISSING** | **Phase 3 (To Implement)** |
| **Learning Workspace**| GET | `/api/v1/me/learning/overdue` | Employee Self | **MISSING** | **Phase 3 (To Implement)** |
| **Learning Workspace**| POST| `/api/v1/me/learning/tasks/{id}/start` | Employee Self | **MISSING** | **Phase 3 (To Implement)** |
| **Learning Workspace**| POST| `/api/v1/me/learning/tasks/{id}/submit`| Employee Self | **MISSING** | **Phase 3 (To Implement)** |
| **Manager Tasks** | GET | `/api/v1/managers/team/tasks` | Manager Team Scope | **MISSING** | **Phase 3 (To Implement)** |
| **Manager Tasks** | POST| `/api/v1/managers/team/tasks` | Manager Team Scope | **MISSING** | **Phase 3 (To Implement)** |
| **Manager Tasks** | PATCH| `/api/v1/managers/team/tasks/{id}` | Manager Team Scope | **MISSING** | **Phase 3 (To Implement)** |
| **Notifications** | GET | `/api/v1/me/notifications` | Authenticated User | **MISSING** | **Phase 3 (To Implement)** |
| **Notifications** | POST| `/api/v1/me/notifications/{id}/read` | Authenticated User | **MISSING** | **Phase 3 (To Implement)** |
| **Proficiency Reqs**| POST| `/api/v1/me/proficiency-requests` | Employee Self | **MISSING** | **Phase 4 (To Implement)** |
| **Proficiency Reqs**| GET | `/api/v1/me/proficiency-requests` | Employee Self | **MISSING** | **Phase 4 (To Implement)** |
| **Proficiency Reqs**| GET | `/api/v1/me/proficiency-requests/{id}` | Employee Self / Manager | **MISSING** | **Phase 4 (To Implement)** |
| **Manager Approval**| GET | `/api/v1/managers/proficiency-requests`| Manager Team Scope | **MISSING** | **Phase 4 (To Implement)** |
| **Manager Approval**| POST| `/api/v1/managers/proficiency-requests/{id}/approve` | Manager Team Scope | **MISSING** | **Phase 4 (To Implement)** |
| **Manager Approval**| POST| `/api/v1/managers/proficiency-requests/{id}/reject` | Manager Team Scope | **MISSING** | **Phase 4 (To Implement)** |
| **Manager Approval**| POST| `/api/v1/managers/proficiency-requests/{id}/request-evidence` | Manager Team Scope | **MISSING** | **Phase 4 (To Implement)** |
| **Career Intel** | GET | `/api/v1/me/career/targets` | Employee Self | **MISSING** | **Phase 5 (To Implement)** |
| **Career Intel** | POST| `/api/v1/me/career/compare` | Employee Self | **MISSING** | **Phase 5 (To Implement)** |
| **Career Intel** | GET | `/api/v1/me/career/transferable-skills`| Employee Self | **MISSING** | **Phase 5 (To Implement)** |
| **Career Intel** | POST| `/api/v1/me/career/roadmaps` | Employee Self | **MISSING** | **Phase 5 (To Implement)** |
| **Career Intel** | GET | `/api/v1/me/career/progress` | Employee Self | **MISSING** | **Phase 5 (To Implement)** |
| **Framework Intel**| GET | `/api/v1/framework/versions` | HR / Admin | **MISSING** | **Phase 6 (To Implement)** |
| **Framework Intel**| GET | `/api/v1/framework/changes` | HR / Admin | **MISSING** | **Phase 6 (To Implement)** |
| **Framework Intel**| POST| `/api/v1/framework/versions/{id}/publish` | HR / Admin | **MISSING** | **Phase 6 (To Implement)** |
| **Framework Intel**| GET | `/api/v1/framework/changes/{id}/impact`| HR / Admin | **MISSING** | **Phase 6 (To Implement)** |
| **Framework Intel**| GET | `/api/v1/me/framework-changes` | Employee Self | **MISSING** | **Phase 6 (To Implement)** |
| **Framework Intel**| GET | `/api/v1/managers/team/framework-impact`| Manager Team Scope | **MISSING** | **Phase 6 (To Implement)** |

---

## 2. Frontend Route Inventory

| Route | Purpose | Role Scope | Status | Target Phase |
|---|---|---|---|---|
| `/` | Welcome & Role Search | Public / Authenticated | **PASS** | Existing |
| `/login` | Authentication Portal | Public | **PASS** | Existing |
| `/signup` | User Registration | Public | **PASS** | Existing |
| `/forgot-password` | Password Recovery | Public | **PASS** | Existing |
| `/frameworks/[pixelId]`| Role Skill Framework Table | All Users | **PASS** | Existing |
| `/org` | Organisation Portal Overview | Manager, HR Admin, Admin | **PASS** | Existing |
| `/org/manage` | Org Members, Roles & Framework Governance | HR Admin, Org Admin | **PASS** | Existing |
| `/org/preview/[employeeId]`| Secure Read-Only Employee Preview | HR Admin, Platform Admin | **PASS** | Existing |
| `/org/roles/[roleId]` | Role Details & Mapping | HR Admin, Manager | **PASS** | Existing |
| `/org/gaps/[employeeId]/[roleId]`| Role Gap Analysis Details | Employee, Manager, HR | **PASS** | Existing |
| `/manager` | Manager Team Overview | Manager | **PASS** | Existing (Extend in Phase 3/4) |
| `/learning/tasks` | Daily Learning Tasks Queue | Employee | **PASS** | Existing (Extend in Phase 3) |
| `/learning/streaks` | Streaks & Activity Heatmap | Employee | **PASS** | Existing |
| `/learning/validation` | Evidence Submission & Review Queue | Employee, Manager | **PASS** | Existing (Extend in Phase 4) |
| `/mobility` | Career Mobility Hub | Employee, Manager, HR | **PASS** | Existing (Extend in Phase 5) |
| `/planning` | Development Plan Overview | Employee, Manager | **PASS** | Existing |
| `/market-data` | Ingested Job Postings Analytics | HR Admin, Admin | **PASS** | Existing |
| `/sources` | Crawled Market Data Sources | Platform Admin | **PASS** | Existing |
| `/skills` | Skill Library Catalog | All Roles | **PASS** | Existing |
| `/intelligence` | Taxonomy Explorer & Graph | All Roles | **PASS** | Existing |
| `/evolution` | Market Evolution Trends | HR, Manager, Admin | **PASS** | Existing |
| `/admin` | Platform Admin Portal | Platform Admin | **PASS** | Existing |
| `/admin/health` | System Health Monitoring | Platform Admin | **PASS** | Existing |
| `/admin/reviews` | Taxonomy Review Queue | Platform Admin | **PASS** | Existing |
| `/me` | **Unified Employee Dashboard** | Employee | **MISSING** | **Phase 2 (To Implement)** |
| `/me/skills/journey` | **My Skill Progression Timeline** | Employee | **MISSING** | **Phase 2 (To Implement)** |
| `/me/learning` | **My Learning Workspace** | Employee | **MISSING** | **Phase 3 (To Implement)** |
| `/me/skills/changes` | **Framework Change Impact View** | Employee | **MISSING** | **Phase 6 (To Implement)** |

