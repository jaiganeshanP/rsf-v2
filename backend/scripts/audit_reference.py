"""Non-mutating workbook, route and PostgreSQL reconciliation for the audit."""
import hashlib, json
from pathlib import Path
from collections import Counter
from dataclasses import asdict
from openpyxl import load_workbook
from sqlalchemy import select, func, inspect, text
from app.database import SessionLocal, engine
from app.models import Company,Department,JobRole,Skill,RoleSkillMapping,PixelIdCrosswalk,ProficiencyLevel
from app.main import app
root=Path(__file__).resolve().parents[2]
path=root/'backend/data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx'
wb=load_workbook(path,read_only=True,data_only=True)
def rows(sheet):
    values=iter(wb[sheet].values);headers=next(values)
    return [dict(zip(headers,row)) for row in values if any(x is not None for x in row)]
sheets={name:rows(name) for name in ['Companies','Departments','Job_Roles','Skills_Library','Role_Skill_Framework','Archived_Skills','Pixel_ID_Crosswalk','Proficiency_Levels']}
result={'reference_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'workbook_counts':{k:len(v) for k,v in sheets.items()},'workbook_headers':{k:list(v[0]) for k,v in sheets.items()},'reference_rows':sheets}
with SessionLocal() as db:
    result['database_counts']={model.__tablename__:db.scalar(select(func.count()).select_from(model)) for model in [Company,Department,JobRole,Skill,RoleSkillMapping,PixelIdCrosswalk,ProficiencyLevel]}
    result['database_mapping_counts']={'|'.join(str(v) for v in row[:-1]):row[-1] for row in db.execute(select(RoleSkillMapping.company_id,RoleSkillMapping.lifecycle_status,RoleSkillMapping.skill_trend,func.count()).group_by(RoleSkillMapping.company_id,RoleSkillMapping.lifecycle_status,RoleSkillMapping.skill_trend))}
    result['database_active_skills']=db.scalar(select(func.count(func.distinct(RoleSkillMapping.skill_id))).where(RoleSkillMapping.lifecycle_status=='Active'))
    result['mapping_duplicate_pairs']=list(map(list,db.execute(select(RoleSkillMapping.company_id,RoleSkillMapping.role_id,RoleSkillMapping.skill_id,func.count()).group_by(RoleSkillMapping.company_id,RoleSkillMapping.role_id,RoleSkillMapping.skill_id).having(func.count()>1))))
    result['role_cases']={rid:[{'pixel_id':m.pixel_id,'skill_id':m.skill_id,'level':m.required_level,'lifecycle':m.lifecycle_status,'trend':m.skill_trend} for m in db.scalars(select(RoleSkillMapping).where(RoleSkillMapping.role_id==rid))] for rid in ['R001','R031']}
    result['migration_versions']=list(db.scalars(text('SELECT version_num FROM alembic_version')))
    result['db_tables']=inspect(db.connection()).get_table_names()
    inspector=inspect(db.connection());violations=[];constraints={}
    for table in result['db_tables']:
        fks=inspector.get_foreign_keys(table);constraints[table]={'foreign_keys':fks,'unique':inspector.get_unique_constraints(table),'checks':inspector.get_check_constraints(table)}
        quote=db.get_bind().dialect.identifier_preparer.quote
        for fk in fks:
            child=fk['constrained_columns'];parent=fk['referred_columns'];target=fk['referred_table']
            predicate=' AND '.join(f'c.{quote(c)}=p.{quote(p)}' for c,p in zip(child,parent))
            present=' AND '.join(f'c.{quote(c)} IS NOT NULL' for c in child)
            sql=f'SELECT count(*) FROM {quote(table)} c WHERE {present} AND NOT EXISTS (SELECT 1 FROM {quote(target)} p WHERE {predicate})'
            count=db.scalar(text(sql))
            if count:violations.append({'table':table,'constraint':fk['name'],'orphans':count})
    result['foreign_key_violations']=violations;result['constraints']=constraints
result['api_routes']=[{'path':r.path,'methods':sorted(r.methods or []),'name':r.name} for r in app.routes if hasattr(r,'methods')]
result['frontend_routes']=sorted('/'+str(p.parent.relative_to(root/'frontend/src/app')) for p in (root/'frontend/src/app').rglob('page.tsx'))
print(json.dumps(result,default=str,indent=2))
