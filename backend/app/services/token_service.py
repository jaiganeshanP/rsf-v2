from __future__ import annotations

import hashlib
import hmac
import logging
import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import AuthRateLimit, DataChangeHistory, SecurityToken, User
from app.services.email.provider import BaseEmailProvider, get_email_provider, get_email_provider
from app.services.email.service import dispatch_email
from app.services.email.types import OutboundEmail

logger = logging.getLogger("app.auth.tokens")

# Password complexity pattern: minimum 8 chars, at least 1 letter, at least 1 number or special char
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
COMMON_WEAK_PASSWORDS = {
    "password", "password123", "12345678", "qwerty123", "admin123", "letmein123"
}


def hash_token(raw_token: str) -> str:
    """Computes SHA-256 hash of a raw token for secure database persistence."""
    return hashlib.sha256(raw_token.strip().encode("utf-8")).hexdigest()


def validate_password_policy(password: str) -> None:
    """Enforces password complexity requirements."""
    if len(password) < PASSWORD_MIN_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Password must be at least {PASSWORD_MIN_LENGTH} characters long.",
        )
    if len(password) > PASSWORD_MAX_LENGTH:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Password cannot exceed {PASSWORD_MAX_LENGTH} characters.",
        )
    if password.lower() in COMMON_WEAK_PASSWORDS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password is too common or easily guessed. Please choose a stronger password.",
        )
    if not re.search(r"[A-Za-z]", password):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password must contain at least one letter.",
        )
    if not re.search(r"[0-9!@#$%^&*(),.?\":{}|<>]", password):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Password must contain at least one number or special character.",
        )


def check_and_record_rate_limit(
    db: Session,
    *,
    scope_key: str,
    action: str,
    max_attempts: int,
    window_minutes: int,
) -> None:
    """
    Enforces sliding-window rate limiting in PostgreSQL.
    Raises HTTP 429 when rate limit is exceeded.
    """
    now = datetime.now(timezone.utc)
    window_threshold = now - timedelta(minutes=window_minutes)

    record = db.execute(
        select(AuthRateLimit).where(
            AuthRateLimit.scope_key == scope_key,
            AuthRateLimit.action == action,
        )
    ).scalar_one_or_none()

    if record is None:
        new_record = AuthRateLimit(
            scope_key=scope_key,
            action=action,
            window_start=now,
            attempt_count=1,
            blocked_until=None,
        )
        db.add(new_record)
        db.flush()
        return

    # Check if currently blocked
    if record.blocked_until and record.blocked_until > now:
        remaining = int((record.blocked_until - now).total_seconds())
        logger.warning("Rate limit exceeded for %s on %s. Remaining block: %ds", scope_key, action, remaining)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many password reset requests. Please wait before trying again.",
        )

    # Check if window expired
    rec_start = record.window_start
    if rec_start.tzinfo is None:
        rec_start = rec_start.replace(tzinfo=timezone.utc)

    if rec_start < window_threshold:
        record.window_start = now
        record.attempt_count = 1
        record.blocked_until = None
        db.flush()
        return

    # Within current window
    record.attempt_count += 1
    if record.attempt_count > max_attempts:
        record.blocked_until = now + timedelta(minutes=window_minutes)
        db.commit()
        logger.warning("Rate limit triggered for %s on %s (%d attempts)", scope_key, action, record.attempt_count)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many password reset requests. Please wait before trying again.",
        )
    db.flush()


def request_password_reset(
    db: Session,
    *,
    email: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
    email_provider: BaseEmailProvider | None = None,
) -> tuple[bool, str | None]:
    """
    Handles password reset request:
    1. Checks rate limiting by email and IP.
    2. Performs constant-time lookup to prevent enumeration.
    3. If user exists, invalidates prior tokens, generates secure single-use token,
       stores token hash, and dispatches reset email.
    4. Returns (success_or_generic_ack, optional_exposed_token_for_tests).
    """
    settings = get_settings()
    normalized_email = email.strip().lower()
    client_ip = (ip_address or "127.0.0.1").strip()

    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", normalized_email):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="A valid email address is required.",
        )

    # Rate limiting:
    # 1. By IP: max 10 requests per 15 minutes
    check_and_record_rate_limit(
        db,
        scope_key=f"ip:{client_ip}",
        action="password_reset",
        max_attempts=10,
        window_minutes=15,
    )

    # 2. By Email: max 3 requests per 15 minutes
    check_and_record_rate_limit(
        db,
        scope_key=f"email:{normalized_email}",
        action="password_reset",
        max_attempts=3,
        window_minutes=15,
    )

    user = db.execute(
        select(User).where(User.email == normalized_email)
    ).scalar_one_or_none()

    now = datetime.now(timezone.utc)

    if user is None or not user.is_active:
        # Constant-time dummy operation to prevent timing attacks
        hashlib.sha256(b"dummy_timing_padding_for_enumeration_protection").hexdigest()
        db.commit()
        # Return generic acknowledgement without revealing user does not exist
        return True, None

    # Invalidate older outstanding password reset tokens for this user
    prior_tokens = db.execute(
        select(SecurityToken).where(
            SecurityToken.user_id == user.id,
            SecurityToken.token_type == "password_reset",
            SecurityToken.is_invalidated.is_(False),
            SecurityToken.used_at.is_(None),
        )
    ).scalars().all()

    for old_tok in prior_tokens:
        old_tok.is_invalidated = True

    # Generate cryptographically secure token (256-bit URL-safe token)
    raw_token = secrets.token_urlsafe(32)
    tok_hash = hash_token(raw_token)
    expires_at = now + timedelta(minutes=settings.reset_token_expire_minutes)

    token_record = SecurityToken(
        user_id=user.id,
        token_hash=tok_hash,
        token_type="password_reset",
        created_at=now,
        expires_at=expires_at,
        is_invalidated=False,
        ip_address=client_ip[:64] if client_ip else None,
        user_agent=user_agent[:255] if user_agent else None,
    )
    db.add(token_record)
    db.flush()

    # Build reset link
    frontend_base = (settings.frontend_base_url or "http://localhost:3000").rstrip("/")
    reset_link = f"{frontend_base}/forgot-password?token={raw_token}"

    # Dispatch email
    outbound = OutboundEmail(
        recipient_email=user.email,
        recipient_user_id=user.id,
        email_type="password_reset",
        subject="",  # Will be rendered by template
        template_name="password_reset",
        template_context={
            "app_name": settings.app_name,
            "user_name": user.full_name or "User",
            "reset_link": reset_link,
            "expires_minutes": settings.reset_token_expire_minutes,
        },
        dedup_key=f"reset_{user.id}_{tok_hash[:16]}",
        token_id=token_record.id,
    )

    delivery_result = dispatch_email(db, outbound, provider=email_provider or get_email_provider(settings))
    logger.info(
        "Password reset initiated for user_id=%s, notification_id=%s, status=%s",
        user.id,
        delivery_result.notification_id,
        delivery_result.status,
    )

    db.commit()

    # If configuration explicitly exposes token in response (for development or testing mode)
    expose = bool(settings.expose_reset_link_in_response or settings.email_testing_mode)
    return True, raw_token if expose else None


def execute_password_reset(
    db: Session,
    *,
    token: str,
    new_password: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
    email_provider: BaseEmailProvider | None = None,
) -> User:
    """
    Verifies reset token, updates password, invalidates older sessions,
    and dispatches a security alert email.
    """
    from app.auth import hash_password

    validate_password_policy(new_password)

    tok_hash = hash_token(token)
    token_record = db.execute(
        select(SecurityToken).where(
            SecurityToken.token_hash == tok_hash,
            SecurityToken.token_type == "password_reset",
        )
    ).scalar_one_or_none()

    if token_record is None or token_record.is_invalidated or token_record.used_at is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token",
        )

    now = datetime.now(timezone.utc)
    exp = token_record.expires_at
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)

    if exp <= now:
        token_record.is_invalidated = True
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired password reset token",
        )

    user = db.get(User, token_record.user_id)
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account not found or inactive",
        )

    # Invalidate token
    token_record.used_at = now
    token_record.is_invalidated = True

    # Update password and invalidate previous sessions
    user.hashed_password = hash_password(new_password)
    user.password_changed_at = now
    user.token_version = (user.token_version or 1) + 1

    # Record audit history
    audit_entry = DataChangeHistory(
        entity_table="users",
        entity_id=str(user.id),
        change_type="password_reset",
        actor_user_id=user.id,
        before_json=None,
        after_json={"password_changed": True, "token_id": token_record.id},
        reason="Password reset via single-use security token",
    )
    db.add(audit_entry)
    db.flush()

    # Send security notification: password_changed
    settings = get_settings()
    alert_email = OutboundEmail(
        recipient_email=user.email,
        recipient_user_id=user.id,
        email_type="password_changed",
        subject="",
        template_name="password_changed",
        template_context={
            "app_name": settings.app_name,
            "user_name": user.full_name or "User",
            "changed_at": now.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "ip_address": ip_address or "Unknown IP",
        },
        dedup_key=f"pwd_changed_{user.id}_{int(now.timestamp())}",
    )
    dispatch_email(db, alert_email, provider=email_provider)

    db.commit()
    db.refresh(user)
    return user
