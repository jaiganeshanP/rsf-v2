import re
import pytest
from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.config import get_settings
from app.database import Base, get_db
from app.main import app
from app.models import EmailNotification, SecurityToken, User
from app.services.email.provider import SmtpEmailProvider, TestEmailProvider
from app.services.email.types import FailureCategory, EmailDeliveryStatus
from app.services.token_service import hash_token


@pytest.fixture(autouse=True)
def clean_test_mailbox():
    TestEmailProvider.clear()
    yield
    TestEmailProvider.clear()


@pytest.fixture()
def client(monkeypatch):
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

    def override_db():
        with TestingSessionLocal() as s:
            yield s

    settings = get_settings()
    monkeypatch.setattr(settings, "email_testing_mode", True)
    monkeypatch.setattr(settings, "expose_reset_link_in_response", True)
    monkeypatch.setattr(settings, "email_provider_type", "test")
    monkeypatch.setattr(settings, "frontend_base_url", "http://localhost:3000")

    app.dependency_overrides[get_db] = override_db
    test_client = TestClient(app)
    test_client.db_session = TestingSessionLocal
    try:
        yield test_client
    finally:
        app.dependency_overrides.clear()


# ==============================================================================
# POSITIVE TESTS
# ==============================================================================

def test_positive_registered_user_password_reset(client: TestClient):
    """
    Positive flow:
    - Registered user requests password reset
    - Token generated and stored securely (token_hash in DB, plaintext not in DB)
    - Email accepted by configured provider
    - Reset link opens correct frontend route (/forgot-password?token=...)
    - Valid token allows password update
    - New password works
    - Old password fails
    - Used token cannot be reused
    """
    # 1. Register user
    signup_res = client.post(
        "/api/v1/auth/signup",
        json={"email": "alice@corp.local", "full_name": "Alice Engineer", "password": "OriginalPass1!"},
    )
    assert signup_res.status_code == 201

    # 2. Request password reset
    forgot_res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "alice@corp.local"},
    )
    assert forgot_res.status_code == 200
    data = forgot_res.json()
    assert data["status"] == "ok"
    assert "If an account exists for this email" in data["message"]
    raw_token = data["reset_token"]
    assert raw_token

    # 3. Verify token persistence: only hashed token in database, plaintext NEVER in database
    with client.db_session() as db:
        hashed = hash_token(raw_token)
        token_entry = db.execute(
            select(SecurityToken).where(SecurityToken.token_hash == hashed)
        ).scalar_one_or_none()
        assert token_entry is not None
        assert token_entry.token_hash == hashed
        assert token_entry.token_type == "password_reset"
        assert token_entry.is_invalidated is False
        assert token_entry.used_at is None

        # Confirm plaintext raw_token is nowhere in security_tokens table
        all_tokens = db.execute(select(SecurityToken.token_hash)).scalars().all()
        assert raw_token not in all_tokens

    # 4. Verify email accepted by provider and reset link format
    messages = TestEmailProvider.find_messages_to("alice@corp.local")
    reset_emails = [m for m in messages if m["email_type"] == "password_reset"]
    assert len(reset_emails) == 1
    email_data = reset_emails[0]
    expected_link = f"http://localhost:3000/forgot-password?token={raw_token}"
    assert expected_link in email_data["text_body"]
    assert "Password Reset Request" in email_data["subject"]

    # 5. Verify email delivery record in database
    with client.db_session() as db:
        notification = db.execute(
            select(EmailNotification).where(
                EmailNotification.recipient_email == "alice@corp.local",
                EmailNotification.email_type == "password_reset",
            )
        ).scalar_one_or_none()
        assert notification is not None
        assert notification.delivery_status == EmailDeliveryStatus.ACCEPTED_BY_PROVIDER.value
        assert notification.is_testing_mode is True
        assert notification.provider_message_id is not None
        assert notification.attempt_count >= 1

    # 6. Valid token allows password update
    reset_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_token, "new_password": "NewStrongPass2@"},
    )
    assert reset_res.status_code == 200
    assert reset_res.json()["status"] == "ok"
    assert reset_res.json()["email"] == "alice@corp.local"

    # 7. Security alert email was sent
    changed_emails = [m for m in TestEmailProvider.get_messages() if m["email_type"] == "password_changed"]
    assert len(changed_emails) == 1
    assert changed_emails[0]["recipient_email"] == "alice@corp.local"

    # 8. New password works
    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@corp.local", "password": "NewStrongPass2@"},
    )
    assert new_login.status_code == 200
    assert "access_token" in new_login.json()

    # 9. Old password fails
    old_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@corp.local", "password": "OriginalPass1!"},
    )
    assert old_login.status_code == 401

    # 10. Used token cannot be reused
    reuse_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_token, "new_password": "ThirdPassword3#"},
    )
    assert reuse_res.status_code == 400
    assert "already been used" in reuse_res.json()["detail"].lower() or "invalid or expired" in reuse_res.json()["detail"].lower()


# ==============================================================================
# NEGATIVE TESTS
# ==============================================================================

def test_negative_unknown_email_address(client: TestClient):
    """Unknown email returns generic 200 without exposing account existence or token."""
    res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "ghost@nonexistent.domain"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["reset_token"] is None
    assert "If an account exists for this email" in data["message"]


def test_negative_invalid_email(client: TestClient):
    """Invalid email addresses return 422 Unprocessable Entity."""
    res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "not-an-email"},
    )
    assert res.status_code == 422


def test_negative_missing_smtp_configuration(client: TestClient, monkeypatch):
    """Missing SMTP config logs actionable error and surfaces in notification record."""
    settings = get_settings()
    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "email_provider_type", "smtp")
    monkeypatch.setattr(settings, "email_testing_mode", False)

    client.post(
        "/api/v1/auth/signup",
        json={"email": "bob@corp.local", "full_name": "Bob Dev", "password": "Password123!"},
    )
    res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "bob@corp.local"},
    )
    # Generic acknowledgement preserved
    assert res.status_code == 200

    # Operational tracking recorded failure category
    with client.db_session() as db:
        notif = db.execute(
            select(EmailNotification).where(
                EmailNotification.recipient_email == "bob@corp.local",
                EmailNotification.email_type == "password_reset",
            )
        ).scalar_one_or_none()
        assert notif is not None
        assert notif.delivery_status == EmailDeliveryStatus.FAILED.value
        assert notif.failure_category == FailureCategory.CONFIGURATION_MISSING.value
        assert "not configured" in notif.error_detail.lower()


def test_negative_smtp_authentication_failure(client: TestClient):
    """Simulated permanent authentication error stops retries immediately."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "carol@corp.local", "full_name": "Carol", "password": "Password123!"},
    )
    TestEmailProvider.simulate_failure(FailureCategory.AUTHENTICATION_ERROR)

    res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "carol@corp.local"},
    )
    assert res.status_code == 200

    with client.db_session() as db:
        notif = db.execute(
            select(EmailNotification).where(
                EmailNotification.recipient_email == "carol@corp.local",
                EmailNotification.email_type == "password_reset",
            )
        ).scalar_one_or_none()
        assert notif is not None
        assert notif.delivery_status == EmailDeliveryStatus.FAILED.value
        assert notif.failure_category == FailureCategory.AUTHENTICATION_ERROR.value
        # Permanent failure must NOT retry repeatedly
        assert notif.attempt_count == 1


def test_negative_provider_timeout_and_retries(client: TestClient):
    """Temporary timeout triggers bounded retries up to max_attempts."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "dave@corp.local", "full_name": "Dave", "password": "Password123!"},
    )
    # Simulate 3 consecutive connection timeouts (all retry attempts)
    TestEmailProvider.simulate_failure(FailureCategory.CONNECTION_TIMEOUT)
    TestEmailProvider.simulate_failure(FailureCategory.CONNECTION_TIMEOUT)
    TestEmailProvider.simulate_failure(FailureCategory.CONNECTION_TIMEOUT)

    res = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "dave@corp.local"},
    )
    assert res.status_code == 200

    with client.db_session() as db:
        notif = db.execute(
            select(EmailNotification).where(
                EmailNotification.recipient_email == "dave@corp.local",
                EmailNotification.email_type == "password_reset",
            )
        ).scalar_one_or_none()
        assert notif is not None
        assert notif.delivery_status == EmailDeliveryStatus.FAILED.value
        assert notif.attempt_count == 3  # bounded retries reached max


def test_negative_expired_token(client: TestClient):
    """Expired token cannot update password."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "eve@corp.local", "full_name": "Eve", "password": "Password123!"},
    )
    forgot_res = client.post("/api/v1/auth/forgot-password", json={"email": "eve@corp.local"})
    raw_token = forgot_res.json()["reset_token"]

    # Backdate token expiration
    with client.db_session() as db:
        tok_hash = hash_token(raw_token)
        tok = db.execute(select(SecurityToken).where(SecurityToken.token_hash == tok_hash)).scalar_one()
        tok.expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
        db.commit()

    res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_token, "new_password": "NewStrongPass99!"},
    )
    assert res.status_code == 400
    assert "invalid or expired" in res.json()["detail"].lower()


def test_negative_modified_token(client: TestClient):
    """Tampered token cannot update password."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "frank@corp.local", "full_name": "Frank", "password": "Password123!"},
    )
    forgot_res = client.post("/api/v1/auth/forgot-password", json={"email": "frank@corp.local"})
    raw_token = forgot_res.json()["reset_token"]

    # Modify the token string
    tampered = raw_token[:-4] + "XXXX"
    res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": tampered, "new_password": "NewStrongPass99!"},
    )
    assert res.status_code == 400


def test_negative_duplicate_request_invalidates_prior_token(client: TestClient):
    """Second request invalidates first outstanding token."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "grace@corp.local", "full_name": "Grace", "password": "Password123!"},
    )
    res1 = client.post("/api/v1/auth/forgot-password", json={"email": "grace@corp.local"})
    token1 = res1.json()["reset_token"]

    res2 = client.post("/api/v1/auth/forgot-password", json={"email": "grace@corp.local"})
    token2 = res2.json()["reset_token"]

    assert token1 != token2

    # Attempting to use token1 must fail
    fail_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": token1, "new_password": "NewPassGrace1!"},
    )
    assert fail_res.status_code == 400

    # Token2 succeeds
    ok_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": token2, "new_password": "NewPassGrace1!"},
    )
    assert ok_res.status_code == 200


def test_negative_rate_limit_exceeded(client: TestClient):
    """Exceeding 3 reset requests in 15 minutes returns 429 Too Many Requests."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "heidi@corp.local", "full_name": "Heidi", "password": "Password123!"},
    )
    # First 3 attempts succeed
    for _ in range(3):
        r = client.post("/api/v1/auth/forgot-password", json={"email": "heidi@corp.local"})
        assert r.status_code == 200

    # 4th attempt exceeds rate limit
    r4 = client.post("/api/v1/auth/forgot-password", json={"email": "heidi@corp.local"})
    assert r4.status_code == 429
    assert "too many" in r4.json()["detail"].lower()


def test_negative_password_policy_validation(client: TestClient):
    """Weak passwords that violate policy are rejected with 422."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "ivan@corp.local", "full_name": "Ivan", "password": "Password123!"},
    )
    res = client.post("/api/v1/auth/forgot-password", json={"email": "ivan@corp.local"})
    raw_token = res.json()["reset_token"]

    # Short password
    r1 = client.post("/api/v1/auth/reset-password", json={"token": raw_token, "new_password": "short"})
    assert r1.status_code == 422

    # Trivial password
    r2 = client.post("/api/v1/auth/reset-password", json={"token": raw_token, "new_password": "password123"})
    assert r2.status_code == 422


def test_session_invalidation_after_password_reset(client: TestClient):
    """Password reset increments token_version and invalidates prior JWT bearer tokens."""
    signup_res = client.post(
        "/api/v1/auth/signup",
        json={"email": "judy@corp.local", "full_name": "Judy", "password": "OriginalPass1!"},
    )
    old_token = signup_res.json()["access_token"]

    # Verify old session works
    assert client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_token}"}).status_code == 200

    # Reset password
    req = client.post("/api/v1/auth/forgot-password", json={"email": "judy@corp.local"})
    reset_tok = req.json()["reset_token"]
    client.post("/api/v1/auth/reset-password", json={"token": reset_tok, "new_password": "BrandNewPass2@"})

    # Old session is now invalidated
    stale_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_token}"})
    assert stale_res.status_code == 401
    assert "session invalidated" in stale_res.json()["detail"].lower()


def test_email_verification_and_resend_workflow(client: TestClient):
    """New account email verification and resend verification flow."""
    client.post(
        "/api/v1/auth/signup",
        json={"email": "kevin@corp.local", "full_name": "Kevin", "password": "Password123!"},
    )
    # Verification email was queued on signup
    msgs = TestEmailProvider.find_messages_to("kevin@corp.local")
    verify_msgs = [m for m in msgs if m["email_type"] == "email_verification"]
    assert len(verify_msgs) >= 1

    # Extract token from verify link
    link = verify_msgs[0]["template_context"]["verify_link"]
    token_match = re.search(r"verified_token=([^&]+)", link)
    assert token_match
    verify_token = token_match.group(1)

    # Verify email
    v_res = client.post("/api/v1/auth/verify-email", json={"token": verify_token})
    assert v_res.status_code == 200
    assert v_res.json()["status"] == "ok"

    # Resend verification endpoint works
    resend = client.post("/api/v1/auth/resend-verification", json={"email": "kevin@corp.local"})
    assert resend.status_code == 200
    assert "verification instructions" in resend.json()["message"].lower()


def test_email_address_change_workflow(client: TestClient):
    """Email change workflow: request with current password, receive token, confirm change."""
    signup = client.post(
        "/api/v1/auth/signup",
        json={"email": "laura.old@corp.local", "full_name": "Laura", "password": "Password123!"},
    )
    token = signup.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Request email change
    req = client.post(
        "/api/v1/auth/change-email",
        headers=headers,
        json={"current_password": "Password123!", "new_email": "laura.new@corp.local"},
    )
    assert req.status_code == 200

    # Token sent to new email
    msgs = TestEmailProvider.find_messages_to("laura.new@corp.local")
    change_msgs = [m for m in msgs if m["email_type"] == "email_change"]
    assert len(change_msgs) == 1
    link = change_msgs[0]["template_context"]["verify_link"]
    chg_token = re.search(r"email_change_token=([^&]+)", link).group(1)

    # Confirm email change
    confirm = client.post("/api/v1/auth/verify-email-change", json={"token": chg_token})
    assert confirm.status_code == 200
    assert confirm.json()["email"] == "laura.new@corp.local"

    # Can now sign in with new email
    login_new = client.post(
        "/api/v1/auth/login",
        json={"email": "laura.new@corp.local", "password": "Password123!"},
    )
    assert login_new.status_code == 200


def test_admin_email_monitoring_and_health(client: TestClient):
    """Admin delivery history and health monitoring endpoints."""
    # Create platform admin user
    with client.db_session() as db:
        from app.auth import hash_password
        admin = User(
            email="admin@roleskillframework.local",
            full_name="Platform Admin",
            hashed_password=hash_password("AdminPass123!"),
            role="super_admin",
            is_active=True,
        )
        db.add(admin)
        db.commit()

    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@roleskillframework.local", "password": "AdminPass123!"},
    )
    admin_token = admin_login.json()["access_token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Generate an email event
    client.post(
        "/api/v1/auth/signup",
        json={"email": "monitored@corp.local", "full_name": "Monitored", "password": "Password123!"},
    )

    # 1. Admin email health
    health = client.get("/api/v1/admin/email-health", headers=headers)
    assert health.status_code == 200
    h_data = health.json()
    assert "status" in h_data
    assert "total_accepted" in h_data
    assert "is_test_mode" in h_data

    # 2. Admin email deliveries list
    deliveries = client.get("/api/v1/admin/email-deliveries", headers=headers)
    assert deliveries.status_code == 200
    d_data = deliveries.json()
    assert "items" in d_data
    assert d_data["total"] >= 1
