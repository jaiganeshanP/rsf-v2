from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import hmac
from typing import Any

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import User

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "super_admin": {
        "archive:read",
        "archive:write",
        "approval:write",
        "assessment:write",
        "assessment:validate",
        "org:read_all",
        "org:manage",
        "collection:read",
        "collection:write",
        "collection:admin",
        "data_mgmt:read",
        "data_mgmt:write",
        "data_mgmt:delete",
        "learning:read",
        "learning:manage",
        "learning:self",
    },
    "platform_admin": {
        "archive:read",
        "archive:write",
        "approval:write",
        "assessment:write",
        "assessment:validate",
        "org:read_all",
        "org:manage",
        "collection:read",
        "collection:write",
        "collection:admin",
        "data_mgmt:read",
        "data_mgmt:write",
        "data_mgmt:delete",
        "learning:read",
        "learning:manage",
        "learning:self",
    },
    "org_admin": {
        "archive:read",
        "archive:write",
        "assessment:write",
        "assessment:validate",
        "data_mgmt:read",
        "data_mgmt:write",
        "org:employees:read",
        "org:employees:write",
        "org:roles:manage",
        "learning:read",
        "learning:manage",
        "learning:self",
    },
    "hr_admin": {
        "archive:read",
        "archive:write",
        "assessment:write",
        "assessment:validate",
        "data_mgmt:read",
        "data_mgmt:write",
        "org:employees:read",
        "learning:read",
        "learning:manage",
        "learning:self",
    },
    "dept_head": {
        "mapping:propose",
        "archive:read",
        "org:team:read",
        "org:dept:read",
        "assessment:write",
        "assessment:validate",
        "learning:read",
        "learning:manage",
        "learning:self",
    },
    "manager": {
        "assessment:write",
        "assessment:validate",
        "org:team:read",
        "learning:read",
        "learning:manage",
        "learning:self",
    },
    "expert": {
        "mapping:propose",
        "library:review",
        "collection:read",
        "assessment:validate",
        "learning:read",
        "learning:self",
    },
    "employee": {
        "assessment:self",
        "learning:self",
    },
    "executive": {
        "intelligence:read",
        "planning:read",
        "planning:scenario:create",
        "archive:read",
        "org:dept:read",
        "org:team:read",
        "data_mgmt:read",
    },
    "analyst": {
        "intelligence:read",
        "planning:read",
        "planning:scenario:create",
        "archive:read",
        "org:dept:read",
        "org:team:read",
        "data_mgmt:read",
    },
}

for _role in ("super_admin", "platform_admin", "org_admin", "hr_admin", "dept_head", "manager", "expert"):
    ROLE_PERMISSIONS[_role].add("mapping:propose")
for _role in ("super_admin", "platform_admin", "org_admin", "hr_admin"):
    ROLE_PERMISSIONS[_role].add("mapping:approve")
ROLE_PERMISSIONS["org_admin"].add("org:manage")


bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))


def get_permissions_for_role(role: str) -> list[str]:
    return sorted(ROLE_PERMISSIONS.get(role, set()))


def create_access_token(user: User) -> str:
    settings = get_settings()
    now = datetime.now(timezone.utc)
    token_ver = getattr(user, "token_version", 1) or 1
    payload: dict[str, Any] = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role,
        "company_id": user.company_id,
        "employee_id": user.employee_id,
        "ver": token_ver,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.jwt_expire_minutes)).timestamp()),
    }
    if hasattr(user, "custom_permissions") and user.custom_permissions:
        payload["perms"] = list(user.custom_permissions)
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    try:
        return jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    payload = decode_access_token(credentials.credentials)
    sub = payload.get("sub")
    if not sub:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token payload",
        )
    user = db.get(User, int(sub))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    if payload.get("perms"):
        user.custom_permissions = payload["perms"]
    token_ver = payload.get("ver")
    user_ver = getattr(user, "token_version", None)
    if token_ver is not None and user_ver is not None and token_ver != user_ver:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session invalidated. Please sign in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    if credentials is None or credentials.scheme.lower() != "bearer":
        return None
    payload = decode_access_token(credentials.credentials)
    sub = payload.get("sub")
    if not sub:
        return None
    user = db.get(User, int(sub))
    if user is None or not user.is_active:
        return None
    if payload.get("perms"):
        user.custom_permissions = payload["perms"]
    token_ver = payload.get("ver")
    user_ver = getattr(user, "token_version", None)
    if token_ver is not None and user_ver is not None and token_ver != user_ver:
        return None
    return user


def get_scoped_company_id(user: User) -> str | None:
    if user.role in ("platform_admin", "super_admin"):
        return None
    if user.role == "manager" and not user.employee_id:
        raise HTTPException(403,"An assigned employee record is required for team data access")
    if not user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organisation portal access requires an assigned organisation",
        )
    return user.company_id


def require_permission(permission: str):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if permission not in ROLE_PERMISSIONS.get(user.role, set()):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: requires '{permission}'",
            )
        return user

    return _checker


def signup_user(
    db: Session,
    *,
    email: str,
    full_name: str,
    password: str,
    company_name: str | None = None,
    industry: str | None = None,
    industry_domain: str | None = None,
) -> User:
    from app.services.token_service import validate_password_policy
    from app.services.email.workflows import send_email_verification

    validate_password_policy(password)
    normalized_email = email.strip().lower()
    existing = db.execute(
        select(User).where(User.email == normalized_email)
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )
    import re
    from uuid import uuid4
    from sqlalchemy import func
    from app.models import Company, DataChangeHistory
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalized_email):
        raise HTTPException(422, "A valid email address is required")
    company = None
    if company_name:
        clean_company = company_name.strip()
        clean_industry = industry.strip() if industry else ""
        clean_domain = industry_domain.strip() if industry_domain else ""
        if len(clean_company) < 2:
            raise HTTPException(422, "Organisation name must be at least 2 characters")
        if len(clean_industry) < 2 or len(clean_domain) < 2:
            raise HTTPException(422, "Industry and industry domain are required and must be at least 2 characters")
        if db.scalar(select(Company).where(func.lower(Company.name) == clean_company.lower())):
            raise HTTPException(409, f"An organisation with the name '{clean_company}' already exists")
        company = Company(
            id="C" + uuid4().hex[:24].upper(),
            name=clean_company,
            industry=clean_industry,
            industry_domain=clean_domain,
        )
        db.add(company)
        db.flush()
    user = User(
        email=normalized_email,
        full_name=full_name.strip(),
        hashed_password=hash_password(password),
        role="org_admin" if company else "employee",
        company_id=company.id if company else None,
        employee_id=None,
        is_active=True,
    )
    db.add(user)
    db.flush()
    if company:
        db.add(DataChangeHistory(entity_table="companies",entity_id=company.id,change_type="create",actor_user_id=user.id,after_json={"name":company.name,"admin_user_id":user.id},reason="Organisation self-registration"))
    
    # Dispatch email verification notification
    try:
        send_email_verification(db, user)
    except Exception as exc:
        # Don't fail signup if email service encounters temporary error, but log it
        import logging
        logging.getLogger("app.auth").warning("Could not dispatch verification email on signup: %s", exc)

    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, *, email: str, password: str) -> User:
    normalized_email = email.strip().lower()
    user = db.execute(
        select(User).where(User.email == normalized_email)
    ).scalar_one_or_none()
    if user is None or not user.is_active or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    return user


def upsert_user(
    db: Session,
    *,
    email: str,
    full_name: str,
    password: str,
    role: str,
    company_id: str | None = None,
    employee_id: str | None = None,
) -> User:
    if role not in ROLE_PERMISSIONS:
        raise ValueError(f"Unsupported role: {role}")
    normalized_email = email.strip().lower()
    existing = db.execute(
        select(User).where(User.email == normalized_email)
    ).scalar_one_or_none()
    hashed = hash_password(password)
    if existing is None:
        user = User(
            email=normalized_email,
            full_name=full_name.strip(),
            hashed_password=hashed,
            role=role,
            company_id=company_id,
            employee_id=employee_id,
            is_active=True,
        )
        db.add(user)
        db.flush()
        return user
    existing.full_name = full_name.strip()
    existing.hashed_password = hashed
    existing.role = role
    existing.company_id = company_id
    existing.employee_id = employee_id
    existing.is_active = True
    db.flush()
    return existing


def _password_fingerprint(hashed_password: str) -> str:
    return hashlib.sha256(hashed_password.encode("utf-8")).hexdigest()[:16]


def create_password_reset_token(db: Session, *, email: str) -> str | None:
    """Create a short-lived, single-use password reset token if account exists and is active."""
    from app.services.token_service import request_password_reset
    _, raw_token = request_password_reset(db, email=email)
    return raw_token


def _legacy_jwt_reset(db: Session, *, token: str, new_password: str) -> User:
    settings = get_settings()
    try:
        payload = jwt.decode(
            token.strip(), settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token",
        ) from exc

    if payload.get("purpose") != "password_reset" or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid password reset token payload",
        )
    user = db.get(User, int(payload["sub"]))
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account not found or inactive",
        )
    expected_sig = _password_fingerprint(user.hashed_password)
    if not hmac.compare_digest(str(payload.get("pwd_sig") or ""), expected_sig):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset link has already been used",
        )
    user.hashed_password = hash_password(new_password)
    user.token_version = (getattr(user, "token_version", 1) or 1) + 1
    user.password_changed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)
    return user


def reset_password_with_token(db: Session, *, token: str, new_password: str) -> User:
    """Verify reset token and update password."""
    token_str = token.strip()
    from app.services.token_service import execute_password_reset
    try:
        return execute_password_reset(db, token=token_str, new_password=new_password)
    except HTTPException as exc:
        if token_str.count(".") == 2:
            return _legacy_jwt_reset(db, token=token_str, new_password=new_password)
        raise exc
