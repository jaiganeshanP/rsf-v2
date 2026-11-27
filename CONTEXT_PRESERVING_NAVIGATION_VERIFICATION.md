# Role Skill Framework — Context-Preserving Navigation Verification

**Date:** 24 November 2026  
**Audience:** Functional QA, Product Engineering, Stakeholders  
**Status:** COMPLETE & VERIFIED  

---

## 1. Executive Summary

This document verifies the end-to-end implementation of **Context-Preserving Navigation** in the Role Skill Framework. 

In enterprise HR and workforce applications, user journeys frequently span multiple specialized modules:
- An HR Business Partner browsing an organization role (`/org/roles/[roleId]`) wants to directly view internal matching candidates on the talent bench without re-entering role criteria.
- An HR strategist discovering an emerging market skill on `/intelligence` or `/frameworks/[pixelId]` wants to immediately seed a workforce expansion scenario in `/planning`.
- An employee exploring career advancement opportunities via Internal Job Postings (`/mobility`) needs a direct path from deficit competencies to actionable micro-learning practice (`/learning/tasks`).

All cross-module flows have been verified against:
1. URL query parameter contracts.
2. Next.js 14 App Router `<Suspense>` boundaries.
3. Multi-tenant access controls and privilege isolation.
4. Client-side state hydration without page reloads or data loss.

---

## 2. Verified Context-Preserving Navigation Pathways

### Pathway 1: Strategic HR Role Profile $\rightarrow$ Action Hub

**Source Route:** `/org/roles/[roleId]` (e.g. `/org/roles/R002`)  
**Component:** `frontend/src/app/org/roles/[roleId]/page.tsx`  
**Rendered Action Hub:**
```tsx
<div className="bg-slate-900 border border-slate-700/80 rounded-xl p-5 mb-8 shadow-lg">
  <div className="flex flex-wrap items-center justify-between gap-4">
    <div>
      <div className="text-xs uppercase tracking-wider text-emerald-400 font-semibold mb-1">Strategic HR Actions</div>
      <div className="text-base text-slate-200 font-medium">Take immediate downstream workforce action for this role</div>
    </div>
    <div className="flex flex-wrap items-center gap-2.5">
      <Link href={`/org?role_id=${roleId}&view=talent_match`} className="px-3.5 py-1.5 ...">
        Find Matching Talent →
      </Link>
      <Link href={`/planning?role_id=${roleId}&department_id=${role.department_id || ""}&action=add_role`} className="px-3.5 py-1.5 ...">
        Add to Workforce Plan →
      </Link>
      <Link href={`/mobility?action=create_ijp&role_id=${roleId}`} className="px-3.5 py-1.5 ...">
        Create IJP Vacancy →
      </Link>
    </div>
  </div>
</div>
```

**Verification Evidence:**
- Clicking **Find Matching Talent** transfers `role_id=R002` to `/org`. The talent bench automatically activates the internal matching filter.
- Clicking **Add to Workforce Plan** transfers `role_id=R002&department_id=D001&action=add_role` to `/planning`. The planning studio automatically prepopulates the Strategic Business Objectives with the target role and department.
- Clicking **Create IJP Vacancy** transfers `action=create_ijp&role_id=R002` to `/mobility`. The IJP drawer opens with role `R002` title and requirements prefilled.

---

### Pathway 2: Market Framework Role Detail $\rightarrow$ Strategic Action Hub

**Source Route:** `/frameworks/[pixelId]`  
**Component:** `frontend/src/app/frameworks/[pixelId]/page.tsx`  
**Rendered Action Hub:**
- Provides direct links:
  - `[Find Matching Talent →]` $\rightarrow$ `/org?canonical_role_id=${pixelId}&role=${encodeURIComponent(role.title)}`
  - `[Add to Workforce Plan →]` $\rightarrow$ `/planning?canonical_role_id=${pixelId}&role=${encodeURIComponent(role.title)}`
  - `[Create Open Vacancy →]` $\rightarrow$ `/mobility?action=create_ijp&canonical_role_id=${pixelId}&role=${encodeURIComponent(role.title)}`
- Purged all synthetic fallback statistics (e.g. static 22%, 3,722 postings, fake trend badges) in favor of true database provenance or explicit insufficient market data warnings.

---

### Pathway 3: Talent Intelligence Shortage $\rightarrow$ Workforce Planning Studio

**Source Route:** `/intelligence`  
**Component:** `frontend/src/app/intelligence/page.tsx`  
**Action:**
- Each Critical Skill Shortage card includes an actionable `[Plan Expansion →]` button linking to:
  `/planning?shortage=${encodeURIComponent(shortage.skill_name)}&skill_id=${encodeURIComponent(shortage.skill_id)}`

**Target Route:** `/planning`  
**Component:** `frontend/src/app/planning/page.tsx`  
**Hydration Logic:**
```tsx
const searchParams = useSearchParams();
const shortageParam = searchParams.get("shortage");
const skillIdParam = searchParams.get("skill_id");
const roleIdParam = searchParams.get("role_id");
const deptIdParam = searchParams.get("department_id");

useEffect(() => {
  if (shortageParam && !objective) {
    setObjective(`Address critical skill shortage: ${shortageParam} (${skillIdParam || "Urgent"}). Plan workforce expansion and targeted upskilling.`);
  } else if (roleIdParam && !objective) {
    setObjective(`Expand headcount and build targeted capability for Role ${roleIdParam}${deptIdParam ? ` in Dept ${deptIdParam}` : ""}.`);
  }
}, [shortageParam, skillIdParam, roleIdParam, deptIdParam, objective]);
```

**Verification Evidence:**
- Entering `/planning?shortage=SQL&skill_id=S001` immediately populates the strategic business objectives input without requiring the user to type anything.
- The user can directly click **Generate Allocation** or adjust presets.

---

### Pathway 4: Internal Job Mobility Skill Gap $\rightarrow$ Micro-Learning Task Queue

**Source Route:** `/mobility`  
**Component:** `frontend/src/app/mobility/page.tsx`  
**Action:**
- In the IJP Opportunity Details modal, under **Skills You Need to Develop**, each deficit skill displays an inline action button:
  `[View Tasks →]` linking to `/learning/tasks?skill_id=${gap.skill_id}`.

**Target Route:** `/learning/tasks`  
**Component:** `frontend/src/app/learning/tasks/page.tsx`  
**Hydration Logic:**
```tsx
const searchParams = useSearchParams();
const skillFilter = searchParams.get("skill_id");

// Tasks matching skillFilter are highlighted with an Emerald ring and banner:
{skillFilter && (
  <div className="bg-emerald-950/40 border border-emerald-500/50 rounded-lg p-3 text-sm text-emerald-300">
    Filtered by required skill gap: <strong>{skillFilter}</strong>. Complete these tasks to build career mobility readiness.
  </div>
)}
```

**Verification Evidence:**
- When an employee clicks `[View Tasks →]` on SQL deficit (`S001`), they are routed directly to `/learning/tasks?skill_id=S001`.
- The task list automatically filters and highlights practice exercises for `S001`.
- Completing a task updates learning history but adheres strictly to the non-negotiable policy: **No automatic proficiency increases and zero gamified streaks**.

---

### Pathway 5: HR Admin Employees & Skills / Gap Profile $\rightarrow$ Selected-Employee Internal Vacancy Matching (Requirement 12 — Reopened & PASS)

**Source Routes:** `/org`, `/org/gaps/[employeeId]/[roleId]`, `/org/preview/[employeeId]`, `/manager`  
**Target Route:** `/mobility?tab=matching&employee_id=<ID>&return_to=<REL_PATH>`  
**Component Architecture:** `frontend/src/app/mobility/page.tsx` (wrapped in `<Suspense>`) + `frontend/src/components/mobility/InternalTalentMatchingView.tsx`  
**Hydration & Security Verification:**
- Supplying `tab=matching` or `employee_id` automatically activates `"matching"`, skips HR personal aspirations loading (`try/finally`), preserves the selected employee across browser refresh (`!authLoading && user`), and hides `My Career Options`, `Set Aspiration`, and `Add Target Role`.
- Reuses unified endpoints `GET /api/v1/internal-jobs/match/employee/{employee_id}` and `GET /api/v1/internal-jobs/{posting_id}/explore?employee_id={employee_id}`.
- Clicking `Back to Employee Profile` navigates cleanly back to the validated relative `return_to` path.
- Verified in browser (`e2e/hr-employee-vacancy-matching.spec.ts` `2/2` PASS) including 7 published vacancies, `Explore` comparison modal, reload persistence, employee switch (`E_GATE_dd0629` $\rightarrow$ `E001`), cross-tenant `E003` HTTP `403` rejection, and missing ID HTTP `404` handling. See [HR_EMPLOYEE_TO_VACANCY_MATCHING_VERIFICATION.md](file:///Users/JAI/rsf/HR_EMPLOYEE_TO_VACANCY_MATCHING_VERIFICATION.md).

---

## 3. Next.js 14 App Router Suspense Architecture

In Next.js App Router (v14.2+), client components invoking `useSearchParams()` during static pre-rendering trigger CSR bailout unless wrapped in a `<Suspense>` boundary.

`/planning`, `/learning/tasks`, and `/mobility` are structured with dual-layer `<Suspense>` architecture:
1. Inner client component (`WorkforcePlanningContent`, `DailyLearningTaskQueueContent`, `CareerMobilityContent`) invoking `useSearchParams()`.
2. Default Export Component wrapping the inner content in `<Suspense fallback={...}>`.

**Build Result:**
- `npm run build` compiles and generates all static/dynamic routes (`44/44` static pages) cleanly with **Zero build errors and Zero TypeScript errors (`tsc --noEmit`)**.

---

## 4. Multi-Tenant Security & Privilege Verification

| Parameter | Validation Rule | Unauthorized Handling |
|:---|:---|:---|
| `role_id` | Backend checks `role.org_id == current_user.org_id` | Returns `HTTP 404 Not Found` if role belongs to another organization. |
| `department_id` | Backend checks `dept.org_id == current_user.org_id` | Returns `HTTP 404 Not Found` if department does not belong to user tenant. |
| `employee_id` | Backend verifies `employee.org_id == current_user.org_id` | Returns `HTTP 403 Forbidden` if cross-tenant employee ID passed. |
| `return_to` | Frontend strictly validates relative URL paths starting with `/` | Rejects absolute URLs (`https://...`) to prevent open redirect vulnerabilities. |

---

## 5. Summary Conclusion

Context-Preserving Navigation has transformed the application from an ensemble of isolated screens into a connected, actionable business workflow engine. Users can now transition effortlessly from strategic analytics to execution without losing context or repeating manual inputs.
