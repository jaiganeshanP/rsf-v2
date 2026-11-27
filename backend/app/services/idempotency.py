"""Enterprise Idempotency Protection for RSF API mutations."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any
from fastapi import HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import IdempotencyRecord


class IdempotencyService:
    @staticmethod
    def compute_hash(payload: bytes | str) -> str:
        if isinstance(payload, str):
            payload = payload.encode("utf-8")
        return hashlib.sha256(payload).hexdigest()

    @classmethod
    def check_or_start(
        cls,
        db: Session,
        key: str,
        endpoint: str,
        request_hash: str,
        tenant_id: str | None = None,
        ttl_hours: int = 24,
    ) -> IdempotencyRecord | None:
        """
        Checks if an idempotency key exists:
        - If PROCESSING: raises HTTP 409
        - If COMPLETED: returns the completed record (to replay)
        - If not exists: inserts a new record with status PROCESSING and returns None
        """
        now = datetime.now(timezone.utc)
        record = db.get(IdempotencyRecord, key)

        if record:
            # Check expiration
            if record.expires_at < now:
                # Expired: delete and re-allow
                db.delete(record)
                db.commit()
                record = None

        if record:
            if record.status == "PROCESSING":
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={
                        "code": "REQUEST_IN_PROGRESS",
                        "message": "A request with this idempotency key is currently being processed.",
                    },
                )
            if record.status == "COMPLETED":
                if record.request_hash != request_hash:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail={
                            "code": "IDEMPOTENCY_PAYLOAD_MISMATCH",
                            "message": "Idempotency key was previously used with a different request payload.",
                        },
                    )
                return record

        # Register new in-progress record
        new_record = IdempotencyRecord(
            idempotency_key=key,
            tenant_id=tenant_id,
            endpoint=endpoint,
            request_hash=request_hash,
            status="PROCESSING",
            created_at=now,
            expires_at=now + timedelta(hours=ttl_hours),
        )
        db.add(new_record)
        db.commit()
        return None

    @classmethod
    def complete(
        cls,
        db: Session,
        key: str,
        status_code: int,
        response_body: str | dict[str, Any] | None,
    ) -> None:
        record = db.get(IdempotencyRecord, key)
        if record:
            record.status = "COMPLETED"
            record.response_status = status_code
            if isinstance(response_body, (dict, list)):
                record.response_body = json.dumps(response_body)
            else:
                record.response_body = str(response_body) if response_body is not None else None
            db.commit()

    @classmethod
    def fail(cls, db: Session, key: str) -> None:
        record = db.get(IdempotencyRecord, key)
        if record:
            db.delete(record)
            db.commit()
