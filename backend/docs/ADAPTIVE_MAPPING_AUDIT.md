# RoleSkillMap – Adaptive Role-Skill Proficiency Mapping: Architecture & Implementation Audit

**Execution Date:** 2026-11-16  
**Auditor:** Senior Software Architect, PostgreSQL Database Engineer & QA Automation Engineer  
**Audit Target:** Adaptive Role-Skill Proficiency Mapping Implementation in RoleSkillMap (`/Users/JAI/rsf`)  
**Official Source of Truth:** `data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx` (14 sheets, 278 mappings, 72 FCPR tasks)  

---

## 1. Executive Status Classification

In accordance with Section 9 of the specification, every platform requirement is audited and classified into:
- `Already implemented and verified`
- `Implemented but incomplete`
- `Missing`

| # | Specification Area | Status Classification | Existing Evidence & Codebase State | Pending Implementation Plan |
|---|---|:---:|---|---|
| **1** | **Preserve Official Proficiency Framework** (L1–L5, official IDs, ABC descriptors, multiple role levels) | `Already implemented and verified` | `proficiency_levels` table holds Level 1–5 ABC descriptors. `skills` and `role_skill_mappings` link roles to required proficiency level. Preserved in `app/importer.py`. | Maintain strict zero-overwrite rule: official descriptors remain untouched. |
| **2** | **Role-Specific Skills** (Domain, Industry, Stack, Python Backend vs Automation vs AI/ML) | `Implemented but incomplete` | `app/services/role_specialization.py` has Full Stack, Animator, AI/ML, Video Editor, but lacks explicit 3-way specialization for Python Developer. | Add canonical Python Developer decomposition into: Python Backend Developer, Python Automation Engineer, and Python AI/ML Engineer. |
| **3** | **Employee Proficiency Awareness** (Official verified vs separate self-assessed, next recommended level, never assume L0) | `Implemented but incomplete` | `org_portal.py` tracks official vs unverified records, but lacks `next_recommended_level`, `progression_path`, and `exceeds_requirement` status. `learning_engine.py` defaulted unassessed to level 0. | Implement `evaluate_adaptive_proficiency` to properly handle verified levels, self-assessed status, and never assume missing assessment is L0. |
| **4** | **Adaptive Learning and Skipping** (L1→L3, L2→L4, L3→L3 Met, L4→L2 Exceeded, Placement for Not Assessed, Self-assessed L4 pending verification, Hide completed) | `Missing` | No dedicated adaptive progression engine existed. Skipping rules and delta-level recommendations were not codified. | Implement `evaluate_adaptive_proficiency` encoding all 6 skipping and progression rules; support `is_hidden` for roadmap items. |
| **5** | **Skill-Level Competency Breakdown** (Outcomes, concepts, practical exercises, performance, criteria, evidence, effort for L1–L5) | `Missing` | No `skill_level_competencies` table or API endpoint existed to serve skill-specific competencies separately from official descriptors. | Create migration `0010_adaptive_skill_mapping` with `skill_level_competencies` table; seed rich Python L1–L5, SQL L1–L5, FastAPI L1–L5, PyTorch L1–L5; create API endpoints. |
| **6** | **Adaptive Roadmap Integration** (Assign only unmet levels, preserve completed progress upon regeneration, no auto-verification on completion) | `Implemented but incomplete` | `learning_engine.py` generated plans for gap items, but did not assign level deltas (e.g. L2→L3) and deactivated previous plans without carrying over completed progress. | Update `generate_learning_roadmap` to selectively assign unmet level competencies, preserve prior completed hours/items during regeneration, and maintain anti-degradation rule. |
| **7** | **UI Integration** (Current vs Required, L1–L5 progression tags, Exceeded badge, Placement button, View competencies modal, Hide completed toggle) | `Implemented but incomplete` | `/org/gaps/[employeeId]/[roleId]` renders basic table with hover cards, but lacks progression tags (`L2 → L3`), `Exceeded (+2)` badge, Placement assessment CTA, and Competency breakdown modal. | Enhance gap analysis page with progression chips, Exceeded badge, Placement assessment CTA, Competency breakdown slideover/modal, and Hide completed skills toggle. |
| **8** | **Mandatory Automated Tests** (10 mandatory test scenarios) | `Missing` | No dedicated test suite existed covering the 10 specific adaptive progression, skipping, and specialization scenarios. | Create `backend/tests/test_adaptive_proficiency_mapping.py` testing all 10 mandatory requirements. |

---

## 2. Architectural Blueprint

### New Database Entities (Migration 0010)
1. **`skill_level_competencies`**:
   - `id`: Integer Primary Key
   - `skill_id`: Foreign Key to `skills.id` (CASCADE)
   - `level`: Integer (1 to 5)
   - `learning_outcomes`: JSONB list of strings
   - `concepts_and_subskills`: JSONB list of strings
   - `practical_exercises`: JSONB list of objects (title, description, task_type)
   - `expected_performance`: Text
   - `assessment_criteria`: JSONB list of strings
   - `evidence_of_proficiency`: Text
   - `estimated_learning_hours`: Numeric(6, 2)
   - `created_at`: DateTime (timezone=True)
   - Constraint: UNIQUE (`skill_id`, `level`)
2. **`learning_plan_items.is_hidden`**:
   - Boolean, default `false`, nullable=False. Allows employees to hide completed or skipped skills from active views without altering official role-skill mappings.

### Service Architecture
- `backend/app/services/adaptive_proficiency.py`: Core pure-logic evaluation of proficiency transitions, skipping rules, placement assessment recommendations, and self-assessment status formatting.
- `backend/app/services/competency_breakdown.py`: Competency retrieval, database persistence, and level-specific learning content management.
- `backend/app/services/role_specialization.py`: Python Developer 3-way specialization matrix (Backend, Automation, AI/ML).
- Updates to `org_portal.py`, `learning_engine.py`, and `routers/org.py`.

