# RSF Full Application Audit: UX, Performance, Accuracy, and Role-Based Visibility

**Date:** 2026-11-20  
**Baseline Git Commit:** `f4585ec`  
**Test Suite Baseline:** 457 passed, 2 skipped, 0 failed  
**Frontend Compilation Baseline:** 29/29 routes compiled successfully  

---

## 1. Inventory of Existing Screens and Purpose

| Route / Screen | File Path | Intended Purpose | Primary Persona | Observed Issues / Redundancies | Classification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `/` | `src/app/page.tsx` | Role search, canonical resolution, framework generation | All (Public / Authenticated) | Search → Select does not automatically view framework; requires scrolling down to a second Generate button. Three un-debounced queries fire on every keystroke. | **VERIFIED ISSUE** |
| `/frameworks/[pixelId]` | `src/app/frameworks/[pixelId]/page.tsx` | Framework view with skills, proficiency descriptions, market evidence, diff | All | Tab switching is cached, but lacks direct edit confirmation boundaries for employees vs managers. | **POTENTIAL ISSUE** |
| `/me` | `src/app/me/page.tsx` | Employee growth dashboard with KPI cards, skill matrix, next recommended action | Employee | Rich information, but can be prioritized into a focused view of current role, gaps, upcoming tasks, overdue tasks, and pending approvals. | **POTENTIAL ISSUE** |
| `/me/skills/journey` | `src/app/me/skills/journey/page.tsx` | Chronological immutable skill progression timeline | Employee | Cleanly implemented, but should be unified seamlessly within the "My Skills" workspace. | **POTENTIAL ISSUE** |
| `/me/learning` | `src/app/me/learning/page.tsx` | Learning workspace with task submission and overdue engine | Employee | Overlaps with `/learning/tasks`; needs to be the authoritative learning hub. | **VERIFIED ISSUE** |
| `/me/skills/changes` | `src/app/me/skills/changes/page.tsx` | Framework change intelligence & role expectation diffs | Employee | Should be surfaced contextually on the Employee dashboard rather than forcing navigation to a standalone page. | **VERIFIED ISSUE** |
| `/mobility` | `src/app/mobility/page.tsx` | Career Mobility Hub, target roles, readiness, comparator | Employee / HR | Requires manual "Run Comparison" instead of auto-loading readiness upon target selection. Mixes HR governance queue with employee options. | **VERIFIED ISSUE** |
| `/manager` | `src/app/manager/page.tsx` | Manager team oversight, assessment validations, claim reviews | Manager | N+1 queries on `getCareerReadiness` for all direct reports. Lacks manager learning task progress and project proficiency queue. | **VERIFIED ISSUE** |
| `/admin` | `src/app/admin/page.tsx` | Framework approvals, KB health, super admin governance | Admin | Displays demo login switcher buttons. Needs clear separation of system health and tenant configuration. | **VERIFIED ISSUE** |
| `/intelligence` | `src/app/intelligence/page.tsx` | Workforce skill analytics and distribution | HR / Leadership | Appropriate for HR, but was visible to managers without HR permissions. | **VERIFIED ISSUE** |
| `/org` | `src/app/org/page.tsx` | Organization roles, departments, employee rosters | HR / Admin | High volume of data; needs scoped tenant filtering. | **NOT VERIFIED** |
| `/skills` | `src/app/skills/page.tsx` | Skill library, canonical taxonomy, ad-hoc submissions | HR / Admin | Working cleanly. | **NOT VERIFIED** |
| `/sources` | `src/app/sources/page.tsx` | Market evidence collection sources and job ingestion | HR / Admin | Working cleanly. | **NOT VERIFIED** |
| `/data-management`| `src/app/data-management/page.tsx`| Staging, workbook imports, and canonical sync | Admin | Working cleanly. | **NOT VERIFIED** |
| `/learning/tasks` | `src/app/learning/tasks/page.tsx` | Legacy daily learning task checklist | Employee | Duplicative with `/me/learning`. | **VERIFIED ISSUE** |
| `/learning/streaks`| `src/app/learning/streaks/page.tsx`| Gamified learning streaks and badges | Employee | Useful submodule; should be linked contextually from `/me/learning`. | **POTENTIAL ISSUE** |
| `/learning/validation`| `src/app/learning/validation/page.tsx`| CV parsing and skill evidence submission | Employee / HR | Should serve as the centralized "My Requests" workspace for employees. | **POTENTIAL ISSUE** |

---

## 2. Verified Redundant Clicks & Navigation Issues

### 2.1 Role Search User Journey
- **Current Flow:** User types role in search box &rarr; Suggestions & canonical match appear &rarr; User clicks "Confirm [Role]" &rarr; Form state updates (scroll remains in place) &rarr; User scrolls down &rarr; User clicks "Generate Framework" &rarr; POST `/frameworks/generate` &rarr; Navigation to `/frameworks/{pixelId}`.
- **Click Count:** 4 clicks + page scroll.
- **Target Flow:** User types role &rarr; Clicks canonical role result &rarr; **Automatically loads and views validated framework!**
- **Click Count:** 1 click.

### 2.2 Career Mobility User Journey
- **Current Flow:** User navigates to `/mobility` &rarr; Clicks "Path Comparator" tab &rarr; Selects target role from dropdown &rarr; Has to click or wait for separate runComparison &rarr; Views overlap.
- **Target Flow:** Selecting a target role automatically computes and renders role overlap, employee readiness %, transferable skills, missing skills, proficiency gaps, and recommended actions.

### 2.3 Navigation Shell Clutter (`ApplicationShell.tsx`)
- **Current Problem:** 17 navigation links shown simultaneously with overlapping destinations (`/learning/tasks` vs `/me/learning`, `/assessments` vs `/learning/validation`).
- **Target Solution:** Consolidate into 5 clear workspaces for employees:
  1. Home (`/`)
  2. My Skills (`/me`)
  3. My Learning (`/me/learning`)
  4. Career Navigator (`/mobility`)
  5. My Requests (`/learning/validation`)

---

## 3. Verified Performance & Query Issues

### 3.1 Keystroke Query Storming on Home Search
- In `src/app/page.tsx`, three separate TanStack Queries (`dynamicSpecializationsQuery`, `suggestionsQuery`, and `expandedSearchQuery`) fire on every single keystroke of `jobRole` without any debouncing.
- Typing "Full Stack Developer" generates over 60 concurrent HTTP requests to FastAPI!
- **Fix:** Implement a 250ms debounce on the search input and set `staleTime: 60_000`.

### 3.2 Frontend N+1 Query on Manager Dashboard
- In `src/app/manager/page.tsx`, `readinessQueries` uses `useQueries` to map over every employee in `employees` and issue a separate HTTP GET to `/api/v1/org/readiness/{employee_id}/{role_id}`.
- For a team of 15 members, 15 simultaneous requests block frontend rendering.
- **Fix:** Remove HR-only readiness queries from manager screen; replace with single-query direct report team task list and pending proficiency request queue.

---

## 4. Keyword Matching and Canonical Resolution Status

Backend tests confirm that `canonical_role_engine.py` and `kb_retrieval.py` successfully resolve abbreviations:
- `SDE` &rarr; Software Development Engineer
- `SWE` &rarr; Software Engineer
- `FSD` &rarr; Full Stack Developer
- `Full Stack` &rarr; Full Stack Developer
- `Python Dev` &rarr; Python Developer
- `QA` &rarr; QA Automation Engineer
- `HRBP` &rarr; Human Resources Business Partner
- `CFO` &rarr; Chief Financial Officer
- `CTO` &rarr; Chief Technology Officer
- `Clinical Data Analyst` &rarr; Clinical Data Analyst
- `Healthcare Software Engineer` &rarr; Healthcare Software Engineer
- `PM` &rarr; Ambiguity Clarification (Project / Product / Program Manager)

All map to canonical database IDs without silent erroneous mapping.

