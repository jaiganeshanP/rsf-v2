from app.services.email.provider import BaseEmailProvider, SmtpEmailProvider, TestEmailProvider, get_email_provider
from app.services.email.service import dispatch_email
from app.services.email.templates import render_template
from app.services.email.types import (
    EmailDeliveryResult,
    EmailDeliveryStatus,
    FailureCategory,
    OutboundEmail,
)

__all__ = [
    "BaseEmailProvider",
    "SmtpEmailProvider",
    "TestEmailProvider",
    "get_email_provider",
    "dispatch_email",
    "render_template",
    "EmailDeliveryResult",
    "EmailDeliveryStatus",
    "FailureCategory",
    "OutboundEmail",
]
