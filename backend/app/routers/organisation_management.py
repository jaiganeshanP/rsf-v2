"""Organisation administration and non-destructive mapping review."""
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth import require_permission, get_scoped_company_id, hash_password, get_current_user
from app.database import get_db
from app.importer import compute_pixel_id
from app.models import Company,Department,DepartmentProfile,Employee,JobRole,User,RoleSkillMapping,MappingChangeProposal,MappingDraft,DataChangeHistory,Skill,SkillLibraryMetadata,EmployeeSkillAssessment,OrganisationIssue
from app.schemas import EmployeeCreateInput, EmployeeUpdateInput, EmployeeDeactivateInput, EmployeeDetailOut

router=APIRouter(prefix='/api/v1/org',tags=['organisation-management'])


def company_scope(user, company_id=None):
    scope=get_scoped_company_id(user)
    if scope and company_id and company_id!=scope: raise HTTPException(404,'Organisation not found')
    if not scope and not company_id: raise HTTPException(422,'Choose an organisation')
    return scope or company_id


def audit(db,user,table,uid,before,after,reason):
    db.add(DataChangeHistory(entity_table=table,entity_id=uid,change_type='create' if before is None else 'update',actor_user_id=user.id,before_json=before,after_json=after,reason=reason))


class DepartmentInput(BaseModel):
    name:str=Field(min_length=1,max_length=255)
    parent_department_id:str|None=None
    is_active:bool=True


@router.get('/departments')
def departments(company_id:str|None=None,user:User=Depends(require_permission('org:employees:read')),db:Session=Depends(get_db)):
    scope=get_scoped_company_id(user)
    query=select(Department)
    if scope or company_id:query=query.where(Department.company_id==company_scope(user,company_id))
    return [dict(id=d.id,name=d.name,company_id=d.company_id,parent_department_id=(db.get(DepartmentProfile,d.id).parent_department_id if db.get(DepartmentProfile,d.id) else None),is_active=db.get(DepartmentProfile,d.id).is_active if db.get(DepartmentProfile,d.id) else True) for d in db.scalars(query.order_by(Department.name))]


def save_department(db,user,payload,company_id=None,department_id=None):
    cid=company_scope(user,company_id)
    if not db.get(Company,cid):raise HTTPException(404,'Organisation not found')
    current=db.get(Department,department_id) if department_id else None
    if department_id and (not current or current.company_id!=cid):raise HTTPException(404,'Department not found')
    name=payload.name.strip()
    if not name:raise HTTPException(422,'Department name cannot be blank')
    duplicate=db.scalar(select(Department).where(Department.company_id==cid,func.lower(Department.name)==name.lower()))
    if duplicate and duplicate.id!=department_id:raise HTTPException(409,'Department already exists')
    parent=payload.parent_department_id;seen={department_id} if department_id else set()
    while parent:
        if parent in seen:raise HTTPException(422,'Department hierarchy cannot contain a cycle')
        seen.add(parent);record=db.get(Department,parent)
        if not record or record.company_id!=cid:raise HTTPException(404,'Parent department not found')
        profile=db.get(DepartmentProfile,parent);parent=profile.parent_department_id if profile else None
    before={'name':current.name} if current else None
    if not current:
        current=Department(id='D'+uuid4().hex[:24].upper(),company_id=cid,name=name);db.add(current);db.flush()
    current.name=name
    profile=db.get(DepartmentProfile,current.id)
    if not profile:profile=DepartmentProfile(department_id=current.id);db.add(profile)
    profile.parent_department_id=payload.parent_department_id;profile.is_active=payload.is_active
    audit(db,user,'departments',current.id,before,payload.model_dump(), 'Organisation department administration')
    db.commit();return dict(id=current.id,company_id=cid,**payload.model_dump())

@router.post('/departments')
def create_department(payload:DepartmentInput,company_id:str|None=None,user:User=Depends(require_permission('org:manage')),db:Session=Depends(get_db)):
    return save_department(db,user,payload,company_id)

@router.put('/departments/{department_id}')
def update_department(department_id:str,payload:DepartmentInput,company_id:str|None=None,user:User=Depends(require_permission('org:manage')),db:Session=Depends(get_db)):
    return save_department(db,user,payload,company_id,department_id)


class MemberInput(BaseModel):
    email:str=Field(min_length=5,max_length=255)
    full_name:str=Field(min_length=2,max_length=255)
    password:str=Field(min_length=8,max_length=128)
    role:str=Field(pattern='^(hr_admin|manager|employee)$')
    employee_id:str|None=None
    job_role_id: str | None = Field(default=None, max_length=32)
    manager_id: str | None = Field(default=None, max_length=32)

@router.post('/members')
def create_member(payload:MemberInput,company_id:str|None=None,user:User=Depends(require_permission('org:manage')),db:Session=Depends(get_db)):
    cid=company_scope(user,company_id)
    import re
    email=payload.email.strip().lower()
    full_name = payload.full_name.strip()
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email):raise HTTPException(422,'Invalid email')
    if len(full_name) < 2:
        raise HTTPException(422, "Full name must contain at least two characters")
    if db.scalar(select(User.id).where(User.email==email)):raise HTTPException(409,'Email already registered')
    employee_id = payload.employee_id
    profile = None
    if payload.job_role_id:
        if payload.role != "employee" or employee_id:
            raise HTTPException(422, "Choose a new employee profile or link an existing employee ID")
        job_role = db.scalar(select(JobRole).where(
            JobRole.id == payload.job_role_id, JobRole.company_id == cid,
        ))
        if not job_role:
            raise HTTPException(404, "Job role not found")
        department = db.get(DepartmentProfile, job_role.department_id)
        if department is not None and not department.is_active:
            raise HTTPException(422, "Select a job role in an active department")
        if payload.manager_id and not db.scalar(select(User.id).where(
            User.company_id == cid, User.employee_id == payload.manager_id,
            User.role == "manager", User.is_active.is_(True),
        ).limit(1)):
            raise HTTPException(404, "Active manager not found")
        employee_id = "E" + uuid4().hex[:24].upper()
        profile = Employee(
            id=employee_id, company_id=cid, department_id=job_role.department_id,
            role_id=job_role.id, manager_id=payload.manager_id, full_name=full_name,
            email=email, is_synthetic_demo=False,
        )
    elif payload.manager_id:
        raise HTTPException(422, "Manager assignment requires a new employee profile")
    elif employee_id:
        emp=db.get(Employee,employee_id)
        if not emp or emp.company_id!=cid:raise HTTPException(404,'Employee not found')
    member=User(email=email,full_name=full_name,hashed_password=hash_password(payload.password),role=payload.role,company_id=cid,employee_id=employee_id)
    try:
        if profile is not None:
            db.add(profile)
            db.flush()
            audit(db, user, "employees", profile.id, None, {
                "company_id": cid, "department_id": profile.department_id,
                "role_id": profile.role_id, "manager_id": profile.manager_id,
            }, "Organisation employee profile creation")
        db.add(member)
        db.flush()
        audit(db,user,'users',str(member.id),None,{'email':email,'role':member.role,'company_id':cid},'Organisation account creation')
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "An account or employee profile with this email already exists") from exc
    try:
        from app.services.email.workflows import send_invitation_email
        cname = db.scalar(select(Company.name).where(Company.id == cid)) or "Your Organisation"
        send_invitation_email(
            db,
            recipient_email=email,
            full_name=full_name,
            role=payload.role,
            company_name=cname,
            inviter_name=user.full_name or user.email,
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        import logging
        logging.getLogger("app.org").warning("Could not dispatch member invitation email: %s", exc)
    return {'id':member.id,'email':email,'role':member.role,'company_id':cid,'employee_id':employee_id}


# ---------------------------------------------------------------------------
# M07 Employee Lifecycle Endpoints (FR-012, TC14)
# ---------------------------------------------------------------------------

@router.post('/employees', response_model=EmployeeDetailOut, status_code=201)
def create_employee_lifecycle(
    payload: EmployeeCreateInput,
    company_id: str | None = None,
    user: User = Depends(require_permission('org:manage')),
    db: Session = Depends(get_db),
):
    cid = company_scope(user, company_id)
    if not db.get(Company, cid):
        raise HTTPException(404, 'Organisation not found')
    email = payload.email.strip().lower()
    full_name = payload.full_name.strip()
    if len(full_name) < 2:
        raise HTTPException(422, "Full name must contain at least two characters")
    if db.scalar(select(Employee.id).where(Employee.company_id == cid, func.lower(Employee.email) == email)):
        raise HTTPException(409, "Employee with this email already exists in organisation")

    job_role = db.scalar(select(JobRole).where(JobRole.id == payload.role_id, JobRole.company_id == cid))
    if not job_role:
        raise HTTPException(404, "Job role not found in this organisation")

    dept = db.get(Department, payload.department_id)
    if not dept or dept.company_id != cid:
        raise HTTPException(404, "Department not found in this organisation")
    dept_profile = db.get(DepartmentProfile, dept.id)
    if dept_profile and not dept_profile.is_active:
        raise HTTPException(422, "Cannot assign employee to an inactive department")

    mgr_user = None
    if payload.manager_id:
        mgr = db.scalar(select(Employee).where(Employee.id == payload.manager_id, Employee.company_id == cid))
        if not mgr:
            raise HTTPException(404, "Manager employee record not found")
        mgr_user = db.scalar(select(User).where(User.employee_id == mgr.id, User.is_active.is_(True)))

    employee_id = "E" + uuid4().hex[:24].upper()
    emp = Employee(
        id=employee_id,
        company_id=cid,
        department_id=dept.id,
        role_id=job_role.id,
        manager_id=payload.manager_id,
        full_name=full_name,
        email=email,
        is_synthetic_demo=False,
    )
    db.add(emp)
    db.flush()

    # Optional account creation
    if payload.create_account and payload.initial_password:
        if db.scalar(select(User.id).where(User.email == email)):
            raise HTTPException(409, "A user account with this email already exists")
        new_user = User(
            email=email,
            full_name=full_name,
            hashed_password=hash_password(payload.initial_password),
            role=payload.role,
            company_id=cid,
            employee_id=employee_id,
            is_active=True,
        )
        db.add(new_user)
        db.flush()

    audit(db, user, "employees", emp.id, None, {
        "company_id": cid, "department_id": emp.department_id,
        "role_id": emp.role_id, "manager_id": emp.manager_id, "full_name": emp.full_name,
    }, "Employee onboarding lifecycle")

    db.commit()
    return EmployeeDetailOut(
        employee_id=emp.id,
        full_name=emp.full_name,
        email=emp.email,
        company_id=emp.company_id,
        department_id=emp.department_id,
        department_name=dept.name,
        role_id=emp.role_id,
        role_title=job_role.job_title,
        manager_id=emp.manager_id,
        manager_name=mgr_user.full_name if mgr_user else emp.manager_id,
        is_synthetic_demo=emp.is_synthetic_demo,
        is_active=True,
        assessment_count=0,
        created_at=emp.created_at.isoformat() if emp.created_at else datetime.now(timezone.utc).isoformat(),
    )


@router.get('/employees/{employee_id}', response_model=EmployeeDetailOut)
def get_employee_detail(
    employee_id: str,
    user: User = Depends(require_permission('org:employees:read')),
    db: Session = Depends(get_db),
):
    cid = get_scoped_company_id(user)
    emp = db.get(Employee, employee_id)
    if not emp or (cid and emp.company_id != cid):
        raise HTTPException(404, "Employee not found")

    role = db.get(JobRole, emp.role_id)
    dept = db.get(Department, emp.department_id)
    mgr_user = db.scalar(select(User).where(User.employee_id == emp.manager_id)) if emp.manager_id else None
    user_rec = db.scalar(select(User).where(User.employee_id == emp.id))
    assessment_count = db.scalar(select(func.count(EmployeeSkillAssessment.id)).where(EmployeeSkillAssessment.employee_id == emp.id)) or 0

    return EmployeeDetailOut(
        employee_id=emp.id,
        full_name=emp.full_name,
        email=emp.email,
        company_id=emp.company_id,
        department_id=emp.department_id,
        department_name=dept.name if dept else emp.department_id,
        role_id=emp.role_id,
        role_title=role.job_title if role else emp.role_id,
        manager_id=emp.manager_id,
        manager_name=mgr_user.full_name if mgr_user else emp.manager_id,
        is_synthetic_demo=emp.is_synthetic_demo,
        is_active=user_rec.is_active if user_rec is not None else True,
        assessment_count=assessment_count,
        created_at=emp.created_at.isoformat() if emp.created_at else datetime.now(timezone.utc).isoformat(),
    )


@router.put('/employees/{employee_id}', response_model=EmployeeDetailOut)
def update_employee_lifecycle(
    employee_id: str,
    payload: EmployeeUpdateInput,
    user: User = Depends(require_permission('org:manage')),
    db: Session = Depends(get_db),
):
    cid = get_scoped_company_id(user)
    emp = db.scalar(select(Employee).where(Employee.id == employee_id).with_for_update())
    if not emp or (cid and emp.company_id != cid):
        raise HTTPException(404, "Employee not found")

    before = {
        "full_name": emp.full_name,
        "email": emp.email,
        "department_id": emp.department_id,
        "role_id": emp.role_id,
        "manager_id": emp.manager_id,
    }

    if payload.full_name is not None:
        full_name = payload.full_name.strip()
        if len(full_name) < 2:
            raise HTTPException(422, "Full name must contain at least two characters")
        emp.full_name = full_name

    if payload.email is not None:
        email = payload.email.strip().lower()
        duplicate = db.scalar(select(Employee.id).where(
            Employee.company_id == emp.company_id,
            func.lower(Employee.email) == email,
            Employee.id != emp.id,
        ))
        if duplicate:
            raise HTTPException(409, "Email already used by another employee")
        emp.email = email

    # Department transfer
    if payload.department_id is not None and payload.department_id != emp.department_id:
        dept = db.get(Department, payload.department_id)
        if not dept or dept.company_id != emp.company_id:
            raise HTTPException(404, "Target department not found in this organisation")
        dept_profile = db.get(DepartmentProfile, dept.id)
        if dept_profile and not dept_profile.is_active:
            raise HTTPException(422, "Cannot transfer employee to an inactive department")
        emp.department_id = dept.id

    # Job role change
    if payload.role_id is not None and payload.role_id != emp.role_id:
        role = db.scalar(select(JobRole).where(JobRole.id == payload.role_id, JobRole.company_id == emp.company_id))
        if not role:
            raise HTTPException(404, "Target job role not found in this organisation")
        emp.role_id = role.id

    # Manager reassignment
    if payload.manager_id is not None:
        if payload.manager_id == "":
            emp.manager_id = None
        else:
            if payload.manager_id == emp.id:
                raise HTTPException(422, "An employee cannot be their own manager")
            mgr = db.scalar(select(Employee).where(Employee.id == payload.manager_id, Employee.company_id == emp.company_id))
            if not mgr:
                raise HTTPException(404, "Manager employee record not found")
            emp.manager_id = mgr.id

    # Also update linked user record if email or name changed
    linked_user = db.scalar(select(User).where(User.employee_id == emp.id))
    if linked_user:
        linked_user.full_name = emp.full_name
        linked_user.email = emp.email

    after = {
        "full_name": emp.full_name,
        "email": emp.email,
        "department_id": emp.department_id,
        "role_id": emp.role_id,
        "manager_id": emp.manager_id,
    }

    audit(db, user, "employees", emp.id, before, after, payload.reason)
    db.commit()

    role = db.get(JobRole, emp.role_id)
    dept = db.get(Department, emp.department_id)
    mgr_user = db.scalar(select(User).where(User.employee_id == emp.manager_id)) if emp.manager_id else None
    assessment_count = db.scalar(select(func.count(EmployeeSkillAssessment.id)).where(EmployeeSkillAssessment.employee_id == emp.id)) or 0

    return EmployeeDetailOut(
        employee_id=emp.id,
        full_name=emp.full_name,
        email=emp.email,
        company_id=emp.company_id,
        department_id=emp.department_id,
        department_name=dept.name if dept else emp.department_id,
        role_id=emp.role_id,
        role_title=role.job_title if role else emp.role_id,
        manager_id=emp.manager_id,
        manager_name=mgr_user.full_name if mgr_user else emp.manager_id,
        is_synthetic_demo=emp.is_synthetic_demo,
        is_active=linked_user.is_active if linked_user is not None else True,
        assessment_count=assessment_count,
        created_at=emp.created_at.isoformat() if emp.created_at else datetime.now(timezone.utc).isoformat(),
    )


@router.post('/employees/{employee_id}/deactivate', response_model=dict)
def deactivate_employee_lifecycle(
    employee_id: str,
    payload: EmployeeDeactivateInput = EmployeeDeactivateInput(),
    user: User = Depends(require_permission('org:manage')),
    db: Session = Depends(get_db),
):
    cid = get_scoped_company_id(user)
    emp = db.scalar(select(Employee).where(Employee.id == employee_id).with_for_update())
    if not emp or (cid and emp.company_id != cid):
        raise HTTPException(404, "Employee not found")

    linked_user = db.scalar(select(User).where(User.employee_id == emp.id).with_for_update())
    was_active = linked_user.is_active if linked_user else True
    if linked_user:
        linked_user.is_active = False

    audit(db, user, "employees", emp.id, {"is_active": was_active}, {"is_active": False}, payload.reason)
    db.commit()

    return {
        "employee_id": emp.id,
        "status": "Deactivated",
        "message": f"Employee {emp.full_name} deactivated successfully. Historical assessments and framework mappings are preserved.",
        "assessments_preserved": True,
    }


class MappingInput(BaseModel):
    required_level:int=Field(ge=1,le=5)
    requirement_type:str=Field(pattern='^(Mandatory|Preferred|Optional|Developmental)$')
    importance:str=Field(pattern='^(Critical|High|Medium|Low)$')
    reason:str=Field(min_length=3,max_length=2000)


class MappingDraftInput(MappingInput):
    role_id: str = Field(min_length=1, max_length=32)
    skill_id: str = Field(min_length=1, max_length=32)


def draft_scope(db, user):
    query = select(MappingDraft)
    scope = get_scoped_company_id(user)
    if scope is not None:
        query = query.where(MappingDraft.company_id == scope)
    if user.role == "manager":
        if not user.employee_id:
            return query.where(False)
        team_roles = select(Employee.role_id).where(
            Employee.manager_id == user.employee_id, Employee.company_id == scope,
        )
        query = query.where(MappingDraft.role_id.in_(team_roles))
    return query


def draft_response(draft: MappingDraft):
    return {
        "id": draft.id, "pixel_id": draft.pixel_id, "company_id": draft.company_id,
        "role_id": draft.role_id, "skill_id": draft.skill_id, "status": draft.status,
        "required_level": draft.required_level, "requirement_type": draft.requirement_type,
        "importance": draft.importance, "reason": draft.reason,
        "authored_by": draft.authored_by, "created_at": draft.created_at,
        "withdrawn_by": draft.withdrawn_by, "withdrawn_at": draft.withdrawn_at,
    }


@router.get("/mapping-drafts")
def list_mapping_drafts(
    user: User = Depends(require_permission("mapping:propose")),
    db: Session = Depends(get_db),
):
    drafts = db.scalars(draft_scope(db, user).order_by(MappingDraft.created_at.desc(), MappingDraft.id).limit(100))
    return [draft_response(draft) for draft in drafts]


@router.post("/mapping-drafts", status_code=201)
def create_mapping_draft(
    payload: MappingDraftInput,
    user: User = Depends(require_permission("mapping:propose")),
    db: Session = Depends(get_db),
):
    role = db.get(JobRole, payload.role_id)
    scope = get_scoped_company_id(user)
    if not role or (scope and role.company_id != scope):
        raise HTTPException(404, "Job role not found")
    if user.role == "manager" and (not user.employee_id or not db.scalar(select(Employee.id).where(
        Employee.manager_id == user.employee_id, Employee.company_id == scope, Employee.role_id == role.id,
    ).limit(1))):
        raise HTTPException(403, "Only mappings for your assigned team roles may be drafted")

    skill = db.get(Skill, payload.skill_id)
    meta = db.get(SkillLibraryMetadata, payload.skill_id) if skill else None
    if not skill or (meta and meta.company_id and meta.company_id != role.company_id):
        raise HTTPException(404, "Skill not found for this organisation")
    if meta and (meta.details or {}).get("library_archived"):
        raise HTTPException(422, "Choose a skill that has not been archived in the library")
    pixel_id = compute_pixel_id(role.id, skill.id)
    if len(pixel_id) > 64:
        raise HTTPException(422, "The role and skill IDs exceed the supported Pixel ID length")
    if db.get(RoleSkillMapping, pixel_id):
        raise HTTPException(409, "This role and skill already have a mapping. Use mapping review or restore.")
    if len(payload.reason.strip()) < 3:
        raise HTTPException(422, "Enter a reason for the draft")

    draft = MappingDraft(
        id=uuid4().hex, pixel_id=pixel_id, company_id=role.company_id, authored_by=user.id,
        **payload.model_dump(exclude={"reason"}), reason=payload.reason.strip(),
    )
    db.add(draft)
    try:
        db.flush()
        audit(db, user, "mapping_drafts", draft.id, None, {
            "pixel_id": pixel_id, "status": "Draft", "company_id": role.company_id,
        }, draft.reason)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "A draft already exists for this mapping") from exc
    return draft_response(draft)


@router.post("/mapping-drafts/{draft_id}/withdraw")
def withdraw_mapping_draft(
    draft_id: str,
    user: User = Depends(require_permission("mapping:propose")),
    db: Session = Depends(get_db),
):
    draft = db.scalar(draft_scope(db, user).where(MappingDraft.id == draft_id).with_for_update())
    if not draft:
        raise HTTPException(404, "Mapping draft not found")
    if user.role == "manager" and draft.authored_by != user.id:
        raise HTTPException(403, "Only the author or an organisation reviewer can withdraw this draft")
    if draft.status != "Draft":
        raise HTTPException(409, "This draft has already been withdrawn")
    if db.scalar(select(MappingChangeProposal.id).where(MappingChangeProposal.draft_id == draft.id)):
        raise HTTPException(409, "Withdraw this draft through its import batch or request changes in review")
    draft.status = "Withdrawn"
    draft.withdrawn_by = user.id
    draft.withdrawn_at = datetime.now(timezone.utc)
    audit(db, user, "mapping_drafts", draft.id, {"status": "Draft"}, {
        "status": "Withdrawn", "pixel_id": draft.pixel_id, "company_id": draft.company_id,
    }, "Unpublished mapping draft withdrawn")
    db.commit()
    return draft_response(draft)


def mapping_scope(db,user,pixel_id):
    mapping=db.scalar(select(RoleSkillMapping).where(RoleSkillMapping.pixel_id==pixel_id).with_for_update())
    scope=get_scoped_company_id(user)
    if not mapping or (scope and mapping.company_id!=scope):raise HTTPException(404,'Mapping not found')
    if user.role=='manager':
        if not user.employee_id or not db.scalar(select(Employee.id).where(Employee.manager_id==user.employee_id,Employee.company_id==scope,Employee.role_id==mapping.role_id).limit(1)):
            raise HTTPException(403,'Only mappings for your assigned team roles may be proposed')
    return mapping


def snapshot(m):
    return {key:getattr(m,key) for key in ['required_level','requirement_type','importance','lifecycle_status']}


def proposal_out(p):
    batch_uid = p.import_batch.batch_uid if p.import_batch else None
    return dict(id=p.id,company_id=p.company_id,pixel_id=p.draft.pixel_id if p.draft else p.pixel_id,new_mapping=p.draft_id is not None,batch_uid=batch_uid,status=p.status,before=p.before_json,proposed=p.proposed_json,reason=p.reason,requested_by=p.requested_by,reviewed_by=p.reviewed_by,review_reason=p.review_reason)

@router.post('/mappings/{pixel_id}/proposals')
def propose_mapping(pixel_id:str,payload:MappingInput,user:User=Depends(require_permission('mapping:propose')),db:Session=Depends(get_db)):
    mapping=mapping_scope(db,user,pixel_id)
    if mapping.lifecycle_status!='Active':raise HTTPException(409,'Restore an archived mapping through its lifecycle workflow before editing requirements')
    proposed=payload.model_dump(exclude={'reason'})
    change=MappingChangeProposal(id='MC'+uuid4().hex[:26],company_id=mapping.company_id,pixel_id=pixel_id,requested_by=user.id,status='In Review',before_json=snapshot(mapping),proposed_json=proposed,reason=payload.reason.strip())
    db.add(change);audit(db,user,'mapping_change_proposals',change.id,None,proposal_out(change),'Mapping requirement submitted for review');db.commit();return proposal_out(change)

@router.get('/mapping-proposals')
def list_proposals(user:User=Depends(require_permission('mapping:propose')),db:Session=Depends(get_db),company_id:str|None=None,batch_uid:str|None=None):
    from app.models import DataImportBatch
    from sqlalchemy.orm import joinedload

    scope=get_scoped_company_id(user);q=select(MappingChangeProposal).order_by(MappingChangeProposal.created_at.desc())
    if scope:q=q.where(MappingChangeProposal.company_id==scope)
    if company_id:q=q.where(MappingChangeProposal.company_id==company_id)
    if user.role=='manager':q=q.where(MappingChangeProposal.requested_by==user.id)
    if batch_uid:
        batch = db.scalar(select(DataImportBatch).where(DataImportBatch.batch_uid == batch_uid))
        if not batch or batch.dataset_type not in {"role_skill_mappings", "company_framework"} or (scope and batch.company_id != scope):
            return []
        q = q.where(MappingChangeProposal.id.in_((batch.rollback_snapshot_json or {}).get("created_proposal_ids", [])))
    return [proposal_out(p) for p in db.scalars(q.options(
        joinedload(MappingChangeProposal.draft), joinedload(MappingChangeProposal.import_batch).load_only(DataImportBatch.batch_uid),
    ))]


@router.get("/mapping-proposals/{proposal_id}/import.csv")
def download_framework_review(proposal_id: str, user: User = Depends(require_permission("mapping:approve")),
                              db: Session = Depends(get_db)):
    from app.services.company_framework_import import COLUMNS
    from app.services.data_management import _serialize_rows

    change = db.get(MappingChangeProposal, proposal_id)
    scope = get_scoped_company_id(user)
    if not change or not change.import_batch or (scope and change.company_id != scope):
        raise HTTPException(404, "Company framework proposal not found")
    columns = [*COLUMNS, "action"]
    rows = []
    for staged in change.import_batch.parsed_rows_json:
        row = {**staged["_raw"], **{field: staged[field] for field in columns if field in staged}}
        rows.append({
            field: ("'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value)
            for field, value in row.items() if field in columns
        })
    data, mime_type = _serialize_rows(columns, rows, "csv")
    return Response(data, media_type=mime_type, headers={
        "Content-Disposition": f'attachment; filename="{change.import_batch.batch_uid}_review.csv"',
    })

class ReviewInput(BaseModel):
    approve:bool
    reason:str=Field(min_length=3,max_length=2000)


def create_published_mapping(db, user, role, skill_id, pixel_id, proposed, reason):
    if len(pixel_id) > 64:
        raise HTTPException(422, "The role and skill IDs exceed the supported Pixel ID length")
    mapping = RoleSkillMapping(
        pixel_id=pixel_id, company_id=role.company_id, department_id=role.department_id,
        role_id=role.id, skill_id=skill_id, industry=role.industry, **proposed,
        lifecycle_status="Active", skill_trend="Current", demand_direction="Unknown",
        observation_period="Not assessed", trend_rationale="Imported organisation requirement", confidence_score=0,
    )
    db.add(mapping)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Mapping was created concurrently or its references changed") from exc
    audit(db, user, "role_skill_mappings", pixel_id, None, snapshot(mapping), reason)


def review_new_mapping(db, user, change, payload):
    from sqlalchemy.exc import IntegrityError
    from app.services.data_management import scoped_mapping_target

    draft = db.scalar(select(MappingDraft).where(MappingDraft.id == change.draft_id).with_for_update())
    if not draft or draft.company_id != change.company_id or draft.status != "Draft":
        raise HTTPException(409, "Mapping draft changed since submission")
    if payload.approve:
        try:
            role, pixel_id, mapping = scoped_mapping_target(db, draft.company_id, draft.role_id, draft.skill_id, lock=True)
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        if mapping or pixel_id != draft.pixel_id:
            raise HTTPException(409, "Mapping already exists or its identity changed")
        create_published_mapping(db, user, role, draft.skill_id, pixel_id, change.proposed_json, payload.reason)
    draft.status = "Published" if payload.approve else "Changes Requested"
    audit(db, user, "mapping_drafts", draft.id, {"status": "Draft"}, {"status": draft.status}, payload.reason)


@router.post('/mapping-proposals/{proposal_id}/review')
def review_mapping(proposal_id:str,payload:ReviewInput,user:User=Depends(require_permission('mapping:approve')),db:Session=Depends(get_db)):
    change=db.scalar(select(MappingChangeProposal).where(MappingChangeProposal.id==proposal_id).with_for_update())
    scope=get_scoped_company_id(user)
    if not change or (scope and change.company_id!=scope):raise HTTPException(404,'Proposal not found')
    if change.status!='In Review':raise HTTPException(409,'Proposal has already been reviewed')
    if change.requested_by == user.id and user.role not in ('super_admin', 'platform_admin'):
        raise HTTPException(403, 'Maker-checker governance: You cannot approve your own change proposal')
    if change.import_batch_id:
        from app.auth import get_permissions_for_role
        from app.services.company_framework_import import publish_batch

        if not {"org:manage", "data_mgmt:write"}.issubset(get_permissions_for_role(user.role)):
            raise HTTPException(403, "Company framework review requires organisation and skill administration permissions")
        if not change.import_batch or change.import_batch.company_id != change.company_id:
            raise HTTPException(409, "Framework import organisation changed")
        if payload.approve:
            try:
                publish_batch(db, user, change.import_batch, payload.reason)
            except IntegrityError as exc:
                db.rollback()
                raise HTTPException(409, "Framework data changed concurrently. Upload the workbook again.") from exc
    elif change.draft_id:
        review_new_mapping(db, user, change, payload)
    else:
        mapping=mapping_scope(db,user,change.pixel_id)
        if snapshot(mapping)!=change.before_json:raise HTTPException(409,'Published requirements changed since submission; resubmit against the latest version')
        if payload.approve:
            before=snapshot(mapping)
            for key,value in change.proposed_json.items():setattr(mapping,key,value)
            mapping.version_id += 1
            audit(db,user,'role_skill_mappings',mapping.pixel_id,before,snapshot(mapping),f'Approved proposal {change.id}: {payload.reason}')
    change.status='Published' if payload.approve else 'Changes Requested';change.reviewed_by=user.id;change.review_reason=payload.reason;change.reviewed_at=datetime.now(timezone.utc)
    audit(db,user,'mapping_change_proposals',change.id,{'status':'In Review'},proposal_out(change),payload.reason)
    try:
        from app.services.email.workflows import send_approval_notification_email
        requester = db.get(User, change.requested_by)
        if requester and requester.email:
            send_approval_notification_email(
                db,
                recipient_email=requester.email,
                recipient_name=requester.full_name or "Colleague",
                title=f"Mapping Proposal for {proposal_out(change)['pixel_id'] or proposal_out(change)['batch_uid']}",
                status=change.status,
                action_url=(
                    f"/org/manage?batch_uid={change.import_batch.batch_uid}#mapping-review" if change.import_batch
                    else f"/org/manage?pixel_id={proposal_out(change)['pixel_id']}"
                ),
            )
    except Exception as exc:
        import logging
        logging.getLogger("app.org").warning("Could not dispatch proposal review email: %s", exc)
    db.commit();return proposal_out(change)


class RoleRenameInput(BaseModel):
    job_title: str = Field(min_length=2, max_length=255)
    reason: str = Field(min_length=3, max_length=2000)
    version: int | None = None

@router.put('/roles/{role_id}')
def rename_role(
    role_id: str,
    payload: RoleRenameInput,
    if_match: str | None = Header(None, alias="If-Match"),
    user: User = Depends(require_permission('mapping:approve')),
    db: Session = Depends(get_db),
):
    role = db.get(JobRole, role_id)
    scope = get_scoped_company_id(user)
    if not role or (scope and role.company_id != scope):
        raise HTTPException(404, 'Role not found')

    # OCC verification
    expected_version = payload.version
    if if_match:
        try:
            expected_version = int(if_match.strip('"').replace("W/", ""))
        except ValueError:
            pass

    if expected_version is not None and role.version_id != expected_version:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "CONCURRENCY_CONFLICT",
                "message": "Resource was modified by another user. Reload and re-apply changes.",
                "current_version": role.version_id,
                "current_state": {"id": role.id, "job_title": role.job_title, "version_id": role.version_id},
            },
        )

    before = {'job_title': role.job_title}
    role.job_title = payload.job_title.strip()
    if not role.job_title:
        raise HTTPException(422, 'Role title cannot be blank')
    role.version_id += 1
    audit(db, user, 'job_roles', role.id, before, {'job_title': role.job_title, 'version_id': role.version_id}, payload.reason)
    db.commit()
    return {
        'id': role.id,
        'job_title': role.job_title,
        'company_id': role.company_id,
        'version_id': role.version_id,
        'message': 'Role renamed; Pixel IDs preserved',
    }


class DirectMappingUpdateInput(BaseModel):
    required_level: int | None = Field(default=None, ge=1, le=5)
    requirement_type: str | None = Field(default=None, pattern='^(Mandatory|Preferred|Optional|Developmental)$')
    importance: str | None = Field(default=None, pattern='^(Critical|High|Medium|Low)$')
    version: int | None = None
    reason: str = Field(default="Direct mapping update", min_length=3, max_length=2000)


@router.put('/role-skill-mappings/{pixel_id}')
@router.patch('/role-skill-mappings/{pixel_id}')
def update_mapping_direct(
    pixel_id: str,
    payload: DirectMappingUpdateInput,
    if_match: str | None = Header(None, alias="If-Match"),
    user: User = Depends(require_permission('mapping:approve')),
    db: Session = Depends(get_db),
):
    mapping = mapping_scope(db, user, pixel_id)
    expected_version = payload.version
    if if_match:
        try:
            expected_version = int(if_match.strip('"').replace("W/", ""))
        except ValueError:
            pass

    if expected_version is not None and mapping.version_id != expected_version:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "CONCURRENCY_CONFLICT",
                "message": "Mapping was modified concurrently. Reload and re-apply changes.",
                "current_version": mapping.version_id,
                "current_state": {
                    "pixel_id": mapping.pixel_id,
                    "required_level": mapping.required_level,
                    "requirement_type": mapping.requirement_type,
                    "importance": mapping.importance,
                    "version_id": mapping.version_id,
                },
            },
        )

    before = snapshot(mapping)
    if payload.required_level is not None:
        mapping.required_level = payload.required_level
    if payload.requirement_type is not None:
        mapping.requirement_type = payload.requirement_type
    if payload.importance is not None:
        mapping.importance = payload.importance

    mapping.version_id += 1
    after = snapshot(mapping)
    after["version_id"] = mapping.version_id
    audit(db, user, 'role_skill_mappings', mapping.pixel_id, before, after, payload.reason)
    db.commit()
    return {"pixel_id": mapping.pixel_id, "version_id": mapping.version_id, **snapshot(mapping)}


@router.get('/role-skill-mappings/{identifier}')
def get_mapping(identifier:str,user:User=Depends(require_permission('mapping:propose')),db:Session=Depends(get_db)):
    from app.models import PixelIdCrosswalk
    from app.auth import get_permissions_for_role
    mapping=db.get(RoleSkillMapping,identifier)
    if not mapping:
        matches=list(db.scalars(select(PixelIdCrosswalk.pixel_id).where(PixelIdCrosswalk.old_role_skill_id==identifier)))
        if len(matches)==1:mapping=db.get(RoleSkillMapping,matches[0])
    scope=get_scoped_company_id(user)
    if not mapping or (scope and mapping.company_id!=scope):raise HTTPException(404,'Mapping not found')
    if mapping.lifecycle_status=='Archived' and 'archive:read' not in get_permissions_for_role(user.role):raise HTTPException(403,'Archive access denied')
    return {'pixel_id':mapping.pixel_id,'resolved_from':identifier,'skill_id':mapping.skill_id,'role_id':mapping.role_id,'review_flag':mapping.review_flag,'version_id':mapping.version_id,**snapshot(mapping)}


@router.post('/mapping-proposals/{proposal_id}/withdraw')
def withdraw_mapping_proposal(proposal_id:str,user:User=Depends(require_permission('mapping:propose')),db:Session=Depends(get_db)):
    proposal=db.get(MappingChangeProposal,proposal_id);scope=get_scoped_company_id(user)
    if not proposal or (scope and proposal.company_id!=scope):raise HTTPException(404,'Proposal not found')
    if proposal.requested_by!=user.id and user.role not in ('hr_admin','org_admin','platform_admin','super_admin'):raise HTTPException(403,'Cannot withdraw another user’s proposal')
    if proposal.status!='In Review':raise HTTPException(409,'Only unpublished proposals can be withdrawn')
    proposal.status='Withdrawn';audit(db,user,'mapping_change_proposals',proposal.id,{'status':'In Review'},{'status':'Withdrawn'},'Unpublished proposal withdrawn');db.commit()
    return proposal_out(proposal)


class IssueCreateInput(BaseModel):
    company_id: str
    pixel_id: str | None = None
    title: str = Field(min_length=2, max_length=255)
    description: str = Field(min_length=5)
    priority: str = Field(default="Medium", pattern="^(Critical|High|Medium|Low)$")


class IssueStatusUpdateInput(BaseModel):
    status: str = Field(pattern="^(Open|In Review|Resolved)$")
    resolution_notes: str | None = None


@router.get('/issues')
def list_organisation_issues(
    company_id: str | None = None,
    issue_status: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = select(OrganisationIssue)
    scope = get_scoped_company_id(user)
    if scope:
        query = query.where(OrganisationIssue.company_id == scope)
    elif company_id:
        query = query.where(OrganisationIssue.company_id == company_id)

    if issue_status:
        query = query.where(OrganisationIssue.status == issue_status)

    issues = db.execute(query.order_by(OrganisationIssue.created_at.desc())).scalars().all()
    res = []
    for issue in issues:
        company = db.get(Company, issue.company_id)
        res.append({
            "id": issue.id,
            "issue_uid": issue.issue_uid,
            "company_id": issue.company_id,
            "company_name": company.name if company else issue.company_id,
            "pixel_id": issue.pixel_id,
            "title": issue.title,
            "description": issue.description,
            "priority": issue.priority,
            "status": issue.status,
            "resolution_notes": issue.resolution_notes,
            "created_at": issue.created_at.isoformat() if issue.created_at else None,
            "updated_at": issue.updated_at.isoformat() if issue.updated_at else None,
        })
    return res


@router.post('/issues')
def create_organisation_issue(
    payload: IssueCreateInput,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scope = get_scoped_company_id(user)
    cid = scope or payload.company_id
    if not db.get(Company, cid):
        raise HTTPException(404, "Organisation not found")

    issue = OrganisationIssue(
        issue_uid=f"ISS-{uuid4().hex[:10].upper()}",
        company_id=cid,
        pixel_id=payload.pixel_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="Open",
        reported_by_id=user.id,
    )
    db.add(issue)
    audit(db, user, 'organisation_issues', issue.issue_uid, None, payload.model_dump(), f"Reported issue: {payload.title}")
    db.commit()
    company = db.get(Company, cid)
    return {
        "id": issue.id,
        "issue_uid": issue.issue_uid,
        "company_id": cid,
        "company_name": company.name if company else cid,
        "pixel_id": issue.pixel_id,
        "title": issue.title,
        "description": issue.description,
        "priority": issue.priority,
        "status": issue.status,
        "created_at": issue.created_at.isoformat() if issue.created_at else None,
    }


@router.put('/issues/{issue_id}/status')
def update_organisation_issue_status(
    issue_id: int,
    payload: IssueStatusUpdateInput,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    issue = db.get(OrganisationIssue, issue_id)
    if not issue:
        raise HTTPException(404, "Issue not found")
    scope = get_scoped_company_id(user)
    if scope and issue.company_id != scope:
        raise HTTPException(403, "Access denied")

    before = {"status": issue.status, "resolution_notes": issue.resolution_notes}
    issue.status = payload.status
    if payload.resolution_notes is not None:
        issue.resolution_notes = payload.resolution_notes

    audit(db, user, 'organisation_issues', issue.issue_uid, before, payload.model_dump(), f"Updated issue status to {payload.status}")
    db.commit()
    return {
        "id": issue.id,
        "issue_uid": issue.issue_uid,
        "status": issue.status,
        "resolution_notes": issue.resolution_notes,
        "updated_at": issue.updated_at.isoformat() if issue.updated_at else None,
    }
