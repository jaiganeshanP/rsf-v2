from __future__ import annotations

import logging
import time
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import EmailNotification, SecurityToken
from app.services.email.provider import BaseEmailProvider, get_email_provider
from app.services.email.templates import render_template
from app.services.email.types import (
    EmailDeliveryResult,
    EmailDeliveryStatus,
    FailureCategory,
    OutboundEmail,
)

logger = logging.getLogger("app.email.service")

# Non-retryable permanent error categories
PERMANENT_FAILURES = {
    FailureCategory.CONFIGURATION_MISSING,
    FailureCategory.AUTHENTICATION_ERROR,
    FailureCategory.PERMANENT_RECIPIENT_REJECTION,
    FailureCategory.EXPIRED_TOKEN,
}


def dispatch_email(
    db: Session,
    outbound: OutboundEmail,
    provider: BaseEmailProvider | None = None,
    max_retries: int | None = None,
) -> EmailDeliveryResult:
    """
    Transactional email dispatcher with persistence, idempotency check, bounded retries,
    exponential backoff, and delivery status tracking.
    """
    settings = get_settings()
    active_provider = provider or get_email_provider(settings)
    max_attempts = max_retries or settings.email_max_retries or 3

    # 1. Render templates if subject or body not already populated
    if not outbound.subject or not outbound.text_body:
        rendered_subj, text_body, html_body = render_template(
            outbound.template_name, outbound.template_context
        )
        if not outbound.subject:
            outbound.subject = rendered_subj
        if not outbound.text_body:
            outbound.text_body = text_body
        if not outbound.html_body:
            outbound.html_body = html_body

    now = datetime.now(timezone.utc)

    # 2. Idempotency check via dedup_key
    if outbound.dedup_key:
        existing = db.execute(
            select(EmailNotification).where(
                EmailNotification.dedup_key == outbound.dedup_key,
                EmailNotification.delivery_status.in_([
                    EmailDeliveryStatus.ACCEPTED_BY_PROVIDER.value,
                    EmailDeliveryStatus.DELIVERED.value,
                ]),
            )
        ).scalar_one_or_none()

        if existing:
            logger.info("Idempotent email skip: notification %s already processed", existing.id)
            return EmailDeliveryResult(
                success=True,
                status=EmailDeliveryStatus(existing.delivery_status),
                provider_name=existing.provider_name,
                notification_id=existing.id,
                provider_message_id=existing.provider_message_id,
                attempt_count=existing.attempt_count,
                is_test_mode=existing.is_testing_mode,
                completed_at=existing.completed_at,
            )

    # 3. Safe handling of expired tokens: check if token is already expired
    if outbound.token_id:
        token_record = db.get(SecurityToken, outbound.token_id)
        if token_record:
            if token_record.is_invalidated or token_record.used_at is not None:
                logger.warning("Token %d already used or invalidated. Aborting email dispatch.", outbound.token_id)
                return EmailDeliveryResult(
                    success=False,
                    status=EmailDeliveryStatus.FAILED,
                    provider_name="system",
                    failure_category=FailureCategory.EXPIRED_TOKEN,
                    error_detail="Token is already used or invalidated",
                    completed_at=now,
                )
            # Ensure timezone awareness
            exp = token_record.expires_at
            if exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if exp <= now:
                logger.warning("Token %d expired at %s. Aborting email dispatch.", outbound.token_id, exp)
                return EmailDeliveryResult(
                    success=False,
                    status=EmailDeliveryStatus.FAILED,
                    provider_name="system",
                    failure_category=FailureCategory.EXPIRED_TOKEN,
                    error_detail="Security token has expired",
                    completed_at=now,
                )

    # 4. Create EmailNotification record with status=queued
    notification_id = f"EML{uuid4().hex[:32]}"
    retention_days = settings.default_retention_days or 90
    retention_until = now + timedelta(days=retention_days)

    notification = EmailNotification(
        id=notification_id,
        recipient_email=outbound.recipient_email.strip().lower(),
        recipient_user_id=outbound.recipient_user_id,
        email_type=outbound.email_type,
        subject=outbound.subject[:255],
        template_name=outbound.template_name[:64],
        delivery_status=EmailDeliveryStatus.QUEUED.value,
        provider_name="smtp" if not isinstance(active_provider, BaseEmailProvider) else type(active_provider).__name__.lower().replace("provider", ""),
        attempt_count=0,
        max_attempts=max_attempts,
        created_at=now,
        dedup_key=outbound.dedup_key,
        retention_until=retention_until,
    )
    db.add(notification)
    db.flush()

    # 5. Dispatch with bounded retries and exponential backoff
    attempt = 0
    last_result: EmailDeliveryResult | None = None

    while attempt < max_attempts:
        attempt += 1
        attempt_start = datetime.now(timezone.utc)
        notification.attempt_count = attempt
        notification.attempted_at = attempt_start

        try:
            last_result = active_provider.send(outbound)
            last_result.attempt_count = attempt
            last_result.notification_id = notification_id

            if last_result.success:
                notification.delivery_status = last_result.status.value
                notification.provider_message_id = last_result.provider_message_id
                notification.is_testing_mode = last_result.is_test_mode
                notification.completed_at = last_result.completed_at or datetime.now(timezone.utc)
                notification.failure_category = None
                notification.error_detail = None
                db.commit()
                return last_result

            # Check if failure is permanent (do not retry)
            notification.failure_category = last_result.failure_category.value if last_result.failure_category else None
            notification.error_detail = last_result.error_detail
            notification.is_testing_mode = last_result.is_test_mode

            if last_result.failure_category in PERMANENT_FAILURES:
                logger.warning(
                    "Permanent failure encountered (%s). Halting retries for notification %s",
                    last_result.failure_category,
                    notification_id,
                )
                notification.delivery_status = EmailDeliveryStatus.FAILED.value
                notification.completed_at = datetime.now(timezone.utc)
                db.commit()
                return last_result

        except Exception as exc:
            logger.exception("Unexpected error during email attempt %d: %s", attempt, exc)
            last_result = EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="unknown",
                notification_id=notification_id,
                attempt_count=attempt,
                failure_category=FailureCategory.UNKNOWN_ERROR,
                error_detail=str(exc),
                completed_at=datetime.now(timezone.utc),
            )
            notification.failure_category = FailureCategory.UNKNOWN_ERROR.value
            notification.error_detail = str(exc)

        # Exponential backoff before next attempt if retries remaining
        if attempt < max_attempts:
            backoff_seconds = 0.2 * (2 ** (attempt - 1))
            time.sleep(backoff_seconds)

    # All attempts exhausted
    notification.delivery_status = EmailDeliveryStatus.FAILED.value
    notification.completed_at = datetime.now(timezone.utc)
    db.commit()

    if last_result is None:
        last_result = EmailDeliveryResult(
            success=False,
            status=EmailDeliveryStatus.FAILED,
            provider_name="smtp",
            notification_id=notification_id,
            attempt_count=attempt,
            failure_category=FailureCategory.UNKNOWN_ERROR,
            error_detail="All retry attempts exhausted",
            completed_at=datetime.now(timezone.utc),
        )

    return last_result
