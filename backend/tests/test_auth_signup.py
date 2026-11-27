"""
Auth signup, login, forgot-password, reset-password tests.

Uses in-memory SQLite + TestEmailProvider so no SMTP server is required.
EMAIL_TESTING_MODE=true is set via monkeypatch so the security token service
returns the raw token in the response.
"""
import pytest
from contextlib import contextmanager
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.database import Base, get_db
from app.config import get_settings
from app.main import app
from app.services.email.provider import TestEmailProvider
from app.services.email import get_email_provider


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------

@pytest.fixture(autouse=True)
def clear_test_mailbox():
    """Reset TestEmailProvider mailbox before every test."""
    TestEmailProvider.clear()
    yield
    TestEmailProvider.clear()


@pytest.fixture()
def auth_client(monkeypatch):
    """In-memory SQLite client + TestEmailProvider override."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    def override_db():
        with Session() as s:
            yield s

    # Wire in test email provider and expose_reset_link_in_response so test
    # can retrieve the token without an actual SMTP server.
    from app.config import get_settings
    monkeypatch.setattr(get_settings(), "email_testing_mode", True)
    monkeypatch.setattr(get_settings(), "expose_reset_link_in_response", True)
    monkeypatch.setattr(get_settings(), "email_provider_type", "test")
    monkeypatch.setattr(get_settings(), "smtp_host", "")  # ensure SMTP not used

    app.dependency_overrides[get_db] = override_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


# ------------------------------------------------------------------
# Tests
# ------------------------------------------------------------------

def test_signup_login_me_and_logout(auth_client: TestClient):
    # Short password rejected
    bad_pw = auth_client.post(
        "/api/v1/auth/signup",
        json={"email": "user@example.com", "full_name": "Alex Doe", "password": "short"},
    )
    assert bad_pw.status_code == 422

    # Valid signup creates account and returns token
    signup = auth_client.post(
        "/api/v1/auth/signup",
        json={
            "email": "Alex@Example.com",
            "full_name": "Alex Doe",
            "password": "Str0ngPa$$123",
        },
    )
    assert signup.status_code == 201, signup.text
    body = signup.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["email"] == "alex@example.com"
    assert body["user"]["full_name"] == "Alex Doe"
    token = body["access_token"]

    # Duplicate email returns 409
    dup = auth_client.post(
        "/api/v1/auth/signup",
        json={
            "email": "alex@example.com",
            "full_name": "Alex Duplicate",
            "password": "Str0ngPa$$123",
        },
    )
    assert dup.status_code == 409

    # /auth/me requires valid bearer token
    assert auth_client.get("/api/v1/auth/me").status_code == 401
    me = auth_client.get(
        "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert me.status_code == 200
    assert me.json()["email"] == "alex@example.com"

    # Login fails on wrong password, succeeds on right password
    bad_login = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "alex@example.com", "password": "wrongpassword"},
    )
    assert bad_login.status_code == 401

    good_login = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "alex@example.com", "password": "Str0ngPa$$123"},
    )
    assert good_login.status_code == 200
    assert good_login.json()["user"]["email"] == "alex@example.com"

    logout = auth_client.post(
        "/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"}
    )
    assert logout.status_code == 200


def test_forgot_and_reset_password_flow(auth_client: TestClient):
    signup = auth_client.post(
        "/api/v1/auth/signup",
        json={
            "email": "resetuser@example.com",
            "full_name": "Reset Tester",
            "password": "Init1al!Pass",
        },
    )
    assert signup.status_code == 201, signup.text

    # Unknown email returns generic 200 — no reset_token leaked
    unknown = auth_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nobody@example.com"},
    )
    assert unknown.status_code == 200
    assert unknown.json()["reset_token"] is None

    # Valid email → token returned (testing mode / expose flag)
    req = auth_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "resetuser@example.com"},
    )
    assert req.status_code == 200, req.text
    reset_token = req.json()["reset_token"]
    assert reset_token, f"Expected reset_token in response; got: {req.json()}"

    # Verify an email was dispatched (accepted by test provider)
    messages = TestEmailProvider.find_messages_to("resetuser@example.com")
    # 1 signup verification + 1 password reset
    reset_msgs = [m for m in messages if m["email_type"] == "password_reset"]
    assert len(reset_msgs) >= 1, "Expected at least 1 password_reset email in test mailbox"

    # Reset password with valid token
    rst = auth_client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": "NewStr0ng!Pass2"},
    )
    assert rst.status_code == 200, rst.text
    assert rst.json()["email"] == "resetuser@example.com"

    # Security alert email dispatched
    alert_msgs = [m for m in TestEmailProvider.get_messages() if m["email_type"] == "password_changed"]
    assert len(alert_msgs) >= 1, "Expected password_changed alert email"

    # Old password fails, new password succeeds
    old_login = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "resetuser@example.com", "password": "Init1al!Pass"},
    )
    assert old_login.status_code == 401

    new_login = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "resetuser@example.com", "password": "NewStr0ng!Pass2"},
    )
    assert new_login.status_code == 200

    # Reusing the already-used reset token fails with 400
    reuse = auth_client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": "AnotherPass789!"},
    )
    assert reuse.status_code == 400


def test_enumeration_protection(auth_client: TestClient):
    """Unknown email returns same 200 response — no timing or content leak."""
    r = auth_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "doesnotexist@example.com"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert "reset_token" in body
    assert body["reset_token"] is None
    assert "If an account exists" in body["message"]


def test_invalid_token_rejected(auth_client: TestClient):
    """Random tokens are rejected with 400."""
    r = auth_client.post(
        "/api/v1/auth/reset-password",
        json={"token": "completely_invalid_token_string_xyz", "new_password": "NewPass1!"},
    )
    assert r.status_code == 400


def test_expired_token_rejected(auth_client: TestClient, monkeypatch):
    """Expired tokens are rejected cleanly."""
    signup = auth_client.post(
        "/api/v1/auth/signup",
        json={"email": "exptest@example.com", "full_name": "Exp Tester", "password": "Init1al!Pass"},
    )
    assert signup.status_code == 201

    req = auth_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "exptest@example.com"},
    )
    assert req.status_code == 200
    reset_token = req.json()["reset_token"]
    assert reset_token

    # Backdate the token's expires_at to simulate expiry
    from app.services.token_service import hash_token
    from app.models import SecurityToken
    from sqlalchemy import select
    from datetime import datetime, timedelta, timezone

    with contextmanager(auth_client.app.dependency_overrides[get_db])() as db:
        tok_hash = hash_token(reset_token)
        record = db.execute(
            select(SecurityToken).where(SecurityToken.token_hash == tok_hash)
        ).scalar_one_or_none()
        assert record is not None
        record.expires_at = datetime.now(timezone.utc) - timedelta(seconds=1)
        db.commit()

    r = auth_client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": "NewPass1!"},
    )
    assert r.status_code == 400


def test_duplicate_reset_request_invalidates_prior_tokens(auth_client: TestClient):
    """A second reset request invalidates the first token."""
    signup = auth_client.post(
        "/api/v1/auth/signup",
        json={"email": "duptest@example.com", "full_name": "Dup Tester", "password": "Init1al!Pass"},
    )
    assert signup.status_code == 201

    req1 = auth_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "duptest@example.com"},
    )
    token1 = req1.json()["reset_token"]

    req2 = auth_client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "duptest@example.com"},
    )
    token2 = req2.json()["reset_token"]

    assert token2, "Second token should be issued"
    assert token1 != token2, "Tokens should be different"

    # First token invalidated — using it should fail
    r = auth_client.post(
        "/api/v1/auth/reset-password",
        json={"token": token1, "new_password": "NewPass1!"},
    )
    assert r.status_code == 400, f"Expected 400 for invalidated first token; got {r.status_code}: {r.text}"

    # Second token still valid
    r2 = auth_client.post(
        "/api/v1/auth/reset-password",
        json={"token": token2, "new_password": "NewPass2!"},
    )
    assert r2.status_code == 200


def test_smtp_config_missing_logs_actionable_error(auth_client: TestClient, monkeypatch, caplog):
    """Missing SMTP config is surfaced as actionable error — not silently swallowed."""
    import logging
    monkeypatch.setattr(get_settings(), "smtp_host", "")
    monkeypatch.setattr(get_settings(), "email_provider_type", "smtp")
    monkeypatch.setattr(get_settings(), "email_testing_mode", False)

    signup = auth_client.post(
        "/api/v1/auth/signup",
        json={"email": "smtptest@example.com", "full_name": "SMTP Tester", "password": "Init1al!Pass"},
    )
    assert signup.status_code == 201

    with caplog.at_level(logging.WARNING, logger="app.email"):
        req = auth_client.post(
            "/api/v1/auth/forgot-password",
            json={"email": "smtptest@example.com"},
        )

    # Still returns 200 (no enumeration leak)
    assert req.status_code == 200
    # Error is logged
    smtp_errors = [r for r in caplog.records if "configuration_missing" in r.getMessage().lower()
                   or "not configured" in r.getMessage().lower()
                   or "smtp_host" in r.getMessage().lower()]
    assert len(smtp_errors) >= 1, "Expected actionable SMTP configuration error in logs"
