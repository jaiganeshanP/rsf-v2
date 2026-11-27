# Phase 1: Repository Inventory

**Audit Date:** 2026-11-20  
**Repository Working Directory:** `/Users/JAI/rsf`  
**Git Baseline Commit:** `209f9f6`  
**Working Branch:** `working/enterprise-production-upgrade`  
**Evaluation Standard:** Enterprise Role and Skill Intelligence Platform Specification

---

## 1. Architecture Overview

The Role Skill Framework (RSF) is an enterprise-grade role and skill intelligence platform comprising:
1. **Authoritative Backend:** FastAPI 0.115.6 application running on Python 3.11 with SQLAlchemy 2.0.37 ORM, Alembic 1.14.1 migrations, and PostgreSQL as the authoritative datastore.
2. **Frontend Client:** Next.js 15.5.29 App Router application with React 19, TypeScript 5.7.3, Tailwind CSS 3.4.17, Framer Motion 14.12.0, and TanStack React Query 5.66.0.
3. **Data Ingestion & Taxonomy Engine:** Excel workbook parser (`app/importer.py`), Universal Occupation Intelligence crosswalk (`0028_universal_occ_intel`), and Market Intelligence crawler/analytics pipeline.
4. **AI & Fallback Layer:** Provider-agnostic LLM interface (`app/ai/provider.py`) supporting local Ollama (`qwen2.5:1.5b`) and OpenRouter/Gemini with strict deterministic validation gates.

---

## 2. Directory Structure and Component Map

| Component | Path | Status | Key Technologies & Files |
|---|---|---|---|
| **Backend Core** | `backend/app/` | **PASS** | `main.py`, `models.py`, `schemas.py`, `auth.py`, `database.py`, `config.py` |
| **Backend Routers** | `backend/app/routers/` | **PASS** | 13 routers: `assessments.py`, `career_mobility.py`, `collection.py`, `competency_validation.py`, `data_management.py`, `framework_evolution.py`, `learning.py`, `organisation_management.py`, `role_taxonomy_governance.py`, `skills.py`, `taxonomy_crud.py`, `universal_career.py`, `workforce_intelligence.py`, `workforce_planning.py` |
| **Backend Services** | `backend/app/services/` | **PASS** | 40+ modular services including `admin_portal.py`, `canonical_role_engine.py`, `career_mobility_engine.py`, `competency_recognition.py`, `framework_diff_engine.py`, `cascading_recalculation_service.py`, `learning_engine.py`, `org_portal.py`, `streak_engine.py` |
| **Database Migrations** | `backend/alembic/versions/` | **PASS** | 28 migrations from `0001_initial_schema.py` through `0028_universal_occupation_intelligence.py` |
| **Frontend Application** | `frontend/src/app/` | **PASS** | 25 route pages including `/`, `/admin`, `/assessments`, `/data-management`, `/evolution`, `/frameworks/[pixelId]`, `/intelligence`, `/learning`, `/manager`, `/market-data`, `/mobility`, `/org`, `/planning`, `/skills`, `/sources` |
| **Frontend Libraries** | `frontend/src/lib/` | **PASS** | `api.ts`, `api-types.ts`, `auth-context.tsx`, `proficiency.ts`, `search-synonyms.ts`, `skill-classification.ts`, `theme-context.tsx`, `tour-context.tsx` |
| **Frontend Components** | `frontend/src/components/` | **PASS** | `ApplicationShell.tsx`, `CareerPlanningRoadmap.tsx`, `ClaimReviewQueue.tsx`, `Header.tsx`, `MarketCandlestickTerminal.tsx`, `ProficiencyBadgeTooltip.tsx`, `SkillCompetenciesModal.tsx`, `TutorialTour.tsx` |
| **Data Assets** | `data/` | **PASS** | `Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx` (278 Pixel IDs, official mappings, 65 canonical skills) |
| **Backend Test Suite** | `backend/tests/` | **PASS** | 58 test modules covering RBAC, concurrency, transactions, adaptive proficiency, career mobility, streak tracking, AI guardrails |
| **Frontend E2E Tests** | `frontend/e2e/` | **PARTIAL** | Playwright suites present (`playwright.config.ts`, `e2e/`), covering admin, uat, taxonomy, tooltip verification |

---

## 3. Verified Dependencies & Runtimes

### Backend Python Environment (`backend/.venv`)
- Python 3.11.0 (Darwin arm64)
- FastAPI 0.115.6, Pydantic 2.10.6, SQLAlchemy 2.0.37, Alembic 1.14.1
- Psycopg2-binary 2.9.10, PyJWT 2.10.1, Passlib/Bcrypt 4.2.1
- Openpyxl 3.1.5, PyPDF 6.1.3, Pytest 8.3.4, Pytest-cov 6.0.0
- Status: **PASS** (all 444 backend unit and integration tests passing).

### Frontend Node Environment (`frontend/node_modules`)
- Node.js v20+, npm 10+
- Next.js 15.5.29, React 19.0.0, TypeScript 5.7.3
- Tailwind CSS 3.4.17, Recharts 2.15.1, Framer Motion 14.12.0
- Status: **PASS** (typecheck passes cleanly with 0 errors; production build compiles 25/25 routes).

### Database Engine (PostgreSQL)
- Host: `localhost:5432`, Database: `roleskillmap`
- User: `roleskillmap`
- Status: **PASS** (active, accepting connections, schema migrated to head revision `0028_universal_occ_intel`).

