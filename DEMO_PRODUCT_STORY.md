# Role Skill Framework (RSF): Stakeholder Product Walkthrough Guide

**Document:** `DEMO_PRODUCT_STORY.md`  
**Target Audience:** Non-technical Executive Stakeholders, Product Owners, and HR Business Partners  
**Target Duration:** 30 Minutes  
**Enterprise Demonstration Company:** FinEdge Enterprise (`FinEdge`, Banking & Financial Services, `C001`)  
**Core Demonstration Employee:** Rahul Sharma (Employee ID: `E001`, Email: `employee@finedge.demo`)

---

## Executive Overview: The Three Core Answers

### 1. What have we built?
We have built the **Role Skill Framework (RSF)** — an enterprise-grade Workforce Skill Intelligence & Career Mobility Platform. It bridges the divide between external labor market expectations and internal enterprise capabilities by unifying job taxonomy engineering, objective competency verification, multi-tenant governance, employee career development, and predictive workforce planning into a single verifiable system of record.

### 2. What does the application do?
1. **Governs Job Architectures & Skills:** Translates job descriptions and market taxonomies into standardized, 5-level proficiency frameworks with strict maker-checker approval.
2. **Objectively Benchmarks & Verifies Competency:** Replaces subjective self-declarations with verifiable skill assessments, psychometric calibrations, and manager/expert review loops.
3. **Drives Internal Career Mobility & Learning:** Computes real-time skill gaps between an employee’s verified profile and target aspirational roles or internal job openings (IGPT), automatically generating daily learning actions without artificial score inflation.
4. **Delivers Macro Workforce Intelligence:** Aggregates ground-level skills into departmental heatmaps, capability indexes, and what-if workforce planning scenarios with differential privacy.

### 3. How does it do it?
- **AI-Assisted Taxonomy Engineering:** Ingests unstandardized roles, extracts canonical competencies using standardized O*NET/Lightcast/ESCO taxonomies, and generates 5-level rubrics.
- **Strict Maker-Checker Governance:** Separates authoring (drafting roles, proposing mappings) from authorization (publishing frameworks, approving levels) with tamper-proof audit trails.
- **Deterministic Skill Verification:** Evaluates role-skill assessments at an 80% passing threshold, recording verified levels in PostgreSQL and feeding dynamic skill vectors.
- **Explainable Mathematical Readiness:** Evaluates career readiness using the original PRD formula:
  $$\text{Readiness \%} = \left(\frac{\text{Number of Satisfied Skills}}{\text{Total Required Skills in Target Role}}\right) \times 100$$
  This yields mathematically explainable benchmarks: **9.1%** for BI Analyst (1 / 11 skills satisfied) and **33.3%** for AML Analyst (2 / 6 skills satisfied).
- **Enterprise Multi-Tenancy & Hard RBAC:** Strictly isolates organization employees from public fresher paths, guaranteeing organizational governance boundaries.

---

## The 5 Default Proficiency Levels

Every competency in the platform follows the standardized 5-tier behavioral rubric:
* **Level 1 (L1) — Awareness:** Knows the core concept and purpose; applies it only with step-by-step guidance on simple tasks.
* **Level 2 (L2) — Foundational:** Performs routine tasks independently following established procedures; seeks guidance for exceptions.
* **Level 3 (L3) — Competent:** Performs routine and varied tasks autonomously; selects suitable methods and troubleshoots problems.
* **Level 4 (L4) — Advanced:** Autonomous execution across complex problems; mentors team members and adapts frameworks.
* **Level 5 (L5) — Expert:** Defines organizational standards, drives architecture, and provides authoritative specialist direction.

---

## 30-Minute Demonstration Walkthrough

| Timing | Phase | Active Persona & Account | Screen / Route | Core Message & Business Outcome |
| :--- | :--- | :--- | :--- | :--- |
| **00:00 - 04:00** | **System Genesis & Tenant Governance** | Super Admin (`superadmin@platform.demo`) | `/welcome` & `/org` | Provisioning new enterprise tenants, setting global taxonomy standards, system health telemetry. |
| **04:00 - 08:00** | **Tenant Administration & Setup** | Org Admin (`orgadmin@finedge.demo`) | `/org` & `/org/manage` | Setting up departments, provisioning managers and HR administrators, configuring tenant boundaries. |
| **08:00 - 12:00** | **Role Architecture & AI Frameworks** | HR Admin (`hr@finedge.demo`) | `/roles` & `/roles/queue` | Search roles, AI draft framework generation, Pixel ID assignment, Mandatory vs Preferred skill mapping. |
| **12:00 - 15:00** | **Maker-Checker Approval & Publication** | Dept Head (`head.dataanalytics@finedge.demo`) | `/manager` & `/org/manage` | Maker cannot self-approve; Department Head reviews proposed mappings, verifies domain rigor, publishes framework. |
| **15:00 - 19:00** | **Employee Skill Verification & Gaps** | Employee (`employee@finedge.demo`) | `/welcome` & `/me` | Strictly isolated from fresher flows; views verified skills, takes adaptive MCQ assessment ($\ge 80\%$), verified level updates. |
| **19:00 - 22:00** | **Manager Validation & Team Review** | Manager (`manager.dataanalytics@finedge.demo`) | `/manager` & `/assessments` | Reviews team competency matrix, validates employee claims, checks assessment window compliance. |
| **22:00 - 26:00** | **Career Mobility & Internal Vacancies** | Employee & HR Admin | `/mobility` & `/me/career` | Exact PRD readiness: 9.1% BI Analyst & 33.3% AML Analyst; non-blocking planning; apply to internal vacancy (25% match). |
| **26:00 - 30:00** | **Workforce Intelligence & Planning** | Executive (`executive@finedge.demo`) | `/intelligence` & `/planning` | Macro capability index, critical shortage heatmaps, 12-month workforce scenarios with strict read-only enforcement. |

---

## Screen-by-Screen Persona Guide (All 9 Personas)

### 1. Super Admin (Platform Custodian)
* **Account:** `superadmin@platform.demo` / `demo1234`
* **Landing Screen:** `/welcome` (Command Center) & `/org` (Organisations)
* **What they see:** Global tenant directory, system latency (0.86ms), migration head, active circuit breakers.
* **Key Action:** Provisioned tenant `Test Bank Alpha Isolated` (`C648D4BD682`) via `POST /api/v1/org/companies`.
* **Prohibited:** Cannot view individual un-anonymized employee records.

### 2. Org Admin (Tenant Governor)
* **Account:** `orgadmin@finedge.demo` / `demo1234`
* **Landing Screen:** `/welcome` & `/org` (Tenant Administration)
* **What they see:** FinEdge departments, member lists, pending mapping proposals.
* **Key Action:** Provisions HR and Manager members; acts as Checker approving mapping proposals (`POST /api/v1/org/mapping-proposals/{id}/review`).
* **Prohibited:** Cannot approve own submitted proposals (Maker-Checker enforced).

### 3. HR Admin (Framework Architect)
* **Account:** `hr@finedge.demo` / `demo1234`
* **Landing Screen:** `/welcome` & `/roles` (Job Architecture)
* **What they see:** 12 active tenant job roles, 36 skills, pending framework drafts.
* **Key Action:** Generates AI role framework (`TEMP-FW-179788`), uploads internal vacancies spreadsheet.
* **Prohibited:** Cannot self-approve own proposals; cannot alter validated assessment scores directly.

### 4. Department Head (Domain Validator)
* **Account:** `head.dataanalytics@finedge.demo` / `demo1234`
* **Landing Screen:** `/manager` (Department Oversight) & `/roles`
* **What they see:** Department headcount (12 employees in Data & Analytics), skill distribution, market evolution trends (`/evolution`).
* **Key Action:** Reviews proposed role skills, validates technical rigor, approves for publication.
* **Prohibited:** Cannot approve administrative payroll or non-departmental role frameworks.

### 5. People Manager (Team Coach)
* **Account:** `manager.dataanalytics@finedge.demo` / `demo1234`
* **Landing Screen:** `/manager` (Team Matrix) & `/assessments`
* **What they see:** Team competency heatmap, direct report assessment results, overdue learning milestones.
* **Key Action:** Validates employee skill claims (`provenance='Manager assessed'`), tracks team development plans.
* **Prohibited:** Cannot validate claims for employees outside direct reporting line.

### 6. Employee (Growth Explorer)
* **Account:** `employee@finedge.demo` (Rahul Sharma `E001`) / `demo1234`
* **Landing Screen:** `/welcome` (Personalized Hub) & `/me` (My Skills)
* **What they see:** Verified SQL L4, Python L2, Excel L3; current role gaps; daily micro-learning tasks.
* **Key Action:** Completes adaptive MCQ assessment, views 9.1% readiness for BI Analyst and 33.3% for AML Analyst, applies to internal vacancy.
* **Strict Rule:** **NEVER enters the Fresher journey under any circumstance** (even with 0 skills or incomplete profiles). Completing tasks does not auto-inflate skill levels.

### 7. Fresher (Entry-Level Aspirant)
* **Account:** `fresher@finedge.demo` (Public Fresher Profile) / `demo1234`
* **Landing Screen:** `/welcome` (Fresher Launchpad)
* **What they see:** Entry-level baseline check (L1 Awareness, L2 Foundational), 90-day onboarding learning roadmap.
* **Key Action:** Completes foundational career self-check, receives recommended junior learning paths.
* **Isolation Guarantee:** Strictly isolated; enterprise employees can never access or be routed to this flow.

### 8. Expert Reviewer (Taxonomy Auditor)
* **Account:** `expert@finedge.demo` / `demo1234`
* **Landing Screen:** `/learning/validation` & `/proficiency`
* **What they see:** Documentary evidence submitted by employees, question bank calibration queues.
* **Key Action:** Evaluates external certifications and code repositories, certifies official competency level (`provenance='Validated'`).
* **Prohibited:** Cannot modify organizational department structures or user permissions.

### 9. Executive / Analyst (Strategic Leader)
* **Account:** `executive@finedge.demo` / `demo1234`
* **Landing Screen:** `/intelligence` (Workforce Intelligence) & `/planning` (Workforce Planning)
* **What they see:** Macro capability index, critical shortage deficits (Statistical Analysis 33 pts, Data Modelling 33 pts), 12-month headcount scenario models.
* **Key Action:** Analyzes build-vs-buy talent strategies, models upskilling velocity.
* **Strict Rule:** **Strictly Read-Only** (`POST` endpoints reject with HTTP 403 Forbidden).

---

## Verifiable Mathematical & Business Highlights

1. **Deterministic PRD Career Readiness:**
   - **Primary Aspiration (BI Analyst):**
     $$\text{Readiness} = \frac{1 \text{ satisfied}}{11 \text{ required}} \times 100 = \mathbf{9.1\%}$$
   - **Secondary Aspiration (AML Analyst):**
     $$\text{Readiness} = \frac{2 \text{ satisfied}}{6 \text{ required}} \times 100 = \mathbf{33.3\%}$$
2. **Non-Blocking Mobility Governance (CM-11):**
   - Even when a direct career path is undefined, the application displays a friendly guidance indicator while keeping role comparison and the **"Create 3-Stage Development Plan"** button fully operational.
3. **No Auto-Proficiency Inflation:**
   - Completing micro-learning activities logs study time and advances plan progress, but the validated skill level in PostgreSQL remains strictly untouched until evaluated through an objective assessment or formal reviewer validation. Gamification and streaks have been completely eliminated per stakeholder requirements.
4. **External ATS Integration Transparency:**
   - In accordance with enterprise standards, live external ATS synchronization (Workday, BambooHR, SuccessFactors) is transparently reported as **`NOT CONFIGURED` (`CONFIG_REQUIRED`)** until verified client production credentials are provided.
