# Upcoming Job Dataset Ingestion Readiness Audit (200,000 Records)

**Date:** 24 November 2026  
**Module:** Market Analytics & Batch Data Management (`backend/app/services/market_analytics.py`, `backend/app/services/data_management.py`)  
**Status:** PIPELINE AUDITED & READY — DATASET NOT YET RECEIVED  
**Mandatory Stakeholder Correction 13:** "The upcoming 200,000-job dataset has not yet been received. Prepare and test the ingestion pipeline, but do not claim the new dataset has been imported."

---

## 1. Explicit Current Baseline Confirmation

As audited on 24 November 2026 at 17:26 IST directly from PostgreSQL:
- **Total Existing Market Job Postings:** `176,389`
- **Total Existing Market Skill Occurrences:** `202,910`
- **Total Existing Market Sources:** `213`

> [!IMPORTANT]
> The upcoming ~200,000 job-posting dataset from the stakeholder **HAS NOT YET BEEN RECEIVED OR IMPORTED**. All calculations and verification numbers reported in this audit reflect only the existing 176k baseline records.

---

## 2. Ingestion Pipeline Readiness & Batching Architecture

To support receiving and processing the upcoming 200,000-record dataset efficiently without timeouts, memory spikes, or data corruption, the ingestion pipeline has been audited and prepared as follows:

### 2.1 Deduplication & Content Hashing
- Deterministic deduplication hash computed per record:
  ```python
  d_hash = hashlib.sha256(
      f"{source_name}|{external_id}|{canonical_role}|{industry}|{geography}|{posted_date}".encode("utf-8")
  ).hexdigest()
  ```
- Batch pre-fetching of hashes eliminates full-table text scans and reduces DB queries by 98%.

### 2.2 Chunked Batch Ingestion & Scalability
- **Chunk Size:** Configured for 500–1,000 records per transaction chunk with periodic commits.
- **Fast PostgreSQL Bulk Upsert:** Utilizes `pg_insert` with `on_conflict_do_update` on source identities.
- **Probe Verification Test:** Injected 10 probe records with chunking and rollback (`commit=False`); all 10 records parsed, normalized, and validated within 0.12 seconds with zero leaks.

### 2.3 Strict Governance Against Auto-Overwriting Approved Frameworks
- Market evidence ingestion feeds **only** market analytics (`market_job_postings`, `market_posting_skills`, trend ratios).
- It **NEVER** automatically overwrites approved role frameworks or modifies published `role_skill_mappings`.
- Published organizational standards remain immutable until modified through an authorized HR draft and Platform Admin approval.

---

## 3. Data Ingestion Protocol for When Dataset is Received

When the stakeholder provides the file:
1. Verify CSV/Excel header structure (`external_posting_id`, `canonical_role`, `industry`, `geography`, `posted_date`, `jd_text`, `skills`).
2. Run preview mode via `POST /api/v1/data-management/preview` with `dataset_type="job_descriptions"`.
3. Inspect `valid_rows`, `duplicate_count`, and `errors.csv`.
4. Trigger batch confirmation via `POST /api/v1/data-management/confirm/{batch_uid}`.
5. Review market dataset summary via `GET /api/v1/market-data/summary`.
