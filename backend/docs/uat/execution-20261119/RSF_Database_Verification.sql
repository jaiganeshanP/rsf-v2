\set ON_ERROR_STOP on
BEGIN TRANSACTION READ ONLY;

-- TC01: 3 / 12 / 36 / 65 / 60 / 278 / 268 / 10 / 0 / 0.
SELECT (SELECT count(*) FROM companies) AS companies,
       (SELECT count(*) FROM departments) AS departments,
       (SELECT count(*) FROM job_roles) AS roles,
       (SELECT count(*) FROM skills) AS skills,
       (SELECT count(DISTINCT skill_id) FROM active_role_skill_mappings) AS active_skills,
       count(*) AS mappings,
       count(*) FILTER (WHERE lifecycle_status = 'Active') AS active_mappings,
       count(*) FILTER (WHERE lifecycle_status = 'Archived') AS archived_mappings,
       count(*) - count(DISTINCT pixel_id) AS duplicate_pixel_ids,
       (SELECT count(*) FROM active_role_skill_mappings
         WHERE lifecycle_status = 'Archived' OR skill_trend = 'Archived') AS archive_leaks
FROM role_skill_mappings;
SELECT count(*) AS separate_job_descriptions FROM market_job_postings;

-- TC02–04: bind the tenant from the authenticated actor when checking API SQL.
SELECT id, name FROM departments WHERE company_id = 'C001' ORDER BY id;
SELECT id, department_id, job_title FROM job_roles WHERE company_id = 'C001' ORDER BY id;
SELECT id FROM job_roles WHERE company_id = 'C001' AND id = 'R013';
SELECT pixel_id FROM role_skill_mappings WHERE company_id = 'C001' AND role_id = 'R013';
SELECT id, job_title, department_id FROM job_roles
WHERE company_id = 'C001' AND id IN ('R002', 'R004');

-- TC05–06: preserve inactive definitions and reserved identities.
SELECT s.id, s.name, s.definition,
       EXISTS (SELECT 1 FROM active_role_skill_mappings m WHERE m.skill_id = s.id) AS used_in_active_framework
FROM skills s
WHERE s.id IN ('S001','S053','S054','S055','S056','S057') OR s.name = 'SQL Querying'
ORDER BY s.id;
SELECT scope_key, normalized_term, skill_id FROM skill_identity_terms
WHERE normalized_term IN ('sql', 'sql querying') ORDER BY scope_key, normalized_term;
SELECT entity_id, actor_user_id, changed_at, reason, after_json->>'status' AS status
FROM data_change_history
WHERE entity_table = 'skill_library_requests' AND entity_id = 'S001'
  AND after_json->>'company_id' = 'C001' ORDER BY changed_at;

-- TC07–11: baseline and live lifecycle evidence.
SELECT role_id, lifecycle_status, count(*) FROM role_skill_mappings
WHERE role_id IN ('R001','R020','R026','R031') GROUP BY role_id, lifecycle_status ORDER BY 1,2;
SELECT m.pixel_id, s.name, m.lifecycle_status, m.requirement_type, m.importance, m.required_level,
       m.skill_trend, m.review_flag, m.archived_on, m.archive_reason_category, m.archive_reason
FROM role_skill_mappings m JOIN skills s ON s.id = m.skill_id
WHERE m.pixel_id IN ('PX-R001-S001','PX-R026-S049','PX-R031-S053','PX-R031-S055')
ORDER BY m.pixel_id;
SELECT pixel_id, action, actor_user_id, created_at, reason_category, reason,
       previous_requirement_type, previous_trend
FROM mapping_lifecycle_events WHERE pixel_id = 'PX-R026-S049' ORDER BY id;

SELECT pixel_id, status, authored_by, created_at, withdrawn_by, withdrawn_at
FROM mapping_drafts WHERE company_id = 'C002' AND pixel_id = 'PX-R020-S001' ORDER BY created_at;
SELECT count(*) AS draft_publication_leaks FROM active_role_skill_mappings
WHERE company_id = 'C002' AND pixel_id = 'PX-R020-S001';
SELECT entity_id, actor_user_id, changed_at, before_json->>'status' AS before_status,
       after_json->>'status' AS after_status, reason
FROM data_change_history
WHERE entity_table = 'mapping_drafts' AND after_json->>'pixel_id' = 'PX-R020-S001'
  AND after_json->>'company_id' = 'C002' ORDER BY changed_at;

-- TC12–13: published levels and approval provenance.
SELECT level, name, descriptor FROM proficiency_levels ORDER BY level;
SELECT pixel_id, required_level FROM active_role_skill_mappings WHERE pixel_id = 'PX-R001-S002';
SELECT id, status, before_json->>'required_level' AS before_level,
       proposed_json->>'required_level' AS proposed_level, requested_by, reviewed_by,
       created_at, reviewed_at, reason, review_reason
FROM mapping_change_proposals WHERE company_id = 'C001' AND pixel_id = 'PX-R001-S002'
ORDER BY created_at, id;

-- TC14–15: use E001 for the existing fixture. Substitute the created UAT employee ID when testing creation.
SELECT id, company_id, role_id FROM employees WHERE company_id = 'C001' AND id = 'E001';
SELECT skill_id, assessed_level, provenance, assessor_id, assessed_on, recorded_at
FROM employee_skill_assessments WHERE company_id = 'C001' AND employee_id = 'E001'
ORDER BY assessed_on, id;
SELECT m.pixel_id, m.required_level, a.assessed_level AS validated_level,
       CASE WHEN a.assessed_level IS NOT NULL THEN greatest(0, m.required_level - a.assessed_level) END AS gap
FROM active_role_skill_mappings m
LEFT JOIN LATERAL (
    SELECT assessed_level FROM employee_skill_assessments a
    WHERE a.company_id = m.company_id AND a.employee_id = 'E001'
      AND a.skill_id = m.skill_id AND a.provenance = 'Validated'
    ORDER BY assessed_on DESC, recorded_at DESC, id DESC LIMIT 1
) a ON true
WHERE m.company_id = 'C001' AND m.role_id = 'R001' ORDER BY m.pixel_id;

SELECT e.id, e.company_id, e.role_id, e.manager_id, a.skill_id, a.provenance,
       a.assessed_level, a.assessor_id, a.recorded_at
FROM employees e JOIN employee_skill_assessments a ON a.employee_id = e.id AND a.company_id = e.company_id
WHERE e.company_id = 'C001' AND e.email LIKE 'employee-uat-%@fixture.invalid'
ORDER BY e.id, a.recorded_at;

-- TC16: separate mapping inventory and privacy diagnostics.
SELECT skill_trend, count(*) FROM active_role_skill_mappings GROUP BY skill_trend ORDER BY 1;
SELECT c.id, c.name, c.industry,
       count(*) FILTER (WHERE m.lifecycle_status = 'Active') AS active,
       count(*) FILTER (WHERE m.lifecycle_status = 'Archived') AS archived
FROM companies c LEFT JOIN role_skill_mappings m ON m.company_id = c.id
GROUP BY c.id ORDER BY c.id;
SELECT d.id, count(e.id) AS group_size FROM departments d LEFT JOIN employees e
ON e.department_id = d.id AND e.company_id = d.company_id
WHERE d.company_id = 'C001' GROUP BY d.id HAVING count(e.id) < 5 ORDER BY d.id;

-- TC17–18: crosswalk, export reconciliation source and role pair.
SELECT x.old_role_skill_id, x.pixel_id, s.name FROM pixel_id_crosswalk x
JOIN role_skill_mappings m ON m.pixel_id = x.pixel_id
JOIN skills s ON s.id = m.skill_id
WHERE m.company_id = 'C001' AND (x.old_role_skill_id = 'RS0001' OR x.pixel_id = 'PX-R001-S001');
SELECT count(*) AS expected_finedge_export_rows FROM active_role_skill_mappings WHERE company_id = 'C001';
SELECT role_id, count(*) FROM active_role_skill_mappings
WHERE company_id = 'C001' AND role_id IN ('R001', 'R002') GROUP BY role_id ORDER BY role_id;
SELECT count(*) AS persisted_plans FROM workforce_plans WHERE company_id = 'C001';

ROLLBACK;
