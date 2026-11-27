"""Approved global alias governance; tenant role authoring remains separate."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth import require_permission
from app.database import get_db
from app.models import DataChangeHistory, RoleAbbreviationMapping, RoleAlias, SeniorityLevel, User
from app.services.role_taxonomy_store import normalize

router=APIRouter(prefix="/api/v1/taxonomy",tags=["taxonomy"])


@router.get("/seniority-levels")
def seniorities(db:Session=Depends(get_db)):
    return [dict(code=r.code,name=r.name,rank=r.rank,pathway=r.pathway,aliases=r.aliases_json) for r in db.scalars(select(SeniorityLevel).order_by(SeniorityLevel.rank))]


class AliasInput(BaseModel):
    alias:str=Field(min_length=1,max_length=255)
    canonical_role_id:str=Field(min_length=1,max_length=64)
    reason:str=Field(min_length=5,max_length=1000)


@router.post("/role-aliases",status_code=201)
def add_alias(payload:AliasInput,user:User=Depends(require_permission("collection:admin")),db:Session=Depends(get_db)):
    target=db.scalar(select(RoleAbbreviationMapping).where(RoleAbbreviationMapping.canonical_role_id==payload.canonical_role_id,RoleAbbreviationMapping.is_active.is_(True)))
    if not target:raise HTTPException(422,"Choose an existing active canonical role; aliases cannot create roles")
    key=normalize(payload.alias)
    if not key:raise HTTPException(422,"Alias cannot be blank")
    current=db.scalar(select(RoleAlias).where(RoleAlias.normalized_alias==key,RoleAlias.canonical_role_id==target.canonical_role_id))
    if current:raise HTTPException(409,"Alias already exists for this role")
    row=RoleAlias(normalized_alias=key,canonical_role_id=target.canonical_role_id,is_active=True)
    db.add(row);db.flush()
    db.add(DataChangeHistory(entity_table="role_aliases",entity_id=str(row.id),change_type="create",actor_user_id=user.id,after_json={"alias":key,"canonical_role_id":target.canonical_role_id},reason=payload.reason))
    db.commit()
    return dict(id=row.id,alias=key,canonical_role_id=row.canonical_role_id)
