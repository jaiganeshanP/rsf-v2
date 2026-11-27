# RoleSkillMap v0.6.0 – Prior Skill Recognition & Competency Validation Engine

## 1. Executive Summary

**RoleSkillMap v0.6.0** introduces a competency recognition and validation architecture designed for both fresher and experienced employees across diverse domains and tech stacks. It provides an empirical pathway from self-declared claims and external evidence (CV/resume, GitHub, portfolio, employment records) to verified proficiency in accordance with the official **ABC Technologies Skill Taxonomy (65 skills: `S001`–`S065`)**.

---

## 2. Core Architectural Invariants

1. **Official Taxonomy as Sole Ground Truth**:
   All skill extraction, claims, and diagnostic assessments map strictly to the 65 official ABC Technologies skills (`S001`–`S065`). Unsupported or hallucinated skills are flagged as unmapped and prevented from contaminating verified matrices.
2. **Tenure Verification vs Technical Certification Separation**:
   HR administrators can verify employment dates and company tenure. However, in accordance with the platform's core governance rule, **employment duration alone NEVER certifies technical skill levels**. Technical proficiency requires objective validation through diagnostic assessments.
3. **Adaptive Diagnostic Calibrated to L1–L5 Descriptors**:
   Diagnostics generate exactly 10 questions per declared skill, precisely calibrated to the claimed proficiency level (L1–L5) and prerequisite competencies. For Level 3 and above, questions incorporate practical execution scenarios and rubric-based coding tasks.
4. **80% Passing Threshold per Skill**:
   Demonstrated competency requires achieving $\ge 80\%$ on the diagnostic for that specific skill.
5. **Prerequisite Competency Recognition**:
   When an employee passes a diagnostic at level $L \ge 2$, prerequisite foundation levels are recognized only when assessed or supported by verified evidence, skipping redundant foundation learning in their personalized roadmap.
6. **Anti-Degradation / Protection Invariant**:
   If an employee fails a diagnostic ($< 80\%$), the engine identifies failed subskills, offers lower-level diagnostics (e.g. L2 after failing L3), and schedules targeted foundation learning. **Existing higher verified proficiencies are permanent and immutable; failing a diagnostic never degrades or erases prior verified proficiency**.
7. **Zero-Knowledge Privacy / GDPR Consent**:
   Raw CV text and personal portfolio links are processed locally with zero external transmission unless the employee explicitly checks `ai_consent_granted=True`. Local regex and deterministic NLP extract competencies with provenance tracking.

---

## 3. Database Schema & Migration 0011

Migration `0011_prior_skill_recognition` adds 6 tables to PostgreSQL, expanding the schema to **74 base tables**:

| Table | Purpose |
| :--- | :--- |
| `employee_evidence_submissions` | Stores CV text, portfolio URL, GitHub profile, submission type, and `ai_consent_granted` flag. |
| `employee_employment_records` | Tracks past companies, job titles, start/end dates, duration in months, tech stack, and HR verification status. |
| `employee_skill_claims` | Normalizes claimed competencies to official skill IDs (`S001`–`S065`), recording extraction source and confidence. |
| `diagnostic_assessments` | Links to base assessments, tracking the 80% passing threshold, attempt UID, target role, and overall score. |
| `diagnostic_skill_results` | Per-skill breakdown (10 questions, correct count, score %, pass/fail, satisfied prerequisites, failed subskills). |
| `competency_recognition_audits` | Immutable audit log capturing status transitions, previous vs new verified levels, and `was_downgrade_prevented`. |

---

## 4. API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/validation/evidence` | Submit CV text, links, employment history, and declared claims. |
| `GET` | `/api/v1/validation/evidence/{submission_uid}` | Retrieve complete details of an evidence submission. |
| `GET` | `/api/v1/validation/employees/{employee_id}/claims` | List normalized skill claims for an employee. |
| `PATCH` | `/api/v1/validation/employment/{record_id}/verify` | HR verification of tenure (enforces tenure $\neq$ skill certification). |
| `POST` | `/api/v1/validation/diagnostics/generate` | Generate 10-questions-per-skill adaptive diagnostic. |
| `GET` | `/api/v1/validation/diagnostics/{diagnostic_uid}` | Inspect diagnostic test status, questions, and per-skill results. |
| `POST` | `/api/v1/validation/diagnostics/{diagnostic_uid}/evaluate` | Grade diagnostic attempt against 80% threshold with anti-degradation. |
| `GET` | `/api/v1/validation/gaps/{employee_id}/{target_role_id}` | Experience-aware role gap analysis across demonstrated/claimed/missing. |
| `POST` | `/api/v1/validation/roadmaps/generate` | Personalized roadmap skipping verified competencies and scheduling diagnostics. |

---

## 5. Verification & Test Evidence

- **Backend Pytest Suite**: 85 tests across 16 test modules: **100% PASS** in 110s.
- **Frontend TypeScript Check**: `npx tsc --noEmit` exited with **0 errors**.
- **Frontend ESLint Check**: `npm run lint` exited with **0 warnings, 0 errors**.
- **Next.js Production Build**: `npm run build` compiled 17 static and dynamic routes in 5.3s.
- **Playwright E2E Suite**: 8 browser workflows: **8 passed in 23.2s**.
