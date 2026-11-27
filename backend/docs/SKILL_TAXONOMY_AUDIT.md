# Role Skill Framework (RSF): Skill Taxonomy & Relationship Architecture Audit

**Status:** Completed Baseline Audit  
**Date:** November 18, 2026  
**Auditor:** RSF Core Architecture & Verification Team  
**Scope:** Canonical Skills (65), Reference Mappings (278), Pixel ID Crosswalk (278), Taxonomy Hierarchy, Skill-to-Skill Relationships, Proficiency Separation, and Progression Engine.

---

## 1. Executive Summary & Inventory Baseline

An exhaustive audit of the Role Skill Framework (RSF) repository was conducted across the PostgreSQL relational database, Python FastAPI backend services, Next.js frontend application, and test suites.

### Verified Quantitative Baselines
| Entity | Source Workbook Count | PostgreSQL Live DB Count | Status | Notes |
| :--- | :---: | :---: | :---: | :--- |
| **Companies** | 3 | 3 | **VERIFIED** | FinEdge, MediCore, CloudNova |
| **Departments** | 12 | 12 | **VERIFIED** | 4 per company |
| **Job Roles** | 36 | 36 | **VERIFIED** | 12 per company (R001–R036) |
| **Canonical Skills** | 65 | 65 | **VERIFIED** | 60 Active, 5 Archived (S001–S065) |
| **Role Skill Mappings** | 278 | 278 | **VERIFIED** | 268 Active, 10 Archived |
| **Pixel ID Crosswalk** | 278 | 278 | **VERIFIED** | 1:1 mapping between legacy RSxxxx and PX-... |
| **Proficiency Levels** | 5 | 5 | **VERIFIED** | L1 (Foundational) through L5 (Expert) |
| **Active Skill Trends** | 268 | 268 | **VERIFIED** | Current: 217, Emerging: 32, Declining: 19 |
| **Automated Backend Tests** | 175 | 175 | **PASSING** | 100% green test execution across all suites |

---

## 2. Taxonomy Hierarchy Audit: Current State vs. Target Architecture

### 2.1 Target 5-Level Architecture
The target standard requires a unified 5-tier taxonomy hierarchy:
$$\text{Domain} \longrightarrow \text{Skill Family} \longrightarrow \text{Category} \longrightarrow \text{Canonical Skill} \longrightarrow \text{Subskill / Competency}$$

### 2.2 Current State Analysis
1. **Domain Level:**
   - Currently, domains exist in three distinct models:
     - `Company` (FinEdge: Fintech/Banking, MediCore: Healthcare/Clinical, CloudNova: Cloud/SaaS).
     - `TaxonomyDomain` (18 IT/Engineering domains: Software Development, Data & Analytics, Cloud Infrastructure, etc.).
     - `UniversalDomain` (24 cross-industry enterprise domains).
   - *Audit Finding:* Canonical skills are not formally associated to a normalized `Domain` entity; they are loosely associated through `RoleSkillMapping.company_id` and `skills.category`.
2. **Skill Family Level:**
   - Currently, there is **no dedicated `SkillFamily` entity** in the active schema.
   - Skill grouping is partially represented via `skill_type` (e.g. `Technical / functional / industry`) and JSON strings in `TaxonomyTechStack.skills_json`.
   - *Audit Finding:* Missing middle classification tier between Domain and Category.
3. **Category Level:**
   - The table `categories` exists with 17 registered categories (e.g., `programming_query_languages`, `industry_knowledge`, `technical_methods`, `software_platforms`, `frameworks_technologies`, `tools_applications`, etc.).
   - The `skills` table contains a single foreign key `category_slug` pointing to `categories.slug`.
   - *Audit Finding:* The 1:1 relationship between `Skill` and `Category` violates Requirement 8 ("Keep one canonical skill identity across multiple roles and categories"). For instance, `Python` (S002) is categorized solely under `Programming & Query Languages`, but in practice operates across `Data Science & Analytics`, `Machine Learning`, and `DevOps Automation`.
4. **Canonical Skill Level:**
   - 65 canonical skills exist with IDs `S001` through `S065`.
   - Table `skill_canonical_identities` maintains `skill_id`, `scope_key`, and `normalized_name`.
   - Uniqueness is enforced at the database level for canonical identity.
5. **Subskill / Competency Level:**
   - Table `skill_level_competencies` stores competencies mapped per skill and level (L1–L5):
     - `learning_outcomes` (JSON array)
     - `concepts_and_subskills` (JSON array)
     - `practical_exercises` (JSON array)
     - `assessment_criteria` (JSON array)
     - `evidence_of_proficiency` (JSON text)
   - *Audit Finding:* Granular competency data exists for L1–L5, providing a strong foundation for the intelligent progression engine.

---

## 3. Skill-to-Skill Relationship Audit

### 3.1 Current Relational Implementation
In `backend/app/models.py`, `SkillLibraryMetadata` stores metadata for skills:
```python
class SkillLibraryMetadata(Base):
    skill_id: str  # FK to skills.id
    company_id: str | None  # NULL for global master skills
    details: JSON  # Holds { parent_skill_id: str, related_skills: list[str], aliases: list[str] }
    version: int
```
### 3.2 Gaps Identified in Existing Implementation
1. **No First-Class Relationship Table:**
   - Relationships are stored as unstructured JSON strings inside `details["related_skills"]` and `details["parent_skill_id"]`.
   - No SQL foreign key constraints or relational integrity between source and target skills.
   - Cannot query incoming relationships (e.g., "Which skills require Python as a prerequisite?") without full table JSON scans.
2. **Missing Relationship Typology:**
   - Requirement 6 mandates 7 distinct relationship types:
     - `prerequisite`
     - `part-of`
     - `related-to`
     - `used-with`
     - `alternative-to`
     - `builds-on`
     - `supersedes`
   - Currently, only informal "parent" and "related" strings exist.
3. **Missing Graph Edge Direction & Symmetry Rules:**
   - Directed edges (`prerequisite`, `builds-on`, `supersedes`, `part-of`) require forward/backward semantics.
   - Symmetric edges (`related-to`, `alternative-to`, `used-with`) require reciprocal traversal.
4. **No Graph Cycle Detection:**
   - Only simple parent cycle checking was implemented in `skills.py`. A multi-hop cycle (e.g., $A \to B \to C \to A$) in prerequisites is not prevented across the relationship graph.
5. **Missing AI Relationship Governance Metadata:**
   - Requirement 15 mandates tracking `evidence`, `confidence_score`, `source`, and `approval_status` (`pending_review`, `approved`, `rejected`).
   - Currently, no staging or approval mechanism exists for AI-inferred relationships before they impact active learning pathways.

---

## 4. Proficiency, Gap Analysis & Progression Engine Audit

### 4.1 Proficiency as an Independent Dimension (L1–L5)
- **Principle:** Proficiency is an orthogonal dimension (1 to 5) indicating depth of mastery, completely decoupled from skill existence or categorization.
- **Current DB Representation:**
  - `proficiency_levels`: Table holding 5 records (L1: Foundational, L2: Developing, L3: Proficient, L4: Advanced, L5: Expert).
  - `role_skill_mappings.required_level`: Integer 1–5 defining role expectation.
  - `employee_skill_assessments.assessed_level`: Integer 1–5 defining validated employee capability.
- **Status:** **COMPLIANT**. Proficiency is maintained independently.

### 4.2 Non-Inference Rule Verification (Requirement 14)
- **Rule:** Never infer mastery of one skill solely from mastery of a related skill.
- **Audit Result:** In `backend/app/services/assessment_engine.py` and `backend/app/services/validator.py`, assessment scores are recorded on a per-skill basis. Validating mastery of `JavaScript` (S014) never automatically confers validated level to `TypeScript` (S015) or `React` (S016). This principle must be strictly preserved in the new graph engine.

### 4.3 Skill Gap Calculation
- **Formula:** $\text{Gap} = \max(0, \text{Required Level} - \text{Validated Employee Level})$
- **Current Flow:**
  - Evaluated in `backend/app/services/progression.py` and `backend/app/routers/learning.py`.
  - Gaps are evaluated against active mappings in published frameworks.
  - *Audit Finding:* Current learning plan generation sorts gaps by simple priority integers rather than traversing the prerequisite DAG. If an employee needs `Kubernetes` (S022) at L3 and lacks `Docker` (S021) and `Linux Administration` (S025), the system must sequence `Linux` and `Docker` before `Kubernetes`.

---

## 5. Security, Multi-Tenancy & Governance Audit

1. **Tenant Isolation:**
   - Master skills (`Skill`) are shared globally across organizations.
   - Company-scoped customizations and overrides are tracked via `SkillLibraryMetadata.company_id`.
   - Role-skill mappings are strictly partitioned by `RoleSkillMapping.company_id` (FinEdge: `COMP01`, MediCore: `COMP02`, CloudNova: `COMP03`).
2. **Role-Based Access Control (RBAC):**
   - Read access: `data_mgmt:read` (HR Manager, Platform Admin, Super Admin).
   - Write access: `data_mgmt:write` (Platform Admin, Super Admin; HR restricted to company-scoped copies).
   - Employees (`emp.*@rsf.local`) are restricted from modifying taxonomy and skill relationships.
3. **Audit History Tracking:**
   - All mutations log to `data_change_history` (`entity_table="skills"`, `entity_table="role_skill_mappings"`).
   - Relationship mutations must log to `data_change_history` or dedicated `skill_relationship_audit`.

---

## 6. Audit Conclusion & Architectural Directives

The existing foundation is mathematically sound:
- Zero data corruption across all 65 canonical skills, 278 mappings, and 278 Pixel IDs.
- Clean separation between roles, canonical skills, proficiency levels, and employee assessments.

**Next Immediate Steps:**
1. Formulate the comprehensive 65-skill relationship matrix covering all 7 relationship types (`SKILL_RELATIONSHIP_MATRIX.md`).
2. Design the first-class relational schema and migration script for PostgreSQL (`TAXONOMY_DATABASE_DESIGN.md`).
3. Author the implementation specification and gap remediation plan (`TAXONOMY_IMPLEMENTATION_STATUS.md`).
4. Define and execute UAT verification criteria across all 12 dimensions (`SKILL_GRAPH_UAT_REPORT.md`).
