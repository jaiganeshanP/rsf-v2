from __future__ import annotations

import hashlib
import logging
import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import (
    DataChangeHistory,
    EmailNotification,
    SecurityToken,
    User,
)
from app.services.email.provider import BaseEmailProvider
from app.services.email.service import dispatch_email
from app.services.email.types import OutboundEmail
from app.services.token_service import check_and_record_rate_limit, hash_token, validate_password_policy

logger = logging.getLogger("app.email.workflows")


def send_email_verification(
    db: Session,
    user: User,
    ip_address: str | None = None,
    provider: BaseEmailProvider | None = None,
) -> str:
    """Generate verification token and send verification email."""
    settings = get_settings()
    now = datetime.now(timezone.utc)

    # Invalidate previous unverified tokens
    prior = db.execute(
        select(SecurityToken).where(
            SecurityToken.user_id == user.id,
            SecurityToken.token_type == "email_verification",
            SecurityToken.is_invalidated.is_(False),
            SecurityToken.used_at.is_(None),
        )
    ).scalars().all()
    for t in prior:
        t.is_invalidated = True

    raw_token = secrets.token_urlsafe(32)
    tok_hash = hash_token(raw_token)
    expires_at = now + timedelta(hours=24)

    record = SecurityToken(
        user_id=user.id,
        token_hash=tok_hash,
        token_type="email_verification",
        created_at=now,
        expires_at=expires_at,
        is_invalidated=False,
        ip_address=ip_address,
    )
    db.add(record)
    db.flush()

    frontend_base = (settings.frontend_base_url or "http://localhost:3000").rstrip("/")
    verify_link = f"{frontend_base}/login?verified_token={raw_token}"

    outbound = OutboundEmail(
        recipient_email=user.email,
        recipient_user_id=user.id,
        email_type="email_verification",
        subject="",
        template_name="email_verification",
        template_context={
            "app_name": settings.app_name,
            "user_name": user.full_name or "User",
            "verify_link": verify_link,
        },
        dedup_key=f"verify_{user.id}_{tok_hash[:16]}",
        token_id=record.id,
    )
    dispatch_email(db, outbound, provider=provider)
    return raw_token


def verify_account_email(db: Session, token: str) -> User:
    """Verify an account email with a security token."""
    tok_hash = hash_token(token)
    record = db.execute(
        select(SecurityToken).where(
            SecurityToken.token_hash == tok_hash,
            SecurityToken.token_type == "email_verification",
        )
    ).scalar_one_or_none()

    if record is None or record.is_invalidated or record.used_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token",
        )

    now = datetime.now(timezone.utc)
    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)

    if exp <= now:
        record.is_invalidated = True
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification token has expired",
        )

    user = db.get(User, record.user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account not found or inactive",
        )

    record.used_at = now
    record.is_invalidated = True
    user.is_verified = True
    user.email_verified_at = now

    db.commit()
    db.refresh(user)
    return user


def resend_account_verification(
    db: Session,
    email: str,
    ip_address: str | None = None,
    provider: BaseEmailProvider | None = None,
) -> bool:
    """Resend email verification link with rate limiting."""
    normalized_email = email.strip().lower()
    client_ip = (ip_address or "127.0.0.1").strip()

    check_and_record_rate_limit(
        db,
        scope_key=f"ip:{client_ip}",
        action="resend_verification",
        max_attempts=10,
        window_minutes=15,
    )
    check_and_record_rate_limit(
        db,
        scope_key=f"email:{normalized_email}",
        action="resend_verification",
        max_attempts=3,
        window_minutes=15,
    )

    user = db.execute(
        select(User).where(User.email == normalized_email)
    ).scalar_one_or_none()

    if user and user.is_active and not user.is_verified:
        send_email_verification(db, user, ip_address=client_ip, provider=provider)

    db.commit()
    return True


def request_email_change(
    db: Session,
    user: User,
    new_email: str,
    ip_address: str | None = None,
    provider: BaseEmailProvider | None = None,
) -> str:
    """Initiate email change workflow with confirmation token sent to new email."""
    settings = get_settings()
    norm_new = new_email.strip().lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", norm_new):
        raise HTTPException(status_code=422, detail="Invalid email format")

    if norm_new == user.email.lower():
        raise HTTPException(status_code=400, detail="New email must be different from current email")

    existing = db.execute(select(User).where(User.email == norm_new)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists")

    now = datetime.now(timezone.utc)
    raw_token = secrets.token_urlsafe(32)
    tok_hash = hash_token(raw_token)
    expires_at = now + timedelta(hours=2)

    record = SecurityToken(
        user_id=user.id,
        token_hash=tok_hash,
        token_type="email_change",
        target_email=norm_new,
        created_at=now,
        expires_at=expires_at,
        is_invalidated=False,
        ip_address=ip_address,
    )
    db.add(record)
    db.flush()

    frontend_base = (settings.frontend_base_url or "http://localhost:3000").rstrip("/")
    verify_link = f"{frontend_base}/login?email_change_token={raw_token}"

    outbound = OutboundEmail(
        recipient_email=norm_new,
        recipient_user_id=user.id,
        email_type="email_change",
        subject="",
        template_name="email_change",
        template_context={
            "app_name": settings.app_name,
            "user_name": user.full_name or "User",
            "new_email": norm_new,
            "verify_link": verify_link,
        },
        dedup_key=f"email_change_{user.id}_{tok_hash[:16]}",
        token_id=record.id,
    )
    dispatch_email(db, outbound, provider=provider)
    db.commit()
    return raw_token


def confirm_email_change(db: Session, token: str) -> User:
    """Confirm and apply email address change using verification token."""
    tok_hash = hash_token(token)
    record = db.execute(
        select(SecurityToken).where(
            SecurityToken.token_hash == tok_hash,
            SecurityToken.token_type == "email_change",
        )
    ).scalar_one_or_none()

    if record is None or record.is_invalidated or record.used_at is not None:
        raise HTTPException(status_code=400, detail="Invalid or expired email change token")

    now = datetime.now(timezone.utc)
    exp = record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp <= now:
        record.is_invalidated = True
        db.commit()
        raise HTTPException(status_code=400, detail="Email change token has expired")

    user = db.get(User, record.user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=400, detail="Account not found or inactive")

    new_email = record.target_email
    if not new_email:
        raise HTTPException(status_code=400, detail="Invalid email change token target")

    # Double-check conflict
    existing = db.execute(select(User).where(User.email == new_email)).scalar_one_or_none()
    if existing and existing.id != user.id:
        raise HTTPException(status_code=409, detail="An account with this email already exists")

    old_email = user.email
    user.email = new_email
    record.used_at = now
    record.is_invalidated = True
    user.token_version = (user.token_version or 1) + 1

    audit_entry = DataChangeHistory(
        entity_table="users",
        entity_id=str(user.id),
        change_type="email_change",
        actor_user_id=user.id,
        before_json={"email": old_email},
        after_json={"email": new_email},
        reason="User email address updated via email verification token",
    )
    db.add(audit_entry)
    db.commit()
    db.refresh(user)
    return user


def send_invitation_email(
    db: Session,
    *,
    recipient_email: str,
    full_name: str,
    role: str,
    company_name: str,
    inviter_name: str,
    provider: BaseEmailProvider | None = None,
) -> None:
    """Send account invitation email to an invited team member or employee."""
    settings = get_settings()
    frontend_base = (settings.frontend_base_url or "http://localhost:3000").rstrip("/")
    invite_link = f"{frontend_base}/login?invited_email={recipient_email}"

    outbound = OutboundEmail(
        recipient_email=recipient_email,
        email_type="account_invitation",
        subject="",
        template_name="account_invitation",
        template_context={
            "app_name": settings.app_name,
            "user_name": full_name,
            "role": role,
            "company_name": company_name,
            "inviter_name": inviter_name,
            "invite_link": invite_link,
        },
        dedup_key=f"invite_{recipient_email.lower()}_{int(datetime.now(timezone.utc).timestamp())}",
    )
    dispatch_email(db, outbound, provider=provider)


def send_approval_notification_email(
    db: Session,
    *,
    recipient_email: str,
    recipient_name: str,
    title: str,
    status: str,
    action_url: str = "",
    provider: BaseEmailProvider | None = None,
) -> None:
    """Send approval or review notification email."""
    settings = get_settings()
    outbound = OutboundEmail(
        recipient_email=recipient_email,
        email_type="approval_notification",
        subject="",
        template_name="approval_notification",
        template_context={
            "app_name": settings.app_name,
            "user_name": recipient_name,
            "title": title,
            "status": status,
            "action_url": action_url,
        },
    )
    dispatch_email(db, outbound, provider=provider)


def send_assessment_notification_email(
    db: Session,
    *,
    recipient_email: str,
    recipient_name: str,
    title: str,
    action_url: str = "",
    provider: BaseEmailProvider | None = None,
) -> None:
    """Send assessment assignment or result notification email."""
    settings = get_settings()
    outbound = OutboundEmail(
        recipient_email=recipient_email,
        email_type="assessment_notification",
        subject="",
        template_name="assessment_notification",
        template_context={
            "app_name": settings.app_name,
            "user_name": recipient_name,
            "title": title,
            "action_url": action_url,
        },
    )
    dispatch_email(db, outbound, provider=provider)
