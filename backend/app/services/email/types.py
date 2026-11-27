from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class EmailDeliveryStatus(str, Enum):
    QUEUED = "queued"
    ACCEPTED_BY_PROVIDER = "accepted_by_provider"
    DELIVERED = "delivered"
    BOUNCED = "bounced"
    FAILED = "failed"


class FailureCategory(str, Enum):
    CONFIGURATION_MISSING = "configuration_missing"
    AUTHENTICATION_ERROR = "authentication_error"
    CONNECTION_TIMEOUT = "connection_timeout"
    TEMPORARY_SERVER_ERROR = "temporary_server_error"
    PERMANENT_RECIPIENT_REJECTION = "permanent_recipient_rejection"
    EXPIRED_TOKEN = "expired_token"
    RATE_LIMITED = "rate_limited"
    UNKNOWN_ERROR = "unknown_error"


@dataclass
class OutboundEmail:
    recipient_email: str
    subject: str
    template_name: str
    recipient_user_id: int | None = None
    email_type: str = "general"
    template_context: dict[str, Any] = field(default_factory=dict)
    text_body: str = ""
    html_body: str = ""
    dedup_key: str | None = None
    token_id: int | None = None


@dataclass
class EmailDeliveryResult:
    success: bool
    status: EmailDeliveryStatus
    provider_name: str
    notification_id: str | None = None
    provider_message_id: str | None = None
    attempt_count: int = 1
    failure_category: FailureCategory | None = None
    error_detail: str | None = None
    is_test_mode: bool = False
    completed_at: datetime | None = None
