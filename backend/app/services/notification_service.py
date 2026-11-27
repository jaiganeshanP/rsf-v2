"""Notification Service & Inbox Management (Capability 11)

Centralized in-app inbox notifying users of pending governance actions,
framework reviews, and competency validation requests.
"""
from __future__ import annotations

from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import User, UserNotification


def create_notification(
    db: Session,
    *,
    user_id: int,
    tenant_id: str | None,
    category: str,
    title: str,
    message: str,
    action_url: str | None = None,
) -> UserNotification:
    """Create and persist an in-app notification."""
    notif = UserNotification(
        user_id=user_id,
        tenant_id=tenant_id,
        category=category,
        title=title,
        message=message,
        action_url=action_url,
        is_read=False,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def list_user_notifications(
    db: Session,
    user: User,
    unread_only: bool = False,
    limit: int = 50,
) -> dict[str, Any]:
    """Retrieve notifications for authenticated user with unread counter."""
    stmt = (
        select(UserNotification)
        .where(UserNotification.user_id == user.id)
        .order_by(UserNotification.created_at.desc())
        .limit(limit)
    )
    if unread_only:
        stmt = stmt.where(UserNotification.is_read == False)

    items = db.execute(stmt).scalars().all()

    unread_count = db.execute(
        select(func.count())
        .select_from(UserNotification)
        .where(UserNotification.user_id == user.id, UserNotification.is_read == False)
    ).scalar_one()

    return {
        "notifications": [
            {
                "id": n.id,
                "user_id": n.user_id,
                "tenant_id": n.tenant_id,
                "category": n.category,
                "title": n.title,
                "message": n.message,
                "action_url": n.action_url,
                "is_read": n.is_read,
                "created_at": n.created_at.isoformat(),
            }
            for n in items
        ],
        "unread_count": int(unread_count),
    }


def mark_notification_as_read(
    db: Session,
    notification_id: int,
    user: User,
) -> dict[str, Any]:
    """Mark a single notification as read."""
    notif = db.get(UserNotification, notification_id)
    if not notif:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Notification {notification_id} not found",
        )
    if notif.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot modify notification of another user",
        )
    notif.is_read = True
    db.commit()
    return {"id": notif.id, "is_read": True}


def mark_all_notifications_as_read(
    db: Session,
    user: User,
) -> dict[str, Any]:
    """Mark all user's notifications as read."""
    items = db.execute(
        select(UserNotification).where(
            UserNotification.user_id == user.id,
            UserNotification.is_read == False,
        )
    ).scalars().all()
    count = 0
    for item in items:
        item.is_read = True
        count += 1
    db.commit()
    return {"marked_read_count": count}
