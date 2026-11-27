from __future__ import annotations

import email.utils
from abc import ABC, abstractmethod
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging
import smtplib
import socket
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from app.config import Settings, get_settings
from app.services.email.types import (
    EmailDeliveryResult,
    EmailDeliveryStatus,
    FailureCategory,
    OutboundEmail,
)

logger = logging.getLogger("app.email")


class BaseEmailProvider(ABC):
    @abstractmethod
    def send(self, outbound: OutboundEmail) -> EmailDeliveryResult:
        """Send an outbound email and return delivery result."""
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        """Check if provider configuration is present and structurally valid."""
        pass


class SmtpEmailProvider(BaseEmailProvider):
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def is_configured(self) -> bool:
        return bool(self.settings.smtp_host and self.settings.smtp_host.strip())

    def _is_test_environment(self) -> bool:
        if self.settings.email_testing_mode:
            return True
        host = (self.settings.smtp_host or "").lower()
        if "mailpit" in host or host in ("localhost", "127.0.0.1") and self.settings.smtp_port in (1025, 8025):
            return True
        return False

    def send(self, outbound: OutboundEmail) -> EmailDeliveryResult:
        now = datetime.now(timezone.utc)
        is_test_mode = self._is_test_environment()

        if not self.is_configured():
            msg = "SMTP_HOST is not configured. Email delivery aborted."
            logger.error("Email delivery failed: %s", msg)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=FailureCategory.CONFIGURATION_MISSING,
                error_detail=msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        # Build MIME Message
        message = MIMEMultipart("alternative")
        message["Subject"] = outbound.subject
        from_email = self.settings.smtp_from_email or "noreply@roleskillframework.local"
        message["From"] = from_email
        message["To"] = outbound.recipient_email
        message_id = email.utils.make_msgid(domain="roleskillframework.local")
        message["Message-ID"] = message_id
        message["Date"] = email.utils.formatdate(localtime=True)

        # Security headers
        message["X-RSF-Notification-Type"] = outbound.email_type
        if is_test_mode:
            message["X-RSF-Test-Delivery"] = "true"

        # Body parts
        text_content = outbound.text_body or "Please view this email in an HTML-compatible client."
        part_text = MIMEText(text_content, "plain", "utf-8")
        message.attach(part_text)

        if outbound.html_body:
            part_html = MIMEText(outbound.html_body, "html", "utf-8")
            message.attach(part_html)

        server: smtplib.SMTP | smtplib.SMTP_SSL | None = None
        try:
            timeout = self.settings.smtp_timeout_seconds
            if self.settings.smtp_use_ssl:
                server = smtplib.SMTP_SSL(
                    host=self.settings.smtp_host,
                    port=self.settings.smtp_port,
                    timeout=timeout,
                )
            else:
                server = smtplib.SMTP(
                    host=self.settings.smtp_host,
                    port=self.settings.smtp_port,
                    timeout=timeout,
                )

            if not self.settings.smtp_use_ssl and self.settings.smtp_use_tls:
                server.starttls()

            if self.settings.smtp_username and self.settings.smtp_password:
                server.login(self.settings.smtp_username, self.settings.smtp_password)

            server.send_message(message)

            # SMTP acceptance is accepted_by_provider, NOT delivered to inbox
            status = EmailDeliveryStatus.ACCEPTED_BY_PROVIDER
            logger.info(
                "Email accepted by SMTP provider for recipient=%s, type=%s, msg_id=%s, test_mode=%s",
                outbound.recipient_email,
                outbound.email_type,
                message_id,
                is_test_mode,
            )
            return EmailDeliveryResult(
                success=True,
                status=status,
                provider_name="smtp",
                provider_message_id=message_id,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        except smtplib.SMTPAuthenticationError as exc:
            err_msg = f"SMTP Authentication failed: {exc.smtp_code} {exc.smtp_error}"
            logger.error("Permanent email delivery error: %s", err_msg)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=FailureCategory.AUTHENTICATION_ERROR,
                error_detail=err_msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        except (smtplib.SMTPRecipientsRefused, smtplib.SMTPSenderRefused) as exc:
            err_msg = f"SMTP Recipient or Sender refused: {str(exc)}"
            logger.error("Permanent email rejection: %s", err_msg)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=FailureCategory.PERMANENT_RECIPIENT_REJECTION,
                error_detail=err_msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        except (socket.timeout, TimeoutError) as exc:
            err_msg = f"SMTP Connection timed out connecting to {self.settings.smtp_host}:{self.settings.smtp_port}"
            logger.warning("Temporary email delivery timeout: %s", err_msg)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=FailureCategory.CONNECTION_TIMEOUT,
                error_detail=err_msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        except (ConnectionRefusedError, OSError, smtplib.SMTPServerDisconnected) as exc:
            err_msg = f"SMTP Connection error connecting to {self.settings.smtp_host}:{self.settings.smtp_port}: {str(exc)}"
            logger.warning("Temporary email connection failure: %s", err_msg)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=FailureCategory.CONNECTION_TIMEOUT,
                error_detail=err_msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        except smtplib.SMTPResponseException as exc:
            err_msg = f"SMTP Server error ({exc.smtp_code}): {exc.smtp_error}"
            category = (
                FailureCategory.TEMPORARY_SERVER_ERROR
                if 400 <= exc.smtp_code < 500
                else FailureCategory.UNKNOWN_ERROR
            )
            logger.error("SMTP response error: %s (category=%s)", err_msg, category)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=category,
                error_detail=err_msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        except Exception as exc:
            err_msg = f"Unexpected error during SMTP email dispatch: {type(exc).__name__}: {str(exc)}"
            logger.exception("Unexpected email delivery failure: %s", err_msg)
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="smtp",
                failure_category=FailureCategory.UNKNOWN_ERROR,
                error_detail=err_msg,
                is_test_mode=is_test_mode,
                completed_at=now,
            )

        finally:
            if server is not None:
                try:
                    server.quit()
                except Exception:
                    pass


class TestEmailProvider(BaseEmailProvider):
    """
    In-memory test email provider for automated tests and isolated development.
    Does NOT claim real inbox delivery - explicitly records is_test_mode=True.
    """
    __test__ = False
    mailbox: list[dict[str, Any]] = []
    simulated_failures: list[FailureCategory] = []

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def is_configured(self) -> bool:
        return True

    @classmethod
    def simulate_failure(cls, category: FailureCategory) -> None:
        cls.simulated_failures.append(category)

    @classmethod
    def clear(cls) -> None:
        cls.mailbox.clear()
        cls.simulated_failures.clear()

    @classmethod
    def get_messages(cls) -> list[dict[str, Any]]:
        return list(cls.mailbox)

    @classmethod
    def find_messages_to(cls, email: str) -> list[dict[str, Any]]:
        normalized = email.strip().lower()
        return [m for m in cls.mailbox if m["recipient_email"].lower() == normalized]

    def send(self, outbound: OutboundEmail) -> EmailDeliveryResult:
        now = datetime.now(timezone.utc)

        # Check for simulated failures
        if self.simulated_failures:
            category = self.simulated_failures.pop(0)
            err_msg = f"Simulated failure: {category.value}"
            return EmailDeliveryResult(
                success=False,
                status=EmailDeliveryStatus.FAILED,
                provider_name="test_provider",
                failure_category=category,
                error_detail=err_msg,
                is_test_mode=True,
                completed_at=now,
            )

        msg_id = f"<test-{uuid4().hex}@roleskillframework.local>"
        self.mailbox.append({
            "id": msg_id,
            "recipient_email": outbound.recipient_email,
            "recipient_user_id": outbound.recipient_user_id,
            "email_type": outbound.email_type,
            "subject": outbound.subject,
            "template_name": outbound.template_name,
            "template_context": outbound.template_context,
            "text_body": outbound.text_body,
            "html_body": outbound.html_body,
            "dedup_key": outbound.dedup_key,
            "created_at": now,
        })

        return EmailDeliveryResult(
            success=True,
            status=EmailDeliveryStatus.ACCEPTED_BY_PROVIDER,
            provider_name="test_provider",
            provider_message_id=msg_id,
            is_test_mode=True,
            completed_at=now,
        )


def get_email_provider(settings: Settings | None = None) -> BaseEmailProvider:
    cfg = settings or get_settings()
    if cfg.email_provider_type == "test":
        return TestEmailProvider(cfg)
    return SmtpEmailProvider(cfg)
