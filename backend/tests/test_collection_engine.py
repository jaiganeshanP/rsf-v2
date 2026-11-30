from __future__ import annotations

import threading
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import (
    Category,
    Country,
    CrawlJob,
    CrawlLog,
    DataQuality,
    DataSource,
    Language,
    MarketJobPosting,
    NormalizedData,
    ReviewQueue,
    User,
)
from app.services.collection.permissions import classify_source_permissions
from app.services.collection.registry import seed_global_sources_registry
from app.services.collection.scheduler import run_due_crawls
from app.services.collection.security import decrypt_secret, redact_secrets
from app.services.market_research import research_role_jd_evidence
from app.services.validator import calculate_confidence_score


@pytest.fixture()
def client_and_db():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = TestingSession()

    admin = User(
        email="platform@rsf.local",
        full_name="Platform Admin",
        hashed_password=hash_password("admin-pass-123"),
        role="platform_admin",
    )
    emp = User(
        email="emp@rsf.local",
        full_name="Employee User",
        hashed_password=hash_password("emp-pass-123"),
        role="employee",
    )
    db.add_all([admin, emp])
    db.commit()

    def _override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as client:
        yield client, db
    app.dependency_overrides.clear()
    db.close()


def _auth_headers(client: TestClient, email: str = "platform@rsf.local", password: str = "admin-pass-123") -> dict[str, str]:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_registry_seeds_520_plus_sources_and_blocks_duplicate_domains(client_and_db):
    client, db = client_and_db
    headers = _auth_headers(client)

    res = client.post("/api/v1/collection/registry/seed", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["total_sources"] >= 520

    # Verify countries, languages, all 11 categories, and that NO source is pre-activated
    assert db.query(Country).count() >= 40
    assert db.query(Language).count() >= 20
    assert db.query(Category).count() >= 11
    assert db.query(DataSource).filter(DataSource.is_active.is_(True)).count() == 0

    # Manual registration + encrypted credential handling + duplicate domain detection
    create1 = client.post(
        "/api/v1/collection/sources",
        headers=headers,
        json={
            "name": "Example Tech Jobs",
            "base_url": "https://www.examplejobs.org/jobs",
            "country_code": "US",
            "language_code": "en",
            "category_slug": "job_portals",
            "raw_credential": "super-secret-api-token-9876",
        },
    )
    assert create1.status_code == 201
    src_id = create1.json()["source"]["id"]
    assert create1.json()["source"]["is_active"] is False
    assert create1.json()["source"]["status"] == "MANUAL_REVIEW"

    # Detail masks secrets while storing encrypted token cleanly
    detail = client.get(f"/api/v1/collection/sources/{src_id}", headers=headers).json()
    assert detail["crawler_config"]["has_encrypted_credentials"] is True
    assert detail["crawler_config"]["credential_hint"] == "****9876"
    assert "super-secret-api-token-9876" not in str(detail)
    src_row = db.get(DataSource, src_id)
    assert src_row is not None and src_row.crawler_config is not None
    assert decrypt_secret(src_row.crawler_config.encrypted_credentials) == "super-secret-api-token-9876"

    # Duplicate registration with www/http variant triggers HTTP 409 conflict
    create_dup = client.post(
        "/api/v1/collection/sources",
        headers=headers,
        json={
            "name": "Example Tech Jobs Mirror",
            "base_url": "http://examplejobs.org/careers",
            "country_code": "US",
            "language_code": "en",
            "category_slug": "job_portals",
        },
    )
    assert create_dup.status_code == 409
    assert create_dup.json()["duplicate_domain_detected"] is True

    # Verify secret redaction in logs
    sanitized = redact_secrets({"Authorization": "Bearer secret123", "msg": "api_key=abc123xyz ok"})
    assert "secret123" not in str(sanitized)
    assert "abc123xyz" not in str(sanitized)


def test_permission_classification_and_compliance_enforcement(client_and_db):
    client, db = client_and_db
    headers = _auth_headers(client)
    seed_global_sources_registry(db, target_min_sources=60)

    reg = client.post(
        "/api/v1/collection/sources",
        headers=headers,
        json={
            "name": "Restricted Portal",
            "base_url": "https://restricted-portal.test",
            "country_code": "GB",
            "language_code": "en",
            "category_slug": "job_portals",
        },
    )
    src_id = reg.json()["source"]["id"]
    src = db.get(DataSource, src_id)
    assert src is not None

    # robots.txt Disallow: / -> BLOCKED and refused by crawler
    perm = classify_source_permissions(
        db,
        src,
        robots_fetcher=lambda _u: (200, "User-agent: *\nDisallow: /\nCrawl-delay: 10\n"),
    )
    db.commit()
    assert perm.permission_status == "BLOCKED"
    assert perm.robots_allowed is False
    assert perm.crawl_delay_seconds == 10.0

    crawl_resp = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers)
    assert crawl_resp.status_code == 200
    assert crawl_resp.json()["status"] == "BLOCKED_BY_POLICY"

    # Login/Paywall -> AUTHORIZATION_REQUIRED
    perm2 = classify_source_permissions(
        db,
        src,
        robots_fetcher=lambda _u: (200, "User-agent: *\nAllow: /\n"),
        signals={"requires_login": True, "has_paywall": True},
    )
    assert perm2.permission_status == "AUTHORIZATION_REQUIRED"

    # CAPTCHA/anti-bot -> BLOCKED
    perm3 = classify_source_permissions(
        db,
        src,
        robots_fetcher=lambda _u: (200, "User-agent: *\nAllow: /\n"),
        signals={"requires_login": False, "has_paywall": False, "has_captcha": True},
    )
    assert perm3.permission_status == "BLOCKED"


def test_end_to_end_live_http_crawl_quality_score_and_self_healing(client_and_db, monkeypatch):
    import ssl
    import httpx

    # This test starts a real plain HTTP loopback server. Its client does not
    # depend on the runner's HTTPS proxy or TLS key-log file.
    original_client = httpx.Client

    def local_fixture_client(*args, **kwargs):
        return original_client(
            *args, **kwargs, trust_env=False,
            verify=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT),
        )

    monkeypatch.setattr(httpx, "Client", local_fixture_client)
    client, db = client_and_db
    seed_global_sources_registry(db, target_min_sources=60)
    headers = _auth_headers(client)
    emp_headers = _auth_headers(client, email="emp@rsf.local", password="emp-pass-123")

    recent_day = (date.today() - timedelta(days=5)).isoformat()
    old_day = (date.today() - timedelta(days=250)).isoformat()

    state = {"mode": "v1"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def do_GET(self):
            if self.path == "/robots.txt":
                body = b"User-agent: *\nAllow: /\nCrawl-delay: 1\n"
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(body)
                return

            if self.path == "/sitemap.xml":
                xml = (
                    f'<?xml version="1.0"?><urlset>'
                    f"<url><loc>http://127.0.0.1:{server.server_port}/page2</loc></url>"
                    f"</urlset>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/xml")
                self.end_headers()
                self.wfile.write(xml)
                return

            if self.path == "/rate-limit":
                self.send_response(429)
                self.end_headers()
                self.wfile.write(b"Too Many Requests")
                return

            if state["mode"] == "v2":
                # Changed HTML structure breaking original .job-listing selector
                html = f"""<!doctype html><html lang="en"><head><title>Careers v2</title></head><body>
                <article class="role-openings">
                  <h3 class="position-name">Senior SEO Analyst</h3>
                  <span class="employer-name">Acme Digital Pvt Ltd</span>
                  <span class="region-loc">Mumbai, India</span>
                  <time datetime="{recent_day}">{recent_day}</time>
                  <p class="skill-req">Requires On-Page SEO, Technical SEO, Keyword Research, Ahrefs and Google Search Console.</p>
                  <a href="/jobs/seo-lead?utm_source=board">Apply</a>
                </article></body></html>""".encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(html)
                return

            if self.path == "/page2":
                # Contains exact duplicate of job-1 plus a dated Java Developer posting (with PII email scrubbed)
                html = f"""<!doctype html><html lang="en"><head><title>Careers Page 2</title></head><body>
                <div class="job-listing">
                  <h2 class="job-title">SEO Analyst</h2>
                  <span class="company">Acme Digital Inc.</span>
                  <span class="location">New York, USA</span>
                  <time class="date" datetime="{recent_day}">{recent_day}</time>
                  <p class="skills">On-Page SEO, Keyword Research, Google Search Console, Ahrefs</p>
                  <a href="/jobs/seo-1?utm_medium=referral">View</a>
                </div>
                <div class="job-listing">
                  <h2 class="job-title">Java Developer</h2>
                  <span class="company">CloudScale Corp</span>
                  <span class="location">London, UK</span>
                  <time class="date" datetime="{old_day}">{old_day}</time>
                  <p class="skills">Java, Spring Boot, SQL, REST APIs. Contact hr.person@example.org or +1-555-234-5678.</p>
                  <a href="/jobs/java-1">View</a>
                </div>
                </body></html>""".encode("utf-8")
            else:
                html = f"""<!doctype html><html lang="en"><head><title>Careers Page 1</title></head><body>
                <div class="job-listing">
                  <h2 class="job-title">SEO Analyst</h2>
                  <span class="company">Acme Digital Inc.</span>
                  <span class="location">New York, US</span>
                  <time class="date" datetime="{recent_day}">{recent_day}</time>
                  <p class="skills">On-Page SEO, Keyword Research, Google Search Console, Ahrefs. Apply: jobs.desk@example.org</p>
                  <a href="/jobs/seo-1?utm_source=homepage">View</a>
                </div>
                </body></html>""".encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        base_url = f"http://127.0.0.1:{server.server_port}"
        # RBAC check: employee cannot register source
        forbidden = client.post(
            "/api/v1/collection/sources",
            headers=emp_headers,
            json={"name": "Unauthorized", "base_url": base_url, "country_code": "US", "language_code": "en", "category_slug": "job_portals"},
        )
        assert forbidden.status_code == 403

        # Register live permitted local portal
        reg = client.post(
            "/api/v1/collection/sources",
            headers=headers,
            json={
                "name": "Local Verified Board",
                "base_url": base_url,
                "country_code": "US",
                "language_code": "en",
                "category_slug": "job_portals",
                "crawl_frequency": "daily",
                "priority": 1,
            },
        )
        assert reg.status_code == 201
        src_id = reg.json()["source"]["id"]

        # Classify via live robots.txt -> APPROVED_PUBLIC
        cls_res = client.post(
            f"/api/v1/collection/sources/{src_id}/classify",
            headers=headers,
            json={"fetch_live_robots": True},
        )
        assert cls_res.status_code == 200
        assert cls_res.json()["permission_status"] == "APPROVED_PUBLIC"
        assert cls_res.json()["robots_allowed"] is True

        # Test extraction & activate
        act_res = client.post(f"/api/v1/collection/sources/{src_id}/test-extract", headers=headers)
        assert act_res.status_code == 200
        act = act_res.json()
        assert act["activated"] is True
        assert act["is_active"] is True
        assert act["job"]["pages_fetched"] == 2
        assert act["job"]["records_extracted"] == 3
        assert act["job"]["duplicates_found"] >= 1  # /jobs/seo-1 across page 1 & page 2!

        # Verify PII minimization, raw vs normalized separation, 5-factor DataQuality, and MarketJobPosting promotion
        recs = client.get(f"/api/v1/collection/records?source_id={src_id}", headers=headers).json()
        assert len(recs) == 3
        seo_recs = [r for r in recs if r["normalized"]["canonical_role"] == "SEO Analyst"]
        assert seo_recs
        q = seo_recs[0]["quality"]
        assert q["completeness_score"] == 100.0
        assert q["validity_score"] == 100.0
        assert q["reliability_score"] >= 80.0
        assert q["freshness_score"] >= 90.0
        assert q["is_factual_accuracy_claim"] is False
        assert "not a guarantee of factual accuracy" in q["confidence_explanation"]

        # Verify MarketJobPosting promotion & integration into Role Skill Framework Confidence Score
        promoted = db.scalars(select(MarketJobPosting)).all()
        assert len(promoted) >= 2
        assert any(p.quality_confidence_avg is not None for p in promoted)
        research = research_role_jd_evidence(
            db,
            role_name="SEO Analyst",
            industry="Global Web Intelligence",
            geography="United States",
            start_date=date.today() - timedelta(days=30),
            end_date=date.today(),
            min_sample_size=1,
        )
        assert research["total_postings"] >= 1
        assert research["skill_research"]["on-page seo"]["confidence_score"] is not None
        # Also verify direct blend helper respects data_quality_score vs baseline
        base_only = calculate_confidence_score(
            mentions=10, total_postings=10, unique_source_count=1, origin="llm_suggested"
        )
        blended = calculate_confidence_score(
            mentions=10, total_postings=10, unique_source_count=1, origin="llm_suggested", data_quality_score=95.0
        )
        assert base_only is not None and blended is not None and blended > base_only

        # Verify DOM Change Detection & Self-Healing workflow
        state["mode"] = "v2"
        drift_job = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers).json()
        assert drift_job["status"] == "NEEDS_REVIEW"
        assert drift_job["records_extracted"] == 0

        rq = client.get("/api/v1/collection/review-queue?status=PENDING", headers=headers).json()
        assert len(rq) == 1
        review_uid = rq[0]["review_uid"]
        assert rq[0]["sample_test_result"]["extracted_count"] >= 1
        assert rq[0]["changed_elements"]

        # Approve self-healing suggestion -> deploys Rule v2 and re-crawls cleanly!
        dec = client.post(
            f"/api/v1/collection/review-queue/{review_uid}/decision",
            headers=headers,
            json={"approve": True, "resolution_note": "Verified v2 article.role-openings selector"},
        )
        assert dec.status_code == 200
        assert dec.json()["status"] == "APPROVED"

        healed_job = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers).json()
        assert healed_job["status"] == "SUCCEEDED"
        assert healed_job["records_extracted"] >= 1

        # Verify scheduling + due run + metrics + overview
        sched = client.post(
            f"/api/v1/collection/sources/{src_id}/schedule",
            headers=headers,
            json={"crawl_frequency": "custom", "custom_interval_hours": 12, "priority": 1},
        )
        assert sched.status_code == 200
        # Force due
        src_obj = db.get(DataSource, src_id)
        assert src_obj is not None
        src_obj.next_scheduled_crawl = None
        db.commit()
        due_jobs = run_due_crawls(db, limit=5)
        assert len(due_jobs) >= 1

        # Verify overview KPIs & Prometheus metrics
        ov = client.get("/api/v1/collection/overview", headers=headers).json()
        assert ov["active_sources"] >= 1
        assert ov["total_pages_collected"] >= 4
        assert ov["total_records_extracted"] >= 5
        assert ov["duplicate_records"] >= 1
        assert ov["data_validation_rate"] > 0

        prom_txt = client.get("/api/v1/collection/metrics", headers=headers).text
        assert "rsf_collection_sources_total" in prom_txt
        assert "rsf_collection_validation_rate" in prom_txt

        # Verify job cancellation & HTTP 429 rate-limit error logging
        queued = CrawlJob(job_uid="JOB-CANCEL-TEST", source_id=src_id, status="QUEUED", priority=5)
        db.add(queued)
        db.commit()
        cancelled = client.post(f"/api/v1/collection/jobs/{queued.id}/cancel", headers=headers).json()
        assert cancelled["status"] == "CANCELLED"

        src_obj.base_url = f"{base_url}/rate-limit"
        db.commit()
        rl_job = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers).json()
        assert rl_job["status"] in ("FAILED", "HTTP_429_RATE_LIMITED")
        logs = client.get(f"/api/v1/collection/logs?level=ERROR&source_id={src_id}", headers=headers).json()
        assert any(lg["category"] == "RATE_LIMITED" and lg["suggested_action"] for lg in logs)
    finally:
        server.shutdown()


def test_source_status_scenarios_and_admin_review_workflow(client_and_db):
    """Verify APPROVED, MANUAL_REVIEW, REJECTED, and DISABLED source scenarios,
    actionable policy block messages, Admin Review workflow, audit logging,
    and retry eligibility gates.
    """
    client, db = client_and_db
    seed_global_sources_registry(db, target_min_sources=10)
    headers = _auth_headers(client)

    # 1. Register a new source: Starts in MANUAL_REVIEW
    reg_res = client.post(
        "/api/v1/collection/sources",
        headers=headers,
        json={
            "name": "Acme Tech Careers",
            "base_url": "https://careers.acme-tech.test/jobs",
            "country_code": "US",
            "language_code": "en",
            "category_slug": "job_portals",
        },
    )
    assert reg_res.status_code == 201
    src_id = reg_res.json()["source"]["id"]
    source = db.get(DataSource, src_id)
    assert source is not None
    assert source.status == "MANUAL_REVIEW"
    assert source.is_active is False

    # 2. MANUAL_REVIEW Crawl Scenario -> BLOCKED_BY_POLICY with actionable message
    crawl_resp = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers)
    assert crawl_resp.status_code == 200
    job = crawl_resp.json()
    assert job["status"] == "BLOCKED_BY_POLICY"
    assert "Acme Tech Careers" in job["error_summary"]
    assert "https://careers.acme-tech.test/jobs" in job["error_summary"]
    assert "MANUAL_REVIEW" in job["error_summary"]
    assert "authorized Admin or Super Admin must inspect source permissions and approve" in job["error_summary"]

    # Verify crawl jobs endpoint returns exact source name, URL, source status, and retry eligibility
    jobs_list = client.get("/api/v1/collection/jobs", headers=headers).json()
    assert len(jobs_list) >= 1
    recent_job = next(j for j in jobs_list if j["id"] == job["id"])
    assert recent_job["source_name"] == "Acme Tech Careers"
    assert recent_job["source_url"] == "https://careers.acme-tech.test/jobs"
    assert recent_job["source_status"] == "MANUAL_REVIEW"
    assert recent_job["is_retry_eligible"] is False
    assert "MANUAL_REVIEW" in recent_job["retry_ineligible_reason"]

    # Verify Retry Crawl is refused when source is ineligible
    retry_ineligible = client.post(f"/api/v1/collection/jobs/{job['id']}/retry", headers=headers)
    assert retry_ineligible.status_code == 400
    assert "Retry ineligible" in retry_ineligible.json()["detail"]
    assert "MANUAL_REVIEW" in retry_ineligible.json()["detail"]

    # 3. Admin Review -> APPROVED_PUBLIC scenario
    review_res = client.post(
        f"/api/v1/collection/sources/{src_id}/review",
        headers=headers,
        json={
            "decision": "APPROVED_PUBLIC",
            "notes": "Verified robots.txt allows /jobs; public access confirmed by Admin.",
        },
    )
    assert review_res.status_code == 200
    review_body = review_res.json()
    assert review_body["status"] == "APPROVED_PUBLIC"
    assert review_body["permission_status"] == "APPROVED_PUBLIC"
    assert review_body["is_active"] is True
    assert "Verified robots.txt" in review_body["notes"]

    # Verify retry is now eligible for the previous job
    jobs_after_approval = client.get("/api/v1/collection/jobs", headers=headers).json()
    job_checked = next(j for j in jobs_after_approval if j["id"] == job["id"])
    assert job_checked["source_status"] == "APPROVED_PUBLIC"
    assert job_checked["is_retry_eligible"] is True

    # Retry succeeds now that source is approved!
    retry_ok = client.post(f"/api/v1/collection/jobs/{job['id']}/retry", headers=headers)
    assert retry_ok.status_code == 200
    retried_job = retry_ok.json()
    assert retried_job["trigger_type"] == "retry"
    assert retried_job["source_name"] == "Acme Tech Careers"

    # 4. Admin Review -> REJECTED scenario
    reject_res = client.post(
        f"/api/v1/collection/sources/{src_id}/review",
        headers=headers,
        json={
            "decision": "REJECTED",
            "notes": "Site updated Terms of Service prohibiting automated collection.",
        },
    )
    assert reject_res.status_code == 200
    assert reject_res.json()["status"] == "REJECTED"
    assert reject_res.json()["is_active"] is False

    # Crawl is strictly blocked for REJECTED source with actionable message
    rejected_crawl = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers).json()
    assert rejected_crawl["status"] == "BLOCKED_BY_POLICY"
    assert "was REJECTED during policy review" in rejected_crawl["error_summary"]
    assert "Automated crawling is prohibited" in rejected_crawl["error_summary"]

    # Retry is ineligible for REJECTED source
    retry_rej = client.post(f"/api/v1/collection/jobs/{rejected_crawl['id']}/retry", headers=headers)
    assert retry_rej.status_code == 400
    assert "REJECTED" in retry_rej.json()["detail"]

    # 5. Admin Review -> DISABLED scenario
    disable_res = client.post(
        f"/api/v1/collection/sources/{src_id}/review",
        headers=headers,
        json={
            "decision": "DISABLED",
            "notes": "Source deactivated by Administrator.",
        },
    )
    assert disable_res.status_code == 200
    assert disable_res.json()["status"] == "DISABLED"
    assert disable_res.json()["is_active"] is False

    # Crawl is blocked for DISABLED source with actionable message
    disabled_crawl = client.post(f"/api/v1/collection/sources/{src_id}/crawl", headers=headers).json()
    assert disabled_crawl["status"] == "BLOCKED_BY_POLICY"
    assert "currently DISABLED" in disabled_crawl["error_summary"]
    assert "enable the source" in disabled_crawl["error_summary"]

    # Retry is ineligible for DISABLED source
    retry_dis = client.post(f"/api/v1/collection/jobs/{disabled_crawl['id']}/retry", headers=headers)
    assert retry_dis.status_code == 400
    assert "DISABLED" in retry_dis.json()["detail"]

    # 6. Strict compliance protection gate: cannot approve if robots.txt disallows or anti-bot is active
    src_row = db.get(DataSource, src_id)
    assert src_row is not None and src_row.permission is not None
    src_row.permission.robots_txt_status = "parsed"
    src_row.permission.robots_allowed = False
    db.commit()

    invalid_approval = client.post(
        f"/api/v1/collection/sources/{src_id}/review",
        headers=headers,
        json={"decision": "APPROVED_PUBLIC", "notes": "Trying to bypass robots disallow"},
    )
    assert invalid_approval.status_code == 400
    assert "robots.txt strictly disallows" in invalid_approval.json()["detail"]
