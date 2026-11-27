from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base,get_db
from app.auth import get_current_user
from app.main import app
from app.importer import run_import
from app.models import User,Employee,JobRole,RoleSkillMapping,DataChangeHistory,EmployeeSkillAssessment

@pytest.fixture()
def setup():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool);Base.metadata.create_all(engine)
    factory=sessionmaker(engine,expire_on_commit=False)
    with factory() as db:
        run_import(db,Path(__file__).resolve().parents[1]/'data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx')
        role=db.get(JobRole,'R001')
        db.add_all([Employee(id='M1',company_id='C001',department_id=role.department_id,role_id='R001',full_name='Manager',email='m@test'),Employee(id='E1',company_id='C001',department_id=role.department_id,role_id='R001',manager_id='M1',full_name='Employee',email='e@test')]);db.flush()
        users=[User(email=f'{r}{c}{e or "unassigned"}@test',full_name=r,hashed_password='unused',role=r,company_id=c,employee_id=e) for r,c,e in [('hr_admin','C001',None),('manager','C001','M1'),('employee','C001','E1'),('hr_admin','C002',None),('manager','C001',None)]]
        db.add_all(users);db.commit()
    selected=[users[0]]
    def database():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=database;app.dependency_overrides[get_current_user]=lambda:selected[0]
    try:yield TestClient(app),factory,users,selected
    finally:app.dependency_overrides.clear();engine.dispose()


def test_mapping_change_waits_for_approval_and_preserves_pixel_id(setup):
    client,factory,users,current=setup;current[0]=users[1]
    payload={'required_level':3,'requirement_type':'Mandatory','importance':'High','reason':'Review current role responsibilities'}
    r=client.post('/api/v1/org/mappings/PX-R001-S002/proposals',json=payload);assert r.status_code==200,r.text
    proposal=r.json()
    with factory() as db:assert db.get(RoleSkillMapping,'PX-R001-S002').required_level==4
    assert client.post(f'/api/v1/org/mapping-proposals/{proposal["id"]}/review',json={'approve':True,'reason':'Reviewed'}).status_code==403
    current[0]=users[3]
    assert client.post(f'/api/v1/org/mapping-proposals/{proposal["id"]}/review',json={'approve':True,'reason':'Reviewed'}).status_code==404
    current[0]=users[0]
    approved=client.post(f'/api/v1/org/mapping-proposals/{proposal["id"]}/review',json={'approve':True,'reason':'Approved by HR after review'})
    assert approved.status_code==200,approved.text
    with factory() as db:
        assert db.get(RoleSkillMapping,'PX-R001-S002').required_level==3
        events=list(db.scalars(select(DataChangeHistory).where(DataChangeHistory.entity_table=='role_skill_mappings')))
        assert events[-1].before_json['required_level']==4
        assert events[-1].after_json['required_level']==3
        assert events[-1].actor_user_id==users[0].id
    current[0]=users[2]
    assert client.get('/api/v1/org/mapping-proposals').status_code==403


def test_independent_organisation_onboarding_department_hierarchy_and_scope(setup):
    client,factory,users,current=setup
    signup=client.post('/api/v1/auth/signup',json={'company_name':'New Independent Company','industry':'Engineering','industry_domain':'Electrical','email':'owner@new.example','full_name':'Company Owner','password':'a-secure-test-password1!','role':'platform_admin'})
    assert signup.status_code==201,signup.text
    assert signup.json()['user']['role']=='org_admin'
    assert signup.json()['user']['company_id'] not in ('C001','C002','C003')
    with factory() as db:owner=db.get(User,signup.json()['user']['id'])
    current[0]=owner
    parent=client.post('/api/v1/org/departments',json={'name':'Engineering'});assert parent.status_code==200,parent.text
    child=client.post('/api/v1/org/departments',json={'name':'Power Systems','parent_department_id':parent.json()['id']});assert child.status_code==200,child.text
    assert len(client.get('/api/v1/org/departments').json())==2
    assert client.put(f'/api/v1/org/departments/{parent.json()["id"]}',json={'name':'Engineering','parent_department_id':child.json()['id']}).status_code==422
    assert client.post('/api/v1/org/members',json={'email':'hr@new.example','full_name':'New HR','password':'secure-password','role':'hr_admin'}).status_code==200
    assert client.post('/api/v1/org/members',json={'email':'evil@new.example','full_name':'Escalation','password':'secure-password','role':'platform_admin'}).status_code==422
    current[0]=users[0]
    assert client.get('/api/v1/org/departments?company_id='+owner.company_id).status_code==404
    with factory() as db:assert db.scalar(select(DataChangeHistory).where(DataChangeHistory.entity_table=='companies',DataChangeHistory.entity_id==owner.company_id))


def test_preview_denies_unassigned_manager_and_audits_permitted_access(setup):
    client,factory,users,current=setup
    current[0]=users[4]
    assert client.get('/api/v1/org/employees/E1/preview').status_code==403
    current[0]=users[0]
    with factory() as db:before=list(db.scalars(select(EmployeeSkillAssessment.id)))
    result=client.get('/api/v1/org/employees/E1/preview');assert result.status_code==200,result.text
    assert result.json()['read_only'] is True
    with factory() as db:
        assert list(db.scalars(select(EmployeeSkillAssessment.id)))==before
        assert db.scalar(select(DataChangeHistory).where(DataChangeHistory.entity_table=='employee_preview',DataChangeHistory.entity_id=='E1'))


def test_career_privacy_tenant_and_owner_checks(setup):
    from app.models import EmployeeCareerAspiration,CareerPath
    client,factory,users,current=setup
    with factory() as db:
        role=db.get(JobRole,'R013')
        db.add(Employee(id='E2',company_id='C002',department_id=role.department_id,role_id=role.id,full_name='Other tenant employee',email='other@tenant.test'));db.flush()
        db.add(EmployeeCareerAspiration(id='FOREIGN-ASP',employee_id='E2',target_role_id='R014',aspiration_type='PRIMARY',shared_with_manager=True));db.commit()
    current[0]=users[2]
    assert client.get('/api/v1/mobility/readiness/E2/R014').status_code==404
    assert client.post('/api/v1/mobility/aspirations/FOREIGN-ASP/share?shared=false').status_code==404
    assert client.delete('/api/v1/mobility/aspirations/FOREIGN-ASP').status_code==404
    assert client.get('/api/v1/intelligence/summary').status_code==403
    current[0]=users[0]
    assert client.put('/api/v1/mobility/settings?company_id=C002',json={'count_self_assessed':True}).status_code==404
    assert client.get('/api/v1/mobility/readiness/E1/R002').status_code==403
    allowed=client.get('/api/v1/mobility/readiness/E1/R002?reason=Authorised%20development%20review')
    assert allowed.status_code==200,allowed.text
    with factory() as db:assert db.scalar(select(DataChangeHistory).where(DataChangeHistory.entity_table=='career_information_access',DataChangeHistory.entity_id=='E1'))
    current[0]=users[1]
    assert client.get('/api/v1/mobility/readiness/E1/R002').status_code==403
    current[0]=users[2]
    aspiration=client.post('/api/v1/mobility/aspirations',json={'target_role_id':'R002','aspiration_type':'PRIMARY','shared_with_manager':False})
    assert aspiration.status_code==201,aspiration.text
    current[0]=users[1]
    assert client.get('/api/v1/mobility/aspirations?employee_id=E1').status_code==403
    current[0]=users[2]
    assert client.post(f'/api/v1/mobility/aspirations/{aspiration.json()["id"]}/share?shared=true').status_code==200
    current[0]=users[1]
    assert client.get('/api/v1/mobility/readiness/E1/R002').status_code==200


def test_generated_framework_detail_and_export_are_tenant_protected(setup):
    client,_,users,current=setup;current[0]=users[0]
    # get_optional_user requires real JWT, rather than the current-user override.
    from app.auth import create_access_token
    own={'Authorization':'Bearer '+create_access_token(users[0])}
    other={'Authorization':'Bearer '+create_access_token(users[3])}
    response=client.post('/api/v1/frameworks/generate',headers=own,json={'job_role':'Financial Data Analyst'})
    assert response.status_code==200,response.text
    uid=response.json()['framework_pixel_id']
    assert client.get(f'/api/v1/frameworks/{uid}',headers=own).status_code==200
    assert client.get(f'/api/v1/frameworks/{uid}',headers=other).status_code==404
    assert client.get(f'/api/v1/frameworks/{uid}/export',headers=other).status_code==404
    assert client.get(f'/api/v1/frameworks/{uid}').status_code==404
    exported=client.get(f'/api/v1/frameworks/{uid}/export',headers=own)
    assert exported.status_code==200
    assert 'Canonical Role ID' in exported.text
    assert 'OFFICIAL-R001' in exported.text


def test_manager_assessment_is_assigned_team_only(setup):
    client,factory,users,current=setup
    current[0]=users[1]
    payload={"employee_id":"E1","skill_id":"S001","assessed_level":4,"provenance":"Validated","evidence":"Reviewed practical SQL work"}
    assert client.post("/api/v1/org/assessments",json=payload).status_code==201
    payload["employee_id"]="M1"
    assert client.post("/api/v1/org/assessments",json=payload).status_code==403
    current[0]=users[4];payload["employee_id"]="E1"
    assert client.post("/api/v1/org/assessments",json=payload).status_code==403


def test_assessment_review_queue_rejects_employee_and_unassigned_manager(setup):
    client,factory,users,current=setup
    current[0]=users[2]
    assert client.get("/api/v1/assessments/evaluations/pending").status_code==403
    current[0]=users[4]
    assert client.get("/api/v1/assessments/evaluations/pending").status_code==403


def test_public_search_and_generation_cannot_read_tenant_roles(setup):
    client,factory,users,current=setup
    from app.auth import get_optional_user
    app.dependency_overrides[get_optional_user]=lambda:None
    try:
        result=client.get("/api/v1/roles/search?q=Clinical%20Data%20Analyst").json()
        assert all(item.get("source")!="knowledge_base" for item in result["results"])
        # An explicit tenant ID cannot be used to bypass anonymous catalog scope.
        denied=client.post("/api/v1/frameworks/generate",json={"job_role":"Financial Data Analyst","canonical_role_id":"OFFICIAL-R001"})
        assert denied.status_code==404
        resolved=client.get("/api/v1/roles/resolve?q=Financial%20Data%20Analyst").json()
        assert resolved.get("canonical_role_id")!="OFFICIAL-R001"
    finally:app.dependency_overrides.pop(get_optional_user,None)
