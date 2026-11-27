# Role Skill Framework (RSF) — Duplicate & Unused UI Audit

**Date:** November 2026  
**Auditor:** Product Architecture & Full-Stack QA Team  
**Scope:** Identification of duplicate controls, overlapping routes, redundant filters, placeholder tools, and consolidation roadmap.

---

## 1. Executive Summary

Over successive sprints, certain functional areas developed overlapping user interfaces. This audit details the identified redundancies, their root causes, and the consolidation actions taken to establish a single, canonical, user-friendly workflow for every capability.

---

## 2. Identified Route Duplications & Consolidation Roadmap

### Category A: Career Mobility & Path Exploration
- **Existing Routes:**
  1. `/mobility` — Comprehensive Career Mobility Hub (Tabs: My Options, Role Comparator, Team Mobility, Governance).
  2. `/moves` — Role Move & Transition Planner (Quick comparison between source and destination role).
  3. `/career` — Career Pathway Visualizer (Ladder steps from Junior to Staff).
  4. `/me/career` — Employee-scoped career exploration.
- **Problem:** Users were confused about where to go to plan a promotion or explore career shifts.
- **Consolidation Action:**
  - **Canonical Destination:** `/mobility` is designated as the primary Career Mobility Hub.
  - `/moves` is preserved as a lightweight, embeddable quick-comparison calculator, with prominent cross-linking to `/mobility`.
  - `/career` links directly into `/mobility?tab=options` for personalized readiness calculations.
  - Sidebar navigation points directly to `/mobility`.

### Category B: Market Intelligence & Data Sources
- **Existing Routes:**
  1. `/market` — Market Intelligence overview.
  2. `/market-data` — Job posting evidence table and frequency statistics.
  3. `/sources` — Ingestion sources, upload feeds, and raw documents.
  4. `/data/growth` — Data library growth metrics.
- **Problem:** Data analysts and HR admins had to hop between 4 routes to answer "Where did this skill evidence come from?"
- **Consolidation Action:**
  - `/market` is the canonical landing page for Market Intelligence.
  - `/sources` acts as the technical data-ingestion feed manager for system operators.
  - Redundant debug metrics from `/data/growth` consolidated into `/admin/health` telemetry.

### Category C: Approvals & Governance Queues
- **Existing Routes:**
  1. `/approvals` — Role and framework change governance.
  2. `/library/approvals` — Skill library submission reviews.
  3. `/admin` — Top-level approvals tab.
- **Problem:** Approvals were fragmented between role frameworks and individual skill additions.
- **Consolidation Action:**
  - `/approvals` unified as the singular governance cockpit with status filter tabs (`All`, `Pending`, `Approved`, `Changes Requested`, `Rejected`).
  - Platform-level approval widgets on `/admin` synchronize directly with the central `/approvals` state.

---

## 3. Redundant Controls & Usability Remediations

### 1. Role Generator Filter Duplication & Market Filter Relocation (`frontend/src/app/page.tsx`)
- **Issue:** The landing page previously presented duplicate Domain and Industry dropdowns in two adjacent cards: once in "Technology Stacks & Domain Hierarchy" and again in "Context & Market Trend Filters". Furthermore, it contained a redundant `tax-role` dropdown alongside the primary role input, and market-only filters (`start_date`, `end_date`, `geography`, `skill_trend`) that do not alter the baseline competency definition.
- **Remediation:** 
  1. Removed the redundant `tax-role` selection to keep a single, authoritative role selection model.
  2. Consolidated Domain and Industry context into a clean 2-column selector with dynamic option fetching from `taxonomyDomains` and `filtersQuery.data?.industries`.
  3. Preserved technology stack multi-select pills (`availableStacks`, `toggleStack`) since stack specializations directly tailor required skills.
  4. Relocated observation window dates (`start_date`, `end_date`), geography inputs, and skill trend filters to `/market` (Market Intelligence) with a direct link, ensuring role generator parameters strictly govern framework generation.

### 2. Proficiency Averaging vs. Independent Progression (`frontend/src/app/me/page.tsx`)
- **Issue:** The employee dashboard previously rendered both a combined "Overall Validated Average (e.g. L3.5)" and an unweighted monthly growth statistic, which mathematically distorted employee progress (e.g., completing a Python task falsely implied Java progress changed).
- **Remediation:** Removed the combined average; replaced with independent 10-point scale progression per skill + clean status badges (`Skills Met: 8/12`).

### 3. Debug & Prototype Artifacts
- **Issue:** Prototype screens contained raw JSON dump toggles and hardcoded mock switches.
- **Remediation:**
  - Debug inspection drawers removed from employee and manager views.
  - Production telemetry cleanly encapsulated in `/admin/health` behind `hasPermission("support:read")` access control.

---

## 4. UI Consolidation Summary Matrix

| Capability Area | Previous Dispersed UI | Remediated Canonical UI | Primary User Persona |
| :--- | :--- | :--- | :--- |
| **Employee Progression** | `/me`, `/me/learning`, `/learning/streaks` | `/me` (Unified Employee Cockpit) | Fresher, Experienced Employee |
| **Career Moves & Pivots** | `/mobility`, `/moves`, `/career`, `/me/career` | `/mobility` (Career Mobility Hub) | Employee, Manager, HR Admin |
| **Governance Approvals** | `/approvals`, `/library/approvals` | `/approvals` (Unified Approvals) | HR Admin, Platform Admin |
| **Market Evidence** | `/market`, `/market-data`, `/data/growth` | `/market` (Market Intelligence) | Workforce Analyst, HR Admin |
| **Admin & Health** | `/admin`, `/admin/reviews`, `/admin/health` | `/admin` + `/admin/health` | Platform / Super Admin |
| **Unmapped Titles** | Hidden in backend tables | `/roles/queue` (Role Resolution Queue) | HR Admin |

