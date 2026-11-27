# PRD v3.0 gap analysis

Scope is PRD §§4–22 and the original UAT. The PRD has 18 numbered modules plus Module 2a for Job Description Management and an unnumbered HRMS/LMS integration item. The table maps module-level scope and identifies checks still needed for individual acceptance criteria. API paths are relative to `/api/v1`. UI paths correspond to pages under `frontend/src/app`. Named test files are coverage references. Current results appear in the [regression report](REGRESSION_REPORT.md).

| Module and reference | UI | API and persistence | Status and outstanding acceptance | Test coverage |
|---|---|---|---|---|
| 01 Organisation §5, FR-001–002 | `/signup`, `/login`, `/org/manage` | `/auth/signup`, `/org/companies`, `/org/departments`; companies, departments, users | PARTIALLY IMPLEMENTED. Verify platform-led provisioning, membership lifecycle and company-specific login. | TC01–03, `test_multi_org_rbac.py`, `test_management_governance_rbac.py` |
| 02 Job Architecture §6, FR-003–004 | `/org`, `/org/manage`, `/org/roles/[roleId]` | `/org/roles`; job_roles, role_responsibilities | PARTIALLY IMPLEMENTED. Verify family and role creation, responsibility ownership and hierarchy revisions. | TC04, `test_org_and_admin_portals.py` |
| 02a Job Descriptions §6, FR-005 | `/data-management` | `routers/data_management.py`, `services/smart_import_classifier.py`; role_responsibilities, market_job_postings | NOT VERIFIED. Prove upload, extraction, review and persistence for an organisation-owned job description. | `test_v041_hardening_and_dashboards.py` is adjacent coverage |
| 03 Master Library §7, FR-006–007 | `/skills` | `/skills`, `/skills/import`; skills, skill_library_metadata, skill_canonical_identities | PARTIALLY IMPLEMENTED. Verify all duplicate decisions and simultaneous confirmation, including archive evidence and rollback constraints. | TC05–06, `test_management_skill_import.py` |
| 04 Role-Skill Mapping §8, FR-008, PX/AR/SA | `/org/roles/[roleId]`, `/org/manage` | `/org/role-skill-mappings/{identifier}`, archived role detail; role_skill_mappings, pixel_id_crosswalk | PARTIALLY IMPLEMENTED. Verify archive UI, full lifecycle audit, canonical export and restored history. | TC07–11, TC17, `test_importer.py` |
| 05 Proficiency §9, FR-009 | Role and framework detail | `/skills/{skill_id}/competencies`; proficiency_levels, skill_level_competencies | PARTIALLY IMPLEMENTED. Verify approved descriptors by role and seniority, plus authorized editing and assessment linkage. | TC12, `test_adaptive_proficiency_mapping.py` |
| 06 Governance §10, FR-010–011 | `/admin`, `/org/manage` | `/admin/frameworks/{pixel_id}/decision`, `/org/mapping-proposals`; framework_approvals, mapping_change_proposals | PARTIALLY IMPLEMENTED. Verify immutable published versions, version visibility and approval history across downstream consumers. | TC13, `test_management_governance_rbac.py` |
| 07 Employees §11, FR-012 | `/org`, `/org/manage` | `/org/employees`, `/org/members`; employees, users | PARTIALLY IMPLEMENTED. Verify create, import, manager assignment, transfer and offboarding. | TC14, `test_employee_development_workflow.py` |
| 08 Profiles §12, FR-013 | `/learning/validation`, `/org/preview/[employeeId]` | `/validation`, `/org/employees/{employee_id}/skills/{skill_id}/assessments`; employee_skill_claims, employee_skill_assessments | PARTIALLY IMPLEMENTED. Verify source, actor and timestamp across CV, self-report and manager-validated proficiency in an integrated profile. | TC14, `test_claim_review_workflow.py` |
| 09 Assessment §13, FR-014–015 | `/assessments`, `/manager` | `/assessments`, `/org/assessments`; assessment_skills, employee_skill_assessments | PARTIALLY IMPLEMENTED. Verify role-specific tasks, assessor authorization, scoring and finalization. | `test_v050_assessment_management.py`, `assessment-workflow.spec.ts` |
| 10 Gaps §14, FR-016–017 | `/org/gaps/[employeeId]/[roleId]` | `/org/employees/{employee_id}/gaps/{role_id}`; role_skill_mappings, employee_skill_assessments | PARTIALLY IMPLEMENTED. Verify current and target role gap calculations, unassessed treatment, archive exclusion and aggregates. | TC15, `test_postgres_integration.py` (adjacent framework coverage), `test_employee_development_workflow.py` |
| 11 Development §15, FR-019 | `/learning/tasks`, `/learning/streaks` | `/learning`; `routers/learning.py`, `services/learning_engine.py` | PARTIALLY IMPLEMENTED. Verify assessed skill exemptions, plan revisions and proficiency after completion. | `test_learning_and_streaks.py`, `test_employee_development_workflow.py` |
| 12 Mobility §16, FR-020, CM-01–16 | `/mobility` | `/mobility/readiness/{employee_id}/{target_role_id}`; `routers/career_mobility.py`, `services/career_mobility_engine.py` | PARTIALLY IMPLEMENTED. Verify privacy, configurable thresholds and governed pathways end to end. | TC18, `test_career_mobility_hub.py` |
| 13 Workforce Intelligence §17, FR-017–018 | `/admin`, `/intelligence` | `/admin/reconciliation`, `/intelligence`; role_skill_mappings, employee_skill_assessments | PARTIALLY IMPLEMENTED. Verify filters, role visibility, privacy suppression and reproducible summaries. | TC16, `test_workforce_intelligence.py` |
| 14 External Intelligence §18, FR-021 | `/market-data`, `/sources` | `/market-datasets/summary`, `/collection`; market_sources, market_job_postings | REQUIREMENT CONFLICT for v1 crawler scope. Verify approved sources, attribution, license and evidence quality. | `test_collection_engine.py`, `market-demand-map.spec.ts` |
| 15 AI Layer §19, FR-022–023 | `/`, `/frameworks/[pixelId]`, `/learning/validation` | `/frameworks/generate`; `ai/provider.py`, validated_role_skills, generated_frameworks | PARTIALLY IMPLEMENTED. Verify curated evidence coverage, provider failure behavior and human approval boundaries. | `test_framework_generator.py`, `test_management_role_regressions.py` |
| 16 Search §20 | `/`, `/org`, `/skills` | `/roles/resolve`, `/roles/search`, `/org/roles`, `/skills`; job_roles, role_abbreviation_mappings, skills | PARTIALLY IMPLEMENTED. Verify CHRO, CA, ambiguity, unknown inputs and stale results after form edits. | TC04, TC17, `test_role_abbreviation_canonical.py` |
| 17 Planning §21, WP-01–08 | `/planning` | No planning API registered. `services/workforce_planning_engine.py`; workforce_plan_roles, workforce_plan_skills | NOT IMPLEMENTED as an end-user workflow. The UI is an availability notice. Verify assumptions, scenario modeling, snapshots, approvals and export. | TC18, `test_workforce_intelligence.py` |
| 18 Evolution §22, RE-01–22 | `/evolution` availability notice, `/sources` | `/collection`; `routers/collection.py`, `services/collection` | NOT IMPLEMENTED as an end-user workflow. Prove licensed evidence through expert review, Draft approval and downstream impact. | TC18, `test_collection_engine.py` |
| HRMS/LMS §4, FR-024 | — | — | NOT VERIFIED. Require a concrete connector, sync contract and fixture. | No connector acceptance identified |

## Coded PRD clauses

Each clause inherits the UI, API, persistence and candidate test references from its module row. The status at clause granularity is NOT VERIFIED unless the UAT report records a matching executed assertion. All clauses lack meeting evidence.

| PRD ID | Requirement | Module | Verification path |
|---|---|---|---|
| AR-01 | Each mapping has a lifecycle status, Active or Archived, separate from its approval status. | 4 | Run archive and restore for each actor and check default query and history |
| AR-02 | A mapping is Archived exactly when its skill trend is Archived. The system enforces this rule. | 4 | Run archive and restore for each actor and check default query and history |
| AR-03 | Default views exclude archived mappings: role framework, skill pickers, search, counts, dashboards, standard exports, gap analysis, development suggestions, career mobility, workforce planning and AI suggestions. | 4 | Run archive and restore for each actor and check default query and history |
| AR-04 | Archived mappings are available only when a permitted user explicitly asks (Show archived skills, or include_archived=true in the API). They are returned separately from active mappings and are read-only. | 4 | Run archive and restore for each actor and check default query and history |
| AR-05 | Archiving requires a reason category (End of life, Replaced by successor, Regulation change, No demand) and a free-text reason. The system records the date and the user. | 4 | Run archive and restore for each actor and check default query and history |
| AR-06 | Only Published mappings can be archived. Draft mappings are withdrawn. | 4 | Run archive and restore for each actor and check default query and history |
| AR-07 | If a role would have no active mappings left, the system warns the curator and asks for confirmation. The warning is a soft block. | 4 | Run archive and restore for each actor and check default query and history |
| AR-08 | Archiving sets the requirement type to Legacy only and keeps the last required level and importance as history. | 4 | Run archive and restore for each actor and check default query and history |
| AR-09 | A curator can restore an archived mapping. It returns as Active with the same Pixel ID, trend Declining, requirement type Optional and a review flag. These defaults are proposed. | 4 | Run archive and restore for each actor and check default query and history |
| AR-10 | Every archive and restore writes an append-only event: Pixel ID, action, user, time, reason, previous trend and previous values. | 4 | Run archive and restore for each actor and check default query and history |
| AR-11 | A skill with no active mappings is shown as Archived (all roles) in the library and hidden from pickers by default (Section 7.8). | 4 | Run archive and restore for each actor and check default query and history |
| AR-12 | Archive and restore follow the approval policy in Section 10.6. | 4 | Run archive and restore for each actor and check default query and history |
| AR-13 | An archive export produces a separate file on request, for permitted users only. The request is logged. | 4 | Run archive and restore for each actor and check default query and history |
| AR-14 | Counts show active mappings. A dashboard or role page may show an optional +N archived indicator. | 4 | Run archive and restore for each actor and check default query and history |
| AR-15 | Archiving applies the downstream effects in Section 8.11. | 4 | Run archive and restore for each actor and check default query and history |
| AR-16 | Evolution suggestions may propose archiving a mapping. They create a Draft only and never archive automatically (Section 22.9). | 4 | Run archive and restore for each actor and check default query and history |
| CM-01 | Administrators can create, edit, publish and archive career paths, subject to the governance workflow in Module 6. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-02 | A path may only connect published roles. Archiving a role flags all paths that use it for review. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-03 | Paths are directional and are not created automatically as reverse pairs. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-04 | The system suggests candidate paths from skill overlap and level change. Suggestions are reviewable and never become paths until approved. Path suggestions can also target projected future roles (RE-11). [v1.2] | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-05 | Any user may compare any two published roles they have permission to view, whether or not a defined path exists. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-06 | The comparison view lists each skill with source level, target level, difference and whether the skill is shared or new. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-07 | Thresholds are stored as versioned company settings. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-08 | Employees can add, change and remove aspirations at any time. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-09 | Employees see the comparison and gaps for their own aspirations without manager involvement. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-10 | Managers see an employee’s aspirations only after the employee chooses to share them (Section 27). | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-11 | If no defined path exists between the current role and an aspiration, the system still shows the skill comparison, labels the move “No defined path” and prompts the employee to discuss it with their manager. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-12 | Readiness is calculated for each employee and aspiration and recalculated when assessments or role requirements change. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-13 | Self-assessed levels are shown but clearly marked. A company setting decides whether they count toward readiness. The default is that they do not count until validated. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-14 | The detail view shows, per target skill, the required level, the employee’s level, the gap and the assessment type and date. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-15 | The gap list can be sent to Development Planning (Module 11) as proposed activities. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| CM-16 | Any change of role, level or track is recorded as an approved decision by an authorised person. Readiness never changes a person’s role. | 12 | Exercise governed role comparison, aspiration permissions and readiness explanation |
| FR-001 | Organisation registration and management | 1 | Run module acceptance and inspect persisted results using the module's test references |
| FR-002 | Department and hierarchy management | 1 | Run module acceptance and inspect persisted results using the module's test references |
| FR-003 | Job family management | 2 | Run module acceptance and inspect persisted results using the module's test references |
| FR-004 | Job role creation and editing | 2 | Run module acceptance and inspect persisted results using the module's test references |
| FR-005 | Job description upload and extraction | 2a | Run module acceptance and inspect persisted results using the module's test references |
| FR-006 | Master skill library | 3 | Run module acceptance and inspect persisted results using the module's test references |
| FR-007 | Skill categories and relationships | 3 | Run module acceptance and inspect persisted results using the module's test references |
| FR-008 | Role-skill mapping | 4 | Run module acceptance and inspect persisted results using the module's test references |
| FR-009 | Proficiency level management | 5 | Run module acceptance and inspect persisted results using the module's test references |
| FR-010 | Role and skill approval workflow | 6 | Run module acceptance and inspect persisted results using the module's test references |
| FR-011 | Version history and audit logs | 6 | Run module acceptance and inspect persisted results using the module's test references |
| FR-012 | Employee import and management | 7 | Run module acceptance and inspect persisted results using the module's test references |
| FR-013 | Employee skill profiles | 8 | Run module acceptance and inspect persisted results using the module's test references |
| FR-014 | Skill self-assessment | 9 | Run module acceptance and inspect persisted results using the module's test references |
| FR-015 | Manager assessment | 9 | Run module acceptance and inspect persisted results using the module's test references |
| FR-016 | Skill gap calculation | 10 | Run module acceptance and inspect persisted results using the module's test references |
| FR-017 | Team and company skill matrix | 13 | Run module acceptance and inspect persisted results using the module's test references |
| FR-018 | Workforce dashboard | 13 | Run module acceptance and inspect persisted results using the module's test references |
| FR-019 | Development plans | 11 | Run module acceptance and inspect persisted results using the module's test references |
| FR-020 | Career pathways (refined and expanded by CM-01 to CM-16) | 12 | Run module acceptance and inspect persisted results using the module's test references |
| FR-021 | External industry frameworks | 14 | Run module acceptance and inspect persisted results using the module's test references |
| FR-022 | AI-assisted role and skill suggestions | 15 | Run module acceptance and inspect persisted results using the module's test references |
| FR-023 | Advanced AI recommendations | 15 | Run module acceptance and inspect persisted results using the module's test references |
| FR-024 | HRMS and LMS integrations | HRMS/LMS | Run module acceptance and inspect persisted results using the module's test references |
| PX-01 | Every role-skill mapping has exactly one Pixel ID. It replaces the separate mapping and framework identifiers in screens, APIs, exports, approvals and logs. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| PX-02 | Format PX-<role_id>-<skill_id>, for example PX-R001-S001. The system generates it. A role can map to a skill only once, so the pair, and therefore the Pixel ID, is unique within an organisation. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| PX-03 | A Pixel ID never changes: not on archive, not on restore, not when a role or skill is renamed, not when a new version of the mapping is approved. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| PX-04 | A role’s framework is the set of Pixel IDs with the same role_id. No separate framework identifier exists. Code groups by the role_id column and does not parse the ID text. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| PX-05 | Search and filters accept a Pixel ID. Exports place the Pixel ID in the first column. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| PX-06 | A read-only crosswalk keeps retired identifiers (the sample uses RS and FWR) so that imported files and saved references still resolve to a Pixel ID for one release cycle. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| PX-07 | Approval records, audit events, AI suggestions and evolution suggestions refer to mappings by Pixel ID. | 4 | Compare stored ID, crosswalk, export and audit across rename and lifecycle |
| RE-01 | Store each evidence item with its source, date, link, licence, a short summary written in the platform’s own words, and the skill or role it relates to | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-02 | Accept evidence from company data, licensed datasets, public skill frameworks, published outlook reports and expert input. Web scraping is out of scope for v1 | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-03 | Map evidence terms to the skill library using synonyms. Unmapped terms are flagged as candidate new skills | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-04 | Show the age of each evidence item and flag items older than the freshness window (default 12 months) | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-05 | Classify each library skill as Emerging, Growing, Stable or Declining for each horizon, with score, confidence and evidence | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-06 | Propose candidate new skills to the skill library flow (UC-08), never adding them directly | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-07 | Show company exposure for each skill: roles, employees and planned headcount that depend on it | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-08 | For each Published role, produce a projected role profile per horizon: skills to add or remove, level changes, requirement-type changes | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-09 | Assign an evolution type (Evolving, Split, Merge, Rename, Emerging, Declining) with the reasons | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-10 | Suggest candidate future roles, each with a projected skill profile, and compare each to today’s role using the Section 16.4 metrics | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-11 | Suggest career paths from today’s role to the candidate future roles | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-12 | Every suggestion is a record with a status: Suggested, In expert review, Accepted, Edited and accepted, Deferred, Rejected, plus reviewer and reason | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-13 | Expert review step: assign reviewers by job family and record agreement or dissent | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-14 | Accepting a suggestion creates Draft items only (role version, new role, skill change, career path). Nothing is published automatically | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-15 | Every suggestion is explainable: evidence, scores, assumptions and what would change it | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-16 | Impact analysis: employees whose gaps would increase against a projected profile, level points to close, most affected skills, indicative development demand. Aggregated by default, groups under five suppressed | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-17 | Propose skill growth adjustments for workforce planning from skill trends, subject to approval | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-18 | Employees see future-ready skills for their role and suggested development actions. Private to the employee by default | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-19 | Scheduled refresh (default quarterly) re-scores trends and flags suggestions whose evidence has changed | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-20 | Works without AI. Manual evidence entry and expert ratings alone must produce trends. AI only helps extract signals and draft explanations | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-21 | Audit log for every suggestion and decision. Record the AI model and version where AI is used | 18 | Trace a licensed evidence item through expert review and Draft publication |
| RE-22 | Wording uses “evolving” and “future-ready”, never “at risk” or “replaced”. No individual-level prediction of job loss | 18 | Trace a licensed evidence item through expert review and Draft publication |
| SA-01 | The mapping import accepts the sample columns and validates them (levels 1 to 5, known trend, required fields). | 4 | Compare a migrated disposable import against workbook rows and crosswalk |
| SA-02 | Imported trends are stored with Evidence status Unverified until reviewed. | 4 | Compare a migrated disposable import against workbook rows and crosswalk |
| SA-03 | Imported rows with trend Archived load as Archived. A row without a reason is rejected or flagged. | 4 | Compare a migrated disposable import against workbook rows and crosswalk |
| SA-04 | An import reconciliation report shows active, archived and total counts, duplicate Pixel IDs and unmapped skills, matching the Summary sheet of the sample. | 4 | Compare a migrated disposable import against workbook rows and crosswalk |
| SA-05 | A configurable table maps sample trend labels to Module 18 labels. | 4 | Compare a migrated disposable import against workbook rows and crosswalk |
| WP-01 | Versioned planning assumption sets | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-02 | Workforce plans with role-level inputs | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-03 | Role-level supply and demand calculation (Section 21.3) | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-04 | Skill demand outlook and risk rating (Section 21.4) | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-05 | Data quality safeguards and low-confidence flags | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-06 | Plan snapshots, approval and export | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-07 | Scenario modelling | 17 | Recompute saved plan outputs and check snapshot, approval and export |
| WP-08 | AI-suggested growth adjustments and explanations | 17 | Recompute saved plan outputs and check snapshot, approval and export |
