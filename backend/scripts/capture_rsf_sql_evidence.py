"""Read-only PostgreSQL evidence; intentionally excludes credentials and names."""
import json
from pathlib import Path
from sqlalchemy import create_engine,text
root=Path(__file__).resolve().parents[2]
access=json.loads(Path('/private/tmp/rsf-sql-demo-access.json').read_text())
engine=create_engine(access['database_url'])
assert engine.dialect.name=='postgresql'
queries={
 'database':"SELECT current_database() AS database, version() AS version",
 'canonical_role_lookup':"SELECT c.canonical_role_id,c.job_role_id,r.job_title,r.company_id,r.career_level FROM canonical_role_references c JOIN job_roles r ON r.id=c.job_role_id WHERE r.id IN ('DEMO-JPY','DEMO-SPY') ORDER BY r.id",
 'approved_alias_lookup':"SELECT a.id AS alias_id,a.normalized_alias,a.canonical_role_id,r.canonical_title FROM role_aliases a JOIN role_abbreviation_mappings r USING(canonical_role_id) WHERE a.normalized_alias IN ('sr python dev','sde i','sde ii','swe') ORDER BY a.normalized_alias",
 'seniority_lookup':"SELECT s.code,s.name,s.rank,s.pathway,a.canonical_role_id FROM seniority_levels s LEFT JOIN role_seniority a ON a.seniority_code=s.code WHERE a.canonical_role_id IN (SELECT canonical_role_id FROM role_aliases WHERE normalized_alias='sr python dev') ORDER BY s.rank",
 'role_skill_requirements':"SELECT m.pixel_id,m.company_id,m.role_id,m.skill_id,s.name,m.required_level,p.name AS proficiency_name,p.descriptor,m.lifecycle_status,m.evidence_status FROM role_skill_mappings m JOIN skills s ON s.id=m.skill_id JOIN proficiency_levels p ON p.level=m.required_level WHERE m.role_id IN ('DEMO-JPY','DEMO-SPY') ORDER BY m.role_id,m.skill_id",
 'employee_skill_records':"SELECT assessment_uid,employee_id,skill_id,assessed_level,provenance,assessed_on,source_system,is_synthetic_demo FROM employee_skill_assessments WHERE employee_id='SQLDEMO-E001' ORDER BY recorded_at,id LIMIT 100",
 'target_skill_gap':"SELECT m.pixel_id,m.skill_id,m.required_level,a.assessed_level AS validated_level,CASE WHEN a.assessed_level IS NULL THEN NULL ELSE GREATEST(m.required_level-a.assessed_level,0) END AS gap FROM role_skill_mappings m LEFT JOIN LATERAL (SELECT assessed_level FROM employee_skill_assessments e WHERE e.employee_id='SQLDEMO-E001' AND e.skill_id=m.skill_id AND e.provenance IN ('Validated','Manager assessed') ORDER BY assessed_on DESC,recorded_at DESC,id DESC LIMIT 1) a ON true WHERE m.role_id='DEMO-SPY' AND m.lifecycle_status='Active' ORDER BY m.skill_id",
 'company_ownership':"SELECT r.id AS role_id,r.company_id,d.id AS department_id FROM job_roles r JOIN departments d ON d.id=r.department_id WHERE r.id IN ('DEMO-JPY','DEMO-SPY') UNION ALL SELECT u.role,u.company_id,NULL FROM users u WHERE u.email LIKE '%@sql-demo.invalid' ORDER BY 1",
 'saved_progression':"SELECT p.id AS plan_id,p.employee_id,p.target_role_id,i.skill_id,i.current_level,i.target_level,i.gap,i.status FROM learning_plans p JOIN learning_plan_items i ON i.plan_id=p.id WHERE p.employee_id='SQLDEMO-E001' ORDER BY p.created_at DESC,i.id LIMIT 100",
 'import_history':"SELECT batch_uid,dataset_type,filename,status,total_rows,valid_rows,error_rows,duplicate_rows,inserted_count,updated_count,committed_at FROM data_import_batches WHERE filename LIKE 'rsf-sql-demo%' ORDER BY id LIMIT 100",
 'resolution_audit':"SELECT id,query,status,canonical_role_id,resolution_json->>'canonical_role_id' AS response_canonical_role_id FROM role_resolution_audit WHERE query IN ('SR Python Dev','SDE I','SDE II') ORDER BY id DESC LIMIT 10",
 'saved_frameworks':"SELECT pixel_id,canonical_role_id,role_name,source_mode FROM generated_frameworks WHERE canonical_role_id='OFFICIAL-DEMO-SPY' ORDER BY id DESC LIMIT 10",
 'migration_head':"SELECT version_num FROM alembic_version",
}
evidence={'database_name':access['database_name'],'fixture_only':True,'queries':{}}
with engine.connect() as connection:
 with connection.begin():
  connection.execute(text('SET TRANSACTION READ ONLY'))
  for key,sql in queries.items():
   rows=[dict(row) for row in connection.execute(text(sql)).mappings()]
   evidence['queries'][key]={'sql':sql,'row_count':len(rows),'rows':rows}
folder=root/'backend/docs/reports/rsf-20261118/evidence'
(folder/'sql-demo-evidence.json').write_text(json.dumps(evidence,default=str,indent=2))
(folder/'sql-demo-queries.sql').write_text('-- All statements executed in a READ ONLY PostgreSQL transaction.\n\n'+'\n\n'.join('-- '+key+'\n'+sql+';' for key,sql in queries.items()))
print('Captured',len(queries),'read-only PostgreSQL queries; no credentials or personal names included')
