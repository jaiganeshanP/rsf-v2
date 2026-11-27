from __future__ import annotations

import base64
import hashlib
import hmac
import re
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import CrawlLog, CrawlPage, DataChangeHistory, DataSource

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4})")
_SECRET_RE = re.compile(
    r"(?i)\b(bearer\s+[A-Za-z0-9._-]+|api[_-]?key[\"':=\s]+[A-Za-z0-9._-]+|password[\"':=\s]+\S+|token[\"':=\s]+[A-Za-z0-9._-]+)"
)


def _derive_key() -> bytes:
    settings = get_settings()
    material = settings.credential_encryption_key or settings.jwt_secret_key
    return hashlib.sha256(material.encode("utf-8")).digest()


def _keystream(enc_key: bytes, nonce: bytes, length: int) -> bytes:
    blocks = bytearray()
    counter = 0
    while len(blocks) < length:
        block = hashlib.sha256(enc_key + nonce + counter.to_bytes(4, "big")).digest()
        blocks.extend(block)
        counter += 1
    return bytes(blocks[:length])


def encrypt_secret(plaintext: str) -> str:
    """Authenticated stream cipher (SHA256-CTR + HMAC-SHA256) with zero external deps."""
    if not plaintext:
        return ""
    master = _derive_key()
    enc_key = hashlib.sha256(master + b":enc").digest()
    mac_key = hashlib.sha256(master + b":mac").digest()
    nonce = secrets.token_bytes(16)
    raw = plaintext.encode("utf-8")
    stream = _keystream(enc_key, nonce, len(raw))
    ciphertext = bytes(a ^ b for a, b in zip(raw, stream))
    tag = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    blob = base64.urlsafe_b64encode(nonce + tag + ciphertext).decode("ascii")
    return f"v1:{blob}"


def decrypt_secret(token: str | None) -> str | None:
    if not token:
        return None
    if not token.startswith("v1:"):
        raise ValueError("Unsupported encrypted secret envelope")
    raw = base64.urlsafe_b64decode(token[3:].encode("ascii"))
    if len(raw) < 48:
        raise ValueError("Corrupted encrypted secret payload")
    nonce = raw[:16]
    tag = raw[16:48]
    ciphertext = raw[48:]
    master = _derive_key()
    enc_key = hashlib.sha256(master + b":enc").digest()
    mac_key = hashlib.sha256(master + b":mac").digest()
    expected = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        raise ValueError("Credential integrity verification failed")
    stream = _keystream(enc_key, nonce, len(ciphertext))
    return bytes(a ^ b for a, b in zip(ciphertext, stream)).decode("utf-8")


def mask_secret_hint(plaintext: str | None) -> str | None:
    if not plaintext:
        return None
    clean = plaintext.strip()
    if len(clean) <= 4:
        return "****"
    return f"****{clean[-4:]}"


def redact_secrets(value: Any) -> Any:
    """Scrub credentials, bearer tokens, passwords, and API keys before logging."""
    if isinstance(value, str):
        return _SECRET_RE.sub("[REDACTED_SECRET]", value)
    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for k, v in value.items():
            key_l = str(k).lower()
            if any(tok in key_l for tok in ("password", "secret", "token", "authorization", "api_key", "credential")):
                cleaned[str(k)] = "[REDACTED_SECRET]"
            else:
                cleaned[str(k)] = redact_secrets(v)
        return cleaned
    if isinstance(value, list):
        return [redact_secrets(v) for v in value]
    return value


def redact_pii(text: str | None) -> tuple[str, bool]:
    """Minimize personal data (emails, phone numbers) in stored page/posting text."""
    if not text:
        return "", False
    redacted = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    redacted = _PHONE_RE.sub("[REDACTED_PHONE]", redacted)
    return redacted, redacted != text


def is_domain_allowed(url: str, primary_domain: str, allowlist: list[str] | None = None) -> bool:
    parsed = urlparse(url.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False
    host = parsed.hostname.lower().strip(".")
    allowed_hosts = {primary_domain.lower().strip(".")}
    for entry in allowlist or []:
        if entry:
            allowed_hosts.add(str(entry).lower().strip("."))
    for allowed in allowed_hosts:
        if host == allowed or host.endswith(f".{allowed}"):
            return True
    return False


def write_crawl_log(
    db: Session,
    *,
    level: str,
    category: str,
    message: str,
    source_id: int | None = None,
    crawl_job_id: int | None = None,
    suggested_action: str | None = None,
    context: dict[str, Any] | None = None,
) -> CrawlLog:
    row = CrawlLog(
        source_id=source_id,
        crawl_job_id=crawl_job_id,
        level=level.upper(),
        category=category,
        message=str(redact_secrets(message)),
        suggested_action=suggested_action,
        context_json=redact_secrets(context or {}),
    )
    db.add(row)
    return row


def write_change_history(
    db: Session,
    *,
    entity_table: str,
    entity_id: str,
    change_type: str,
    source_id: int | None = None,
    actor_user_id: int | None = None,
    before: dict[str, Any] | None = None,
    after: dict[str, Any] | None = None,
    reason: str | None = None,
) -> DataChangeHistory:
    row = DataChangeHistory(
        source_id=source_id,
        entity_table=entity_table,
        entity_id=str(entity_id),
        change_type=change_type,
        actor_user_id=actor_user_id,
        before_json=redact_secrets(before) if before is not None else None,
        after_json=redact_secrets(after) if after is not None else None,
        reason=reason,
    )
    db.add(row)
    return row


def apply_retention_policy(db: Session, source: DataSource) -> int:
    """Purge raw crawled HTML snapshots beyond source retention_days while retaining audit logs."""
    days = max(7, int(source.retention_days or 180))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    res = db.execute(
        delete(CrawlPage).where(CrawlPage.source_id == source.id, CrawlPage.fetched_at < cutoff)
    )
    return int(res.rowcount or 0)

