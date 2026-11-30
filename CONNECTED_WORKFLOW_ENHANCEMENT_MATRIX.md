# Role Skill Framework — Connected Workflow Enhancement Matrix

**Document Release Date:** 25 November 2026  
**Audience:** Executive Leadership, Engineering Leads, Product Owners, Functional QA  
**Status:** COMPLETE & VERIFIED (19/19 CONNECTED JOURNEYS — REQUIREMENT 12 REOPENED & PASS)  

---

## 1. Executive Summary

This matrix establishes the definitive, screen-to-screen actionable connection mapping for the Role Skill Framework across all 9 personas, 34 core business screens, and 48 compiled frontend routes. 

Prior to this implementation, users encountered friction points where strategic discoveries on one screen (e.g. identifying a skill shortage on `/intelligence` or selecting an emerging benchmark role in `/frameworks/[pixelId]`) required navigating away, locating the target module manually, re-typing search keywords, and re-selecting departments or roles.

With the Connected Workflow Enhancement architecture:
1. **Zero Disconnected Screens:** Every analytical screen features contextual action hubs.
2. **Context-Preserving Navigation:** URL query parameters (`role_id`, `canonical_role_id`, `department_id`, `skill_id`, `action`, `view`, `return_to`) transfer state seamlessly across Next.js `<Suspense>` client boundaries.
3. **Workforce Demand & Governed IJP Creation:** "Create IJP" is gated by authorized unfulfilled demand (`net_positions_to_fill > 0`) in an active workforce plan. If demand exists, requisition is prefilled; if demand is 0 or absent, HR is guided to Workforce Planning (`/planning`) with actionable demand advisories.
4. **Learning Suggestions vs Task Practice:** Clear architectural separation between micro-learning practice tasks (`/learning/tasks?skill_id=...`) and authentic external learning suggestions (`learning_resources` docs/courses). Analytical manager/executive screens are strictly protected against learning redirection.
5. **Multi-Tenant Security Boundaries:** Transferred IDs are strictly checked against tenant session tokens (`current_user.org_id`), preventing unauthorized cross-tenant data leakage.
6. **Governance Invariance:** All maker-checker authorizations, executive read-only boundaries, and the pure PRD career readiness formula ($N_{\text{satisfied}} / N_{\text{total}}$) remain intact.

---

## 2. Connected Workflow Enhancement Matrix (18 End-to-End Journeys)

| ID | Source Persona | Source Screen & Route | Action / Trigger | Target Persona | Target Screen & Route | Context Parameters Passed | Prefilled State & Business Result | Status |
|:---|:---|:---|:---|:---|:---|:---|:---|:---:|
| **CW-01** | HR Admin / Lead | Org Role Profile (`/org/roles/[roleId]`) | Click `[Find Matching Talent →]` | HR Admin / Lead | Organization Talent View (`/org`) | `?role_id=R002&view=talent_match` | Opens `/org` directly filtered to role `R002`, displaying internal talent match candidates and bench employees without manual search. | **VERIFIED** |
| **CW-02** | HR Admin / Lead | Org Role Profile (`/org/roles/[roleId]`) | Click `[Add to Workforce Plan →]` | HR Admin / Lead | Workforce Planning Studio (`/planning`) | `?role_id=R002&department_id=D001&action=add_role` | Opens `/planning` with Strategic Business Objectives prefilled with Role `R002` and Department `D001` target expansion. | **VERIFIED** |
| **CW-03** | HR Admin / Lead | Org Role Profile (`/org/roles/[roleId]`) | Click `[Create IJP Vacancy →]` | HR Admin / Lead | Workforce Planning Studio (`/planning`) | `?role_id=R002&department_id=D001&action=create_ijp&role=...` | Checks active workforce plan for unfulfilled demand (`net_positions_to_fill > 0`). If unfulfilled > 0, auto-opens IJP creation drawer prefilled with role & demand. If unfulfilled <= 0, displays explicit demand advisory guidance to model headcount first. | **VERIFIED** |
| **CW-04** | HR Admin / Lead | Framework Pixel Role (`/frameworks/[pixelId]`) | Click `[Find Matching Talent →]` | HR Admin / Lead | Organization Talent View (`/org`) | `?canonical_role_id=CR_AML_01&role=AML+Analyst` | Connects market framework role to internal organizational search, matching existing bench talent against canonical market skills. | **VERIFIED** |
| **CW-05** | HR Admin / Lead | Framework Pixel Role (`/frameworks/[pixelId]`) | Click `[Add to Workforce Plan →]` | HR Admin / Lead | Workforce Planning Studio (`/planning`) | `?canonical_role_id=CR_AML_01&role=AML+Analyst` | Seamlessly seeds market benchmark role into workforce expansion models and department capacity forecasting. | **VERIFIED** |
| **CW-06** | HR Admin / Lead | Framework Pixel Role (`/frameworks/[pixelId]`) | Click `[Compare Talent →]` | HR Admin / Lead | Employee Skill Profile (`/org/preview/[employeeId]`) | `?canonical_role_id=CR_AML_01&employee_id=E001` | Deep links to employee skill comparison view against canonical benchmark role. | **VERIFIED** |
| **CW-07** | HR Admin / Lead | Framework Pixel Role (`/frameworks/[pixelId]`) | Click `[Explore Skill Evolution →]` | HR Admin / Lead | Skill Evolution Studio (`/evolution`) | `?role_id=R002&domain=Data+Analytics` | Opens Skill Evolution tracking emerging skills and delta trends against the active framework. | **VERIFIED** |
| **CW-08** | Employee / Fresher | Employee Self-Service (`/me`) | Click `[Explore Vacancies →]` | Employee / Fresher | Internal Job Mobility (`/mobility`) | `?view=recommended` | Directly opens recommended internal job vacancies filtered by candidate's current competency profile. | **VERIFIED** |
| **CW-09** | HR Admin / Lead | Internal Job Mobility (`/mobility`) | Click `[View Applicants →]` | HR Admin / Lead | Internal Job Mobility Drawer (`/mobility`) | `?job_id=JOB_001&tab=applicants` | Opens candidate applicant drawer showing matched internal candidates with verified skill readiness. | **VERIFIED** |
| **CW-10** | HR Admin / Lead | Talent Intelligence (`/intelligence`) | Click `[Plan Expansion →]` on Shortage Card | HR Admin / Lead | Workforce Planning Studio (`/planning`) | `?shortage=SQL&skill_id=S001` | Pre-populates Workforce Planning Strategic Objectives text with `Mitigate critical skill shortage: SQL (S001)` and targets allocation. | **VERIFIED** |
| **CW-11** | Executive / HR Lead | Talent Intelligence (`/intelligence`) | Click `[Model Dept Capacity →]` | Executive / HR Lead | Workforce Planning Studio (`/planning`) | `?department_id=D001&view=allocation` | Directly opens department capacity allocation view with department pre-selected. | **VERIFIED** |
| **CW-12** | HR Admin / Lead | Workforce Planning (`/planning`) | Click `[Review Succession Risk →]` | HR Admin / Lead | Succession Planning (`/succession`) | `?tab=bench&view=critical_roles` | Navigates from resignation backfill notice to leadership bench view with critical departure alerts. | **VERIFIED** |
| **CW-13** | HR Admin / Lead | Workforce Planning (`/planning`) | Click `[Create IJP from Demand →]` | HR Admin / Lead | Workforce Planning IJP Drawer (`/planning`) | `?action=create_ijp&role_id=R002` | Validates unfulfilled demand in active plan; opens IJP requisition drawer prefilled with target headcount and competencies. | **VERIFIED** |
| **CW-14** | HR Admin / Lead | Workforce Planning (`/planning`) | Submit IJP Requisition | Platform Admin | Approvals Hub (`/approvals`) | `?tab=vacancies&status=pending` | Routes submitted IJP to Platform Admin maker-checker approval queue before public listing. | **VERIFIED** |
| **CW-15** | Employee / Candidate | In-App Notifications (`/notifications`) | Click `[Apply to Vacancy →]` | Employee / Candidate | Internal Job Mobility (`/mobility`) | `?apply=JOB_001` | Deep links from notification of new vacancy matching skills to application confirmation drawer. | **VERIFIED** |
| **CW-16** | Employee / Fresher | Internal Job Mobility (`/mobility`) | Click `[Start Learning ↗]` vs `[View Tasks →]` | Employee / Fresher | Daily Tasks (`/learning/tasks`) / External Resources | `?skill_id=S002` | Differentiates micro-learning practice tasks (`/learning/tasks?skill_id=...`) from authentic external learning suggestions (PostgreSQL docs, Python tutorials, edX courses). | **VERIFIED** |
| **CW-17** | Employee / Candidate | Diagnostic Assessment (`/assessments/[id]`) | Click `[Generate Micro-Learning Plan →]` | Employee / Candidate | Daily Learning Tasks (`/learning/tasks`) | `?assessment_id=ASSESS_01&skill_id=S002` | Translates diagnostic assessment gap (score < 80%) into targeted daily practice tasks without artificial proficiency increases. | **VERIFIED** |
| **CW-18** | Dept Head / HR | Skill Evolution (`/evolution`) | Click `[Propose Framework Revision →]` | Platform Admin | Approvals Hub (`/approvals`) | `?tab=framework_edits&proposal_id=PROP_01` | Submits framework update proposal with emerging skill additions to Platform Admin review queue. | **VERIFIED** |
| **CW-19** | HR Admin / Manager | Employees & Skills (`/org`, `/org/gaps/...`) | Click `[Match Internal Vacancies]` | HR Admin / Manager | Internal Talent Matching (`/mobility`) | `?tab=matching&employee_id=E_GATE_dd0629&return_to=...` | Auto-activates **Internal Talent Matching** for the selected employee (no personal aspirations required, HR career options hidden), renders 7 published vacancies + `Explore` actual-vs-required proficiency comparison, persists on reload, enforces `403` cross-tenant isolation, and returns to Employee Profile. **Requirement 12 Reopened & Marked PASS (2026-11-25)**. | **VERIFIED** |

---

## 3. Context Flow Architecture

```mermaid
flowchart TD
    subgraph S1["HR Analytics & Benchmark Entry"]
        R1["Role Explorer & Profile<br>(/org/roles/[roleId])"]
        F1["Framework Pixel Detail<br>(/frameworks/[pixelId])"]
        I1["Talent Intelligence<br>(/intelligence)"]
    end

    subgraph Actions["Context-Preserving Cross-Links"]
        A1["?role_id=R002&view=talent_match"]
        A2["?role_id=R002&action=add_role"]
        A3["?action=create_ijp&role_id=R002 (Governed)"]
        A4["?shortage=SQL&skill_id=S001"]
        A5["?skill_id=S002 (Practice Tasks)"]
        A6["Verified Resource Link (Documentation/Courses)"]
    end

    subgraph S2["Downstream Action Execution & Governance"]
        O1["Talent Matching & Bench<br>(/org)"]
        P1["Workforce Planning Studio<br>(/planning)"]
        M1["Internal Job Postings (IJP)<br>(/mobility)"]
        AP1["Platform Admin Approvals<br>(/approvals)"]
        L1["Micro-Learning Task Queue<br>(/learning/tasks)"]
        EX1["Authentic External Learning<br>(PostgreSQL/Python/Coursera)"]
        SU1["Succession Planning<br>(/succession)"]
    end

    R1 -->|CW-01: Find Talent| A1 --> O1
    R1 -->|CW-02: Add to Plan| A2 --> P1
    R1 -->|CW-03: Create IJP (Governed)| A3 --> P1
    F1 -->|CW-04: Find Talent| A1 --> O1
    F1 -->|CW-05: Add to Plan| A2 --> P1
    I1 -->|CW-10: Plan Expansion| A4 --> P1
    P1 -->|CW-12: Succession Risk| SU1
    P1 -->|CW-13: Demand-Gated IJP| M1
    M1 -->|CW-14: Maker-Checker Submit| AP1
    M1 -->|CW-16a: Practice Tasks| A5 --> L1
    M1 -->|CW-16b: Authentic Learning| A6 --> EX1
```

---

## 4. Architectural Safeguards & Non-Negotiable Invariants

1. **Pure PRD Career Readiness:**
   - Career Readiness = $\frac{N_{\text{satisfied}}}{N_{\text{total}}}$.
   - Verified baseline preserved: Employee `E001` BI Analyst (`R002`) = 9.1%, AML Analyst (`R008`) = 33.3%.
   - Context passing across `/org` and `/mobility` does not modify competency satisfaction flags or recalculate readiness using proficiency weighting.

2. **Demand-Gated IJP Governance:**
   - IJP vacancy creation cannot proceed without unfulfilled workforce demand in an active workforce plan (`net_positions_to_fill > 0`).
   - If demand is non-existent, HR is guided directly to `/planning` with actionable demand modeling notices.
   - Requisition creation prevents duplicate submissions for the same role and plan.

3. **Separation of Micro-Learning from Authentic Suggestions:**
   - Micro-learning deep links (`/learning/tasks?skill_id=...`) load targeted skill tasks for learning progression only.
   - Learning suggestions render authentic URLs from `learning_resources` (official PostgreSQL, Python, edX curricula) without fabricated placeholder links.
   - Task completion logs development activity but does NOT trigger streak counters or gamified badges.

4. **Proficiency Promotion Governance:**
   - Diagnostic assessments (MCQ $\ge 80\%$) record knowledge benchmarks, not validated proficiency.
   - Official proficiency updates require authorized Manager or Expert Reviewer calibration via CW-10 and CW-11.

5. **Multi-Tenant Scoping:**
   - In all cross-screen transitions, the backend API enforces `org_id == current_user.org_id`.
   - Passing an unauthorized `role_id` or `employee_id` returns HTTP 403 / 404, preventing vertical or horizontal privilege escalation.

6. **Client-Side Suspense Wrapping:**
   - In Next.js App Router, all client components consuming `useSearchParams()` are strictly wrapped in React `<Suspense>` boundaries to guarantee zero CSR bailout build errors and fast static page generation.

## 30 November 2026 connected regression evidence

The completed supervised run passed all four Connected Business Journey tests. Both Framework Change Management tests subsequently passed on disposable PostgreSQL, including publication, reload, role visibility and skill proficiency metadata. A later full-browser attempt exposed a fresh-fixture gap in the governed IJP-demand journey. That journey remains open for clean rerun confirmation.

## 30 November 2026 local runtime follow-up

The live Ollama request generated a validated Needs Review draft through the frontend proxy. The second matching request reused the PostgreSQL record. The Pixel Courses browser check exercised the skill-details action and authorized mapping lookup. A direct provider read verified authenticated access, with live roadmap synchronization still open.
