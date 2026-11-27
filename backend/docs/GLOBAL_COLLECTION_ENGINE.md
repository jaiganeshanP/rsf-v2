# Global Intelligence & Automated Web Data Collection Engine

## Architecture Overview
Integrated directly into the Role Skill Framework backend (`FastAPI + SQLAlchemy 2.0 + Alembic + PostgreSQL`) and frontend (`Next.js 15 + React Query + Lightswind`).

Pipeline stages:
`Discovery & Registry (520+ global sources)` -> `Permission & robots.txt Classification` -> `Reusable Crawler Engine` -> `AI-Assisted Extraction` -> `Normalization, PII Minimization & Duplicate Detection` -> `5-Factor DataQuality Scoring` -> `Role Skill Framework Confidence Score` -> `DOM Change Detection & Self-Healing Review Queue` -> `Scheduling & Prometheus Monitoring`

## Registering & Activating a New Website
1. **Register Website** (`POST /api/v1/collection/sources` or **Global Sources -> Register Website**):
   - Always enters as `MANUAL_REVIEW` and `is_active = false`.
   - Duplicate domains (`www.`/`http`/`https` variants) are automatically rejected (`HTTP 409`) and logged.
   - Optional authorized credentials are stored encrypted at rest and never exposed in logs or API responses.
2. **Classify Permissions** (`POST /api/v1/collection/sources/{id}/classify`):
   - Evaluates `robots.txt` (`urllib.robotparser`), `Crawl-delay`, Terms of Service, login/paywall/CAPTCHA/anti-bot signals.
   - Assigns one of: `APPROVED_PUBLIC`, `APPROVED_WITH_RESTRICTIONS`, `AUTHORIZATION_REQUIRED`, `MANUAL_REVIEW`, `BLOCKED`.
   - The crawler refuses `BLOCKED`, `AUTHORIZATION_REQUIRED`, and unclassified sources and never bypasses access controls.
3. **Configure Extraction Rules** (`PATCH /api/v1/collection/sources/{id}/config`):
   - Reusable `CrawlerConfiguration` + CSS/JSON-LD `ExtractionRule` (no per-site code modules).
4. **Live Test Extraction & Activation** (`POST /api/v1/collection/sources/{id}/test-extract`):
   - Runs a real bounded extraction test.
   - `is_active` is set to `true` **only** if policy allows crawling **and** at least 1 real record is extracted.
5. **5-Factor Data Quality & Confidence Score**:
   - Indicator A: Completeness (`0..100`)
   - Indicator B: Field Validity (`0..100`)
   - Indicator C: Source Reliability (`0..100`)
   - Indicator D: Information Freshness (`0..100`)
   - Indicator E: Independent Verification across corroborating sources (`0..100`)
   - Combined `confidence_score` (`is_factual_accuracy_claim = false`) feeds into `MarketJobPosting.quality_confidence_avg` and `validator.calculate_confidence_score`.
6. **Self-Healing & Monitoring**:
   - When reachable HTML yields 0 extracted records, DOM signatures are diffed, a candidate rule is dry-run tested, and a `ReviewQueue` item is created for admin approval.
   - Metrics are exposed at `GET /api/v1/collection/metrics` in Prometheus text format, and Celery Beat tasks are defined in `backend/app/services/collection/celery_app.py`.

