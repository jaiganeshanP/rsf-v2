# Targeted Stakeholder Review Script & Demonstration Runbook

**Date:** 24 November 2026  
**Focus:** Strictly today's agreed functional changes, corrections, and new integrations  
**Duration:** ~15 Minutes  
**Test Users / Credentials:**
- Platform Admin: `superadmin@rsf.local` (or `admin@finedge.demo`)
- HR Admin: `hr@finedge.demo`
- Manager: `manager@finedge.demo`
- Employee: `employee@finedge.demo` (FinEdge C001) / `employee@medicore.demo` (MediCore C002)

---

## 1. Screen Simplification & Technical Scrubbing (Phase 2 & MC-09)

1. **Navigate to:** `http://localhost:3000/roles`
   - **Show:** Business role cards display department and role title cleanly.
   - **Point Out:** Raw database role IDs (`role_id`) have been removed from business cards.
2. **Navigate to:** `http://localhost:3000/frameworks/PX-R001`
   - **Show:** Pathway labels now clearly state `"Career Track: Individual Contributor"` and `"Experience Level: Experienced"`, eliminating duplicate labels.
   - **Point Out:** Internal Canonical IDs and Taxonomy IDs are hidden for standard business users, preserving clean business presentation while maintaining backend governance.
3. **Navigate to:** `http://localhost:3000/me/career` (as `employee@finedge.demo`)
   - **Show:** Current assigned role is excluded from the aspiration dropdown.
   - **Show:** When no aspiration is selected, displays clean explicit state: `"No Career Aspiration Selected"`. Zero hardcoded fallback percentages.

---

## 2. AI Role Framework Validation & Draft Persistence (Phase 3 & MC-04)

1. **Navigate to:** `http://localhost:3000/roles` (as `hr@finedge.demo`)
2. **Search:** `.NET Developer` or `Credit Risk Analyst` (newly expanded roles).
3. **Generate Draft Framework:**
   - **Show:** Generates comprehensive role-specific competencies (not restricted to 4–6 or 8–15 skills).
   - **Show:** Displays clear separation between **Mandatory** and **Preferred** skills.
   - **Show:** Skills follow calibrated Bloom proficiency levels (1–5).
4. **Draft Persistence:**
   - Click **Save Draft**.
   - **Show:** Saved with status `DRAFT_PENDING` / `DRAFT`.
   - **Point Out:** Not automatically published into the live catalog; requires Platform Admin governance review.

---

## 3. Unified Talent Matching (Phase 6, Phase 10 & MC-05)

1. **Scenario A (Employee to Vacancies):**
   - Navigate to `/manager` or `/org/gaps/E001/R001`.
   - Click the green button **"Match Internal Vacancies"**.
   - **Show:** Compares Employee E001 against all active vacancies. Displays match percentage, met skills, unassessed skills, proficiency gaps, and availability status.
2. **Scenario B (Vacancy to Employees):**
   - Navigate to `/mobility`.
   - On an active vacancy card (e.g., Python Developer), click **"Match Talent"**.
   - **Show:** Clearly categorizes candidates into:
     - `Available Candidate` (Bench / Unassigned)
     - `Potential Candidate` (Allocated to project)
     - `Applicant` (Formally applied)
     - `Confirmed Internal Movement` (HR approved)
   - **Point Out:** Competency matching is clearly distinguished from availability.

---

## 4. Workforce Planning → Create IJP → Platform Admin Approval Flow (Phase 7, 8, 9 & MC-01, MC-11)

1. **Navigate to:** `http://localhost:3000/planning` (as `hr@finedge.demo`)
2. **Inspect Workforce Demand Table:**
   - Show columns: `Current Headcount`, `Planned Headcount`, `Net Headcount Needed`, `Feasible Internal Matches`, `Unfulfilled Workforce Demand`.
   - **Point Out (Mandatory Correction 1):** The "Create IJP" button is active because `Unfulfilled Workforce Demand > 0`, even when external hiring requirements are 0!
   - On a role with zero demand, show that "Create IJP" is disabled with an informative tooltip.
3. **Create Requisition:**
   - Click **Create IJP** on `Python Developer`.
   - Prepopulates role, department, and plan. Enter Headcount (`2`) and Justification (`"Urgent expansion for payments microservice"`).
   - Click **Submit Requisition**.
4. **Platform Admin Review & Approval:**
   - Sign in as Platform Admin (`superadmin@rsf.local` or switch role).
   - Scroll to **Pending Requisition Approvals** at the bottom of `/planning`.
   - Review requisition details and click **Approve & Publish**.
   - **Point Out:** In-app notification is immediately generated and stored in PostgreSQL for affected employees.

---

## 5. Employee Vacancy Exploration & Verified Learning Redirection (MC-06, MC-11)

1. **Navigate to:** `http://localhost:3000/mobility` (as `employee@finedge.demo`)
2. **Explore Vacancy:**
   - Click **"Explore Framework"** on the newly published IJP.
   - **Show:** Side-by-side gap analysis between the employee's skills and the vacancy requirements.
   - **Show (Mandatory Correction 6):** Any identified skill gap contains an authentic link (e.g. Official Python Docs, PostgreSQL Manual, AWS Skill Builder). Zero fabricated URLs.
3. **Apply:**
   - Click **"Apply for Position"**.
   - Application is submitted.
4. **HR Candidate Review & Selection:**
   - Switch back to `hr@finedge.demo` on `/mobility`.
   - Click **"Applicants"** on the vacancy card.
   - View the applicant's match score and verified skills.
   - Select **"Selected"** with HR feedback note.
   - Position is fulfilled.

---

## 6. Multi-Tenant Isolation & Ingestion Pipeline Readiness (MC-12, MC-13)

1. **Tenant Isolation:**
   - Switch to MediCore employee (`employee@medicore.demo`).
   - Open `/mobility`. Show that zero FinEdge vacancies are visible (100% tenant isolation).
   - Open `/me/career`. Show that "Retry Connection" is completely resolved.
2. **Job Dataset Readiness:**
   - Explain that PostgreSQL currently holds 176,389 job postings and 202,910 skills.
   - The upcoming 200,000 dataset is confirmed **not yet received** and pipeline batching is pre-tested and ready for immediate ingestion upon receipt.
