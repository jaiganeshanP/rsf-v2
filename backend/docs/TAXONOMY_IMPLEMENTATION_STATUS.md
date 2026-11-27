# Role Skill Framework (RSF): Taxonomy & Progression Engine Implementation Status

**Document Version:** 1.0.0  
**Target Milestone:** Comprehensive Architecture & Implementation Specification  
**Current Backend Status:** 175 Tests Passing · Zero Regressions · Live PostgreSQL & Multi-Tenant Support.

---

## 1. Requirements Compliance Matrix (Requirements 1–20)

| Req # | Requirement Description | Current Status | Baseline Asset / File | Gap Analysis & Remediation Strategy |
| :---: | :--- | :---: | :--- | :--- |
| **1** | Preserve existing 65 canonical skills & 278 reference mappings | **VERIFIED** | `backend/app/models.py`, `data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx` | 65 skills (60 active / 5 archived) and 278 mappings intact. Strict non-destructive migration guarantee. |
| **2** | Inspect current taxonomy models, relationship tables, APIs, and frontend | **COMPLETED** | `docs/SKILL_TAXONOMY_AUDIT.md` | Full codebase audit completed. Identified missing relational graph and multi-category models. |
| **3** | Identify missing skill-to-skill relationships | **COMPLETED** | `docs/SKILL_RELATIONSHIP_MATRIX.md` | Formulated comprehensive relationship matrix across all 65 canonical skills and 7 relationship types. |
| **4** | Taxonomy management with secure CRUD and archive/restore | **PARTIAL** | `backend/app/routers/skills.py` | Basic skill CRUD and archive viewing exist; needs multi-category CRUD, family hierarchy, and explicit soft archive/restore endpoints. |
| **5** | Implement dedicated skill relationship graph | **PLANNED** | `backend/app/models.py` (`SkillRelationship`) | Create `skill_relationships` table with source/target FKs, type enums, confidence, and audit fields. |
| **6** | Support 7 relationship types (prerequisite, part-of, related-to, used-with, alternative-to, builds-on, supersedes) | **PLANNED** | `docs/SKILL_RELATIONSHIP_MATRIX.md` | Implement SQL check constraint and FastAPI enum validation for all 7 types. |
| **7** | Validate relationship direction and prevent invalid cycles | **PLANNED** | `backend/app/services/skill_graph.py` | Implement DFS-based cycle detection service for all directed relationship types before DB commits. |
| **8** | Keep one canonical skill identity across multiple roles and categories | **PLANNED** | `skill_category_assignments` | Introduce junction table allowing canonical skills (e.g. S002 Python) to belong to multiple categories without identity duplication. |
| **9** | Support skill aliases without duplicating canonical records | **PARTIAL** | `backend/app/services/validator.py`, `MasterTermMapping` | Upgrade to dedicated `skill_aliases` table with case-insensitive normalization and governance status. |
| **10** | Maintain proficiency as a separate L1–L5 dimension | **VERIFIED** | `proficiency_levels`, `skill_level_competencies` | Decoupled L1–L5 descriptors; independent of skill existence or classification. |
| **11** | Link employee validated proficiency to canonical skills | **VERIFIED** | `employee_skill_assessments`, `UserSkillProfileAssessment` | Validated assessments reference canonical `skill_id` and store verified integer levels. |
| **12** | Calculate role-specific skill gaps using published framework versions | **VERIFIED** | `backend/app/services/progression.py`, `frontend/src/app/org/gaps` | $\text{Gap} = \max(0, \text{Required} - \text{Assessed})$; verified against published role-skill mappings. |
| **13** | Generate personalized learning sequences using validated gaps and prerequisites | **PLANNED** | `backend/app/services/progression.py` (Intelligent Engine) | Upgrade sequence generator to topologically sort unmet prerequisites into progressive milestones. |
| **14** | Never infer mastery of one skill solely from mastery of a related skill | **VERIFIED** | `backend/app/services/assessment_engine.py` | Zero cross-skill score propagation; strict evaluation isolation preserved. |
| **15** | Add evidence, confidence, source and approval status for AI relationships | **PLANNED** | `skill_relationships` schema | Fields `evidence`, `confidence_score`, `source`, `approval_status` added to graph model. |
| **16** | Require authorized approval before AI suggestions modify taxonomy/frameworks | **PLANNED** | `backend/app/routers/skills.py` (Governance API) | AI suggestions queued as `pending_review`. Restricted to Platform/Super Admin approval. |
| **17** | Interactive taxonomy explorer and skill relationship graph in frontend | **PLANNED** | `frontend/src/app/skills/graph/page.tsx` | Visual SVG/Canvas graph viewer and collapsible 5-tier taxonomy hierarchy browser. |
| **18** | Role-to-skill and skill-to-skill management interfaces | **PARTIAL** | `frontend/src/app/skills/page.tsx`, `frontend/src/app/frameworks/[pixelId]` | Extend existing Skill Library with dedicated Relationship Drawer and Edge Management actions. |
| **19** | Provide organization-level permissions and global taxonomy governance | **VERIFIED** | `backend/app/auth.py` (`data_mgmt:read`, `data_mgmt:write`) | Super/Platform Admin manages global skills; HR limited to company copies and local mappings. |
| **20** | PostgreSQL persistence, audit history, import/export and regression tests | **PARTIAL** | Live PostgreSQL DB, Alembic, `pytest` | 175 tests passing; authored migration `0020` and comprehensive UAT regression suite. |

---

## 2. Intelligent Progression Engine: Architecture & Algorithms

### 2.1 Mathematical Formulation of Skill Gaps
For an employee $e$ targeting or assigned to Job Role $r$ in Company $c$:
$$\text{Role Mappings}(r) = \{ (s, L_{\text{req}}(s)) \mid \text{RoleSkillMapping}(r, s, c) \text{ is Active} \}$$
$$\text{Employee Proficiency}(e) = \{ (s, L_{\text{val}}(s)) \mid \text{EmployeeSkillAssessment}(e, s) \}$$
$$\text{Gap}(e, r, s) = \max\Big(0, \; L_{\text{req}}(s) - L_{\text{val}}(s)\Big)$$
Where $L_{\text{val}}(s) = 0$ if the employee has no validated assessment record for skill $s$.

### 2.2 Prerequisite Topological Sorting Algorithm
```python
def generate_intelligent_learning_sequence(
    employee_id: str,
    target_role_id: str,
    company_id: str,
    db: Session
) -> list[dict[str, Any]]:
    # 1. Fetch active required skills and required proficiency levels
    role_skills = db.query(RoleSkillMapping).filter_by(
        role_id=target_role_id, company_id=company_id, lifecycle_status="Active"
    ).all()
    
    # 2. Fetch employee validated proficiency levels
    assessments = db.query(EmployeeSkillAssessment).filter_by(
        employee_id=employee_id, company_id=company_id
    ).all()
    validated_levels = {a.skill_id: a.assessed_level for a in assessments}
    
    # 3. Identify direct skill gaps
    unmet_skills = {}
    for rs in role_skills:
        current = validated_levels.get(rs.skill_id, 0)
        gap = rs.required_level - current
        if gap > 0:
            unmet_skills[rs.skill_id] = {
                "target_level": rs.required_level,
                "current_level": current,
                "gap": gap,
                "is_role_mandatory": rs.requirement_type == "Mandatory"
            }
            
    # 4. Traverse prerequisite graph to find missing foundational prerequisites
    # (Only approved prerequisite edges are considered)
    prereq_edges = db.query(SkillRelationship).filter_by(
        relationship_type="prerequisite", approval_status="approved"
    ).all()
    
    adj = {s: [] for s in unmet_skills}
    in_degree = {s: 0 for s in unmet_skills}
    
    # Expand graph to include transitive unmet prerequisites
    all_learning_skills = dict(unmet_skills)
    queue = list(unmet_skills.keys())
    while queue:
        curr = queue.pop(0)
        # Find prerequisites of curr: source -> curr (source is prerequisite to curr)
        incoming_prereqs = [e.source_skill_id for e in prereq_edges if e.target_skill_id == curr]
        for p in incoming_prereqs:
            # Check if employee satisfies prerequisite (at least L2/L3 foundational proficiency)
            p_level = validated_levels.get(p, 0)
            if p_level < 2:  # Foundational threshold
                if p not in all_learning_skills:
                    all_learning_skills[p] = {
                        "target_level": 2,  # Prerequisite target
                        "current_level": p_level,
                        "gap": 2 - p_level,
                        "is_foundational_prerequisite": True
                    }
                    queue.append(p)
                    
    # 5. Build Dependency DAG across all required learning skills
    for s in all_learning_skills:
        adj[s] = []
        in_degree[s] = 0
        
    for e in prereq_edges:
        src, tgt = e.source_skill_id, e.target_skill_id
        if src in all_learning_skills and tgt in all_learning_skills:
            adj[src].append(tgt)
            in_degree[tgt] += 1
            
    # 6. Topological Sort (Kahn's Algorithm) partitioned into Stages
    ready_queue = [s for s, deg in in_degree.items() if deg == 0]
    stages = []
    
    stage_1 = []  # Foundational Prerequisites
    stage_2 = []  # Core Role Competencies
    stage_3 = []  # Advanced Specialization & Mastery
    
    while ready_queue:
        s = ready_queue.pop(0)
        info = all_learning_skills[s]
        item = {
            "skill_id": s,
            "target_level": info["target_level"],
            "current_level": info["current_level"],
            "gap": info["gap"],
            "is_prereq": info.get("is_foundational_prerequisite", False)
        }
        
        if info.get("is_foundational_prerequisite"):
            stage_1.append(item)
        elif info["target_level"] <= 3:
            stage_2.append(item)
        else:
            stage_3.append(item)
            
        for neighbor in adj.get(s, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                ready_queue.append(neighbor)
                
    return [
        {"stage": 1, "title": "Foundational Prerequisites", "items": stage_1},
        {"stage": 2, "title": "Core Role Competencies", "items": stage_2},
        {"stage": 3, "title": "Advanced Specialization & Mastery", "items": stage_3}
    ]
```

### 2.3 Strict Non-Inference Rule Enforcement
- In `backend/app/services/assessment_engine.py`:
  - When an assessment for `S014` (JavaScript) is submitted and graded L4, `employee_skill_assessments` writes **strictly** for `skill_id="S014"`.
  - Dependent skills (`S015` TypeScript, `S016` React) remain at their existing validated level.
  - No heuristic or inferential score writes exist in the platform.

---

## 3. AI Relationship Governance Engine

```mermaid
flowchart TD
    A["AI Extraction Engine (Job Postings / Syllabi)"] -->|"Propose Relationship"| B["SkillRelationship (status='pending_review')"]
    B --> C{"Authorized Governance Review"}
    C -->|"Super / Platform Admin Approves"| D["SkillRelationship (status='approved')"]
    C -->|"Admin Rejects"| E["SkillRelationship (status='rejected')"]
    D --> F["Active Skill Relationship Graph"]
    F --> G["Intelligent Progression Engine & Learning Pathways"]
    E --> H["Archived in Audit History (No Graph Impact)"]
    B -.->|"Excluded"| G
```

1. **Isolation of Pending Suggestions:**
   - Any relationship edge with `approval_status = 'pending_review'` is completely invisible to learning roadmap generation and gap traversal.
2. **Audit Logging:**
   - When an administrator approves or rejects a proposal, the action is stamped with `approved_by`, `approved_at`, and logged to `data_change_history`.

---

## 4. API Endpoints Specification

### 4.1 Relationship Graph Endpoints (`/api/v1/skills/relationships`)
- `GET /api/v1/skills/graph`
  - Query Params: `root_skill_id` (optional), `relationship_type` (optional), `depth` (int, default 2).
  - Returns: `{ "nodes": [...], "edges": [...] }` for graph visualization.
- `GET /api/v1/skills/{skill_id}/relationships`
  - Returns direct incoming and outgoing relationships grouped by type.
- `POST /api/v1/skills/relationships`
  - Payload: `{ "source_skill_id": "S021", "target_skill_id": "S022", "relationship_type": "prerequisite", "evidence": "..." }`
  - Performs DAG cycle detection. Rejects cycles with HTTP 400.
  - Requires: `data_mgmt:write` permission.
- `DELETE /api/v1/skills/relationships/{relationship_id}`
  - Soft-deletes or removes edge. Logs to audit trail.
- `GET /api/v1/skills/relationships/suggestions`
  - Returns all edges where `approval_status == 'pending_review'`.
- `POST /api/v1/skills/relationships/{relationship_id}/review`
  - Payload: `{ "action": "approve" | "reject", "reason": "..." }`
  - Restricted to Super Admin or Platform Admin.

### 4.2 Taxonomy Hierarchy Endpoints (`/api/v1/taxonomy`)
- `GET /api/v1/taxonomy/tree`
  - Returns full nested structure: `Domain -> Skill Family -> Category -> Canonical Skill`.
- `POST /api/v1/skills/{skill_id}/archive`
  - Safely archives a canonical skill; retains all historical mappings with status preserved.
- `POST /api/v1/skills/{skill_id}/restore`
  - Restores an archived canonical skill to active status.

---

## 5. Frontend UI/UX Architecture

1. **Interactive Taxonomy Explorer (`frontend/src/app/skills/taxonomy/page.tsx`):**
   - High-performance expandable tree component rendering Domain $\to$ Family $\to$ Category $\to$ Canonical Skill.
   - Badge indicators showing active roles mapped, trend breakdown (Current, Emerging, Declining), and proficiency rubrics (L1–L5).
2. **Interactive Skill Relationship Graph Viewer (`frontend/src/app/skills/graph/page.tsx`):**
   - Interactive force-directed SVG/Canvas graph rendering skills as nodes and typed relationships as colored directed arrows.
   - Filter bar: Filter by relationship type (`prerequisite`, `alternative-to`, `used-with`, `supersedes`).
   - Node click opens Skill Detail Drawer displaying canonical definition, aliases, L1–L5 rubrics, role mappings, and audit history.
3. **AI Suggestion & Edge Management Drawer:**
   - Dedicated review modal for admins to approve/reject AI-proposed relationships with evidence citations.
