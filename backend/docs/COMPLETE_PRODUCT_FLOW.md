# Complete product flow audit

This is a provisional transition inventory. The [module matrix](PRD_GAP_ANALYSIS.md) identifies the associated UI files, endpoints and tables. The [UAT results](UAT_EXECUTION_REPORT.md) record which transitions ran. Each row lists the authorization, validation, failure handling or history checks that remain material to release.

| Transition | Current path | Acceptance and evidence boundary |
|---|---|---|
| Platform administrator → organisation creation | `/admin` and independent `/signup` paths | Independent signup is distinct from provisioning an organisation as platform administrator. Verify provisioning authority, ownership and tenant audit. |
| Organisation → company login | `/login`, `/auth/login`, session identity | Verify whether the intended experience requires a company identifier at sign-in. Exercise wrong-company and disabled memberships. |
| Company → department and job architecture | `/org/manage`, `/org/departments`, `/org/roles` | Exercise parent scope, cycle rejection, role and family creation and actor history. |
| Architecture → canonical role search and classification | Home, `/roles/search`, `/roles/resolve` | Verify CHRO, CA, PM, unknown input, ID selection, unwanted cross-domain matches and stale classifications. |
| Classification → role-specific skill intelligence | `/frameworks/generate`, curated competencies and workbook mappings | Verify evidence and seniority for clinical, electrical and software occupations. Check unavailable evidence handling. |
| Evidence → master skill library | `/skills`, duplicate review, preview, confirm, rollback | Verify explicit catalog acceptance, permissions and globally shared versus organisation-specific records. |
| Library → role-skill mapping | Organisation role details and mapping proposals | Verify authorization, immutable Pixel ID, legacy lookup and no archive leakage. |
| Mapping → proficiency requirements | Role detail and L1–L5 competency API | Verify behavioral descriptors, level bounds and approved role-specific requirements. |
| Requirements → validation and approval → published framework | Admin decisions and organisation proposals | Verify manager proposal, HR approval, rejected state, published version identity and audit. Confirm downstream gaps use the published version. |
| Published role → employee profile | Employee preview, assessment history, evidence claims | Verify visibility by tenant and assigned team. Preserve provenance and distinguish claimed, inferred, assessed and validated levels. |
| Profile → assessment → manager validation | `/assessments`, `/manager`, competency validation | Verify practical evidence, submission errors, assessor assignment and history before using validation as official proficiency. |
| Manager validation → skill gaps | `/org/employees/{employee_id}/gaps/{role_id}` | Verify nonnegative difference, unassessed values, current/target requirements and exclusion of retired mappings from the default result. |
| Gaps → personalised learning | `/learning/tasks`, progress and learning history | Verify selection from measured gaps, exemption for already verified skills and separate learning and assessed proficiency records. |
| Learning → career mobility | `/mobility` and readiness endpoint | Verify target-role skill comparisons, private aspirations, configurable thresholds and recorded human decisions. |
| Mobility → workforce intelligence | `/intelligence` and planning service | Verify safe aggregation, permissions, saved assumptions and forecasts. The planning page communicates limited availability. |
| Intelligence → framework evolution | `/evolution` availability page and independent collection services | Evidence review, suggestion approval and downstream publication remain unverified as an integrated workflow. |
