"""Deterministic identity reproduction against a disposable database."""
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.services.canonical_role_engine import resolve_role_input
from app.services.kb_retrieval import search_roles_expanded
engine=create_engine('sqlite:///:memory:')
Base.metadata.create_all(engine)
queries=['CHRO','CFO','CEO','CTO','CA','Chartered Accountant','Accountant','HRBP','SDE','PM','Backend Developer','Python Developer','Clinical Data Analyst','Electrical Engineer','Video Editor','xqzv739_unknown']
with Session(engine) as db:
    results={q:{'resolution':resolve_role_input(db,q),'search':search_roles_expanded(db,q,10)} for q in queries}
print(json.dumps(results,default=str,indent=2))
