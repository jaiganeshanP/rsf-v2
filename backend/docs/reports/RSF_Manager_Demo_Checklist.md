# ROLE SKILL FRAMEWORK (RSF) — MANAGER DEMO CHECKLIST & SCRIPT

**Document Version:** 1.0.0  
**Target:** Engineering Manager & Executive Demonstration  
**Host Application:** `http://localhost:3000`  
**API Documentation:** `http://localhost:8000/docs`  
**Database:** PostgreSQL (`roleskillmap`)  

---

## 1. Demo Preparation (1 Minute Setup)

Ensure both frontend and backend processes are running:
```bash
# Verify Backend API
curl -s http://127.0.0.1:8000/health
# Expected: {"status":"ok","service":"Role Skill Framework API",...}

# Verify Frontend Next.js Web App
curl -s -I http://localhost:3000
# Expected: HTTP/1.1 200 OK
```

Demo Credentials:
- **Platform Admin:** `platform@rsf.local` / `demo-password-123`
- **FinEdge HR Admin:** `hr.finedge@rsf.local` / `demo-password-123`
- **FinEdge Manager:** `mgr.finedge@rsf.local` / `demo-password-123`
- **FinEdge Employee:** `emp.finedge@rsf.local` / `demo-password-123`
- **MediCore HR Admin:** `hr.medicore@rsf.local` / `demo-password-123`
- **CloudNova HR Admin:** `hr.cloudnova@rsf.local` / `demo-password-123`

---

## 2. Live Demo Script (Step-by-Step)

### Scene 1: Smart Role Abbreviation & Seniority Recognition
1. Open browser at `http://localhost:3000/`.
2. In the "Job Role" search input, type **`SR Python Dev`**.
3. **Show:** Seniority pill automatically identifies `Senior` (Rank 4). Search suggestions show `Senior Python Developer`.
4. Clear input and type **`PM`**.
5. **Show:** System displays ambiguity resolution prompt offering:
   - *Project Manager*
   - *Product Manager*
   - *Program Manager*
6. Clear input and type **`CFO`**.
7. **Show:** Resolves immediately to `Chief Financial Officer` (Executive, Finance & Accounting).

### Scene 2: Canonical Role Framework & Proficiency Hover Tooltips
1. Sign in as FinEdge HR (`hr.finedge@rsf.local`).
2. Navigate to **Organisation -> Roles -> Financial Data Analyst (R001)**.
3. **Show:** Exactly 12 active canonical skills rendered.
4. Hover over the **`Advanced (L4)`** badge next to **`SQL`**.
5. **Show:** Interactive developer hover card displays the approved skill descriptor:
   - *"Query and manipulate structured data in relational databases."*
   - Specific Level 4 competency descriptor (complex joins, subqueries, execution plan optimization).
   - Verify no black browser native tooltip interferes.
6. Click **"Export CSV"**.
7. **Show:** Downloaded CSV begins with `Pixel ID`, lists 12 active skills, and excludes archived `LIBOR Rate Reporting`.

### Scene 3: Employee Skill Diagnostics & Honest Gaps
1. Sign out and sign in as Employee **Rahul Sharma** (`emp.finedge@rsf.local`).
2. Navigate to **Learning -> Assessments**.
3. **Show:** Assigned certifications and diagnostics displayed with attempt limits and highest scores.
4. Open **Career Mobility -> Gap Analysis** against Target Role `R001`.
5. **Show:**
   - `Microsoft Excel (L3)` is marked **`MET`** (validated L3 >= required L3).
   - `SQL (L4)` shows **`GAP: 2 level(s)`** (validated L2 vs required L4).
   - `Power BI`, `Statistical Analysis`, and `Data Modelling` show **`NOT ASSESSED (—)`** (proves unassessed skills are never assumed L0).

### Scene 4: Multi-Tenant Security & Tenant Denial
1. Open a new incognito window or sign in as FinEdge HR (`hr.finedge@rsf.local`).
2. In the address bar, attempt to navigate directly to MediCore Role `R013`: `http://localhost:3000/org/roles/R013`.
3. **Show:** Immediate access denial:
   - *"Access denied: Role belongs to a different organisation"*
   - MediCore clinical competencies are never leaked across company boundaries.

### Scene 5: Platform Admin Seed Reconciliation & Database Health
1. Sign in as Platform Admin (`platform@rsf.local`).
2. Navigate to `/admin`.
3. **Show:** Official seed reconciliation metrics:
   - Total Mappings: `278`
   - Active Mappings: `268`
   - Archived Mappings: `10`
   - Active Trend Breakdown: `Current: 217, Emerging: 32, Declining: 19`
   - Duplicate Pixel IDs: `0`
4. Navigate to `/admin/health`.
5. **Show:** Database Engine: PostgreSQL, Latency: sub-10ms, Alembic Revision: head (`0021_canonical_role_references`), CRUD matrix: all green.

---

## 3. Manager Q&A Quick Reference

- **Q: Why was the project previously reported at 57%?**  
  *A: The core services existed, but unindexed market queries timed out, unmigrated check constraints blocked signups, and abbreviations lacked DB persistence. With the P0 fixes and migrations 0018–0021, the entire workflow is now 100% verified.*
- **Q: Does task completion increase skill proficiency?**  
  *A: No. Tasks maintain learning streaks and roadmaps only. Validated proficiency increases require formal assessment auto-grading or authorized manager validation.*
- **Q: Was any seed data or Pixel ID lost?**  
  *A: Zero data was lost. All 278 Pixel IDs and 36 official roles match the reference Excel workbook with 100% fidelity.*

