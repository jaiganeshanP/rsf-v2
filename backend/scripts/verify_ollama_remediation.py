"""Real local inference and API checks. Append drafts; never approve or edit existing records."""
import json
import time
from pathlib import Path

import httpx
from fastapi.testclient import TestClient
from sqlalchemy import inspect, select, text
from app.ai.provider import get_llm_provider, resolve_ai_config
from app.auth import create_access_token
from app.database import SessionLocal
from app.main import app
from app.models import GeneratedFramework, User, ValidatedRoleSkill

out=Path(__file__).resolve().parents[2]/'backend/docs/reports/ollama-remediation-20261119/live.json'
report={"configuration":{k:v for k,v in resolve_ai_config().items() if k!='api_key'},"checks":[]}
def save(): out.write_text(json.dumps(report,indent=2))
def check(name,status,**details):
    report['checks'].append(dict(name=name,result=status,**details));save();print(name,status,flush=True)
with SessionLocal() as db:
    names=['role_skill_mappings','assessment_attempts','skills','job_roles','generated_frameworks','validated_role_skills','framework_approvals']
    keys={name:inspect(db.bind).get_pk_constraint(name)['constrained_columns'][0] for name in names}
    limits={name: db.scalar(text(f'select max({keys[name]}) from {name}')) for name in names}
    def snapshot(db):
        return {name:db.scalar(text(f"select md5(coalesce(string_agg(md5(row_to_json(t)::text), '' order by md5(row_to_json(t)::text)), '')) from {name} t where {keys[name]} <= :maximum"),{'maximum':limits[name]}) for name in names}
    report['existing_digests_before']=snapshot(db)
    admin=db.scalar(select(User).where(User.role.in_(['super_admin','platform_admin']),User.is_active.is_(True)))
    headers={'Authorization':'Bearer '+create_access_token(admin)}
    report['counts_before']={name:db.scalar(text(f'select count(*) from {name}')) for name in names}
try:
    models=httpx.get('http://127.0.0.1:11434/api/tags',timeout=5).json()['models']
    check('installed_model','PASS' if any(m['name']=='qwen2.5:1.5b' for m in models) else 'FAIL',models=[m['name'] for m in models])
    start=time.monotonic();result=get_llm_provider().test_auth_and_minimal_response()
    check('real_minimal_invocation','PASS' if result['response_sample'] else 'FAIL',elapsed=round(time.monotonic()-start,2),model=result['model'],response=result['response_sample'])
except Exception as exc: check('real_minimal_invocation','FAIL',error_type=type(exc).__name__)
# Retain generated JSON for diagnosing real schema failures; never retain request headers.
from app.services import framework_generator
original_factory = framework_generator.get_llm_provider
def capturing_provider():
    provider = original_factory()
    invoke = provider._call_chat_completions
    def capture(system, user):
        parsed = invoke(system, user)
        report.setdefault("model_outputs", []).append({"role": json.loads(user)["job_role"], "parsed": parsed})
        save()
        return parsed
    provider._call_chat_completions = capture
    return provider
framework_generator.get_llm_provider = capturing_provider
with TestClient(app) as client:
    diagnostic=client.get('/api/v1/ai/diagnostic')
    check('safe_diagnostic','PASS' if diagnostic.status_code==200 and diagnostic.json()['provider']=='ollama' else 'FAIL',payload=diagnostic.json())
    response=client.post('/api/v1/frameworks/generate',json={'job_role':'foreman'},headers=headers)
    payload=response.json()
    check('foreman_ambiguity','PASS' if response.status_code==200 and payload.get('status')=='clarification_needed' and len(payload['clarification']['candidates'])==4 else 'FAIL',http_status=response.status_code,payload=payload)
    for name,request in [
        ('existing_approved_framework',dict(job_role='Financial Data Analyst',canonical_role_id='OFFICIAL-R001')),
        ('disambiguated_foreman',dict(job_role='foreman',industry='Industrial Manufacturing')),
        ('unknown_role_draft',dict(job_role='Subsea Acoustic Calibration Specialist')),
    ]:
        start=time.monotonic();response=client.post('/api/v1/frameworks/generate',json=request,headers=headers);payload=response.json()
        passed=response.status_code==200 and payload.get('status')=='ok' and bool(payload.get('framework'))
        if name!='existing_approved_framework':
            passed=passed and 5<=len(payload.get('framework',[]))<=7 and all(r['approval_id'] is None and r['validation_status']=='Needs Review' for r in payload.get('framework',[]))
        if name=='existing_approved_framework': passed=passed and all(r['approval_id'] is not None for r in payload.get('framework',[]))
        check(name,'PASS' if passed else 'FAIL',http_status=response.status_code,elapsed=round(time.monotonic()-start,2),payload=payload)
        if passed and name!='existing_approved_framework':
            pixel=payload['framework_pixel_id']
            with SessionLocal() as db:
                fw=db.scalar(select(GeneratedFramework).where(GeneratedFramework.pixel_id==pixel))
                skills=db.scalars(select(ValidatedRoleSkill).where(ValidatedRoleSkill.framework_pixel_id==pixel)).all()
                check(name+'_persistence','PASS' if fw and fw.approval_id is None and len(skills)==len(payload['framework']) and all(r.validation_status=='Needs Review' for r in skills) else 'FAIL',pixel_id=pixel,skill_count=len(skills))
            queue=client.get('/api/v1/admin/frameworks',headers=headers)
            check(name+'_review_queue','PASS' if queue.status_code==200 and any(r['pixel_id']==pixel and r['approval_status']=='Pending' for r in queue.json()) else 'FAIL',http_status=queue.status_code)
with SessionLocal() as db:
    report['existing_digests_after']=snapshot(db)
    report['counts_after']={name:db.scalar(text(f'select count(*) from {name}')) for name in names}
    check('existing_records_unchanged','PASS' if report['existing_digests_before']==report['existing_digests_after'] else 'FAIL')
save()
