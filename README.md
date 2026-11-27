# RoleSkillMap — Role Skill Framework Generator (v1.0)

Role-based skill framework generation platform built with FastAPI, SQLAlchemy 2, Alembic, PostgreSQL, and Next.js (App Router + TypeScript).

## Features
- **Screen 1 (`/`) — Welcome & Role Search**: Enter any job role across domains/industries (no company name required), with KB autocomplete and inline ambiguity clarification.
- **Screen 2 (`/frameworks/[pixelId]`) — Role Skill Framework**: Standardized 14-column table (`Pixel ID` through `Trend Ratio`), Market Evidence metadata, Validation & Review report, and CSV/JSON export.
- **Knowledge Base + LLM Fallback**: Searches active verified `v3_1` role/skill mappings first; falls back to the provider-independent `LLMProvider` for unmapped roles, labelling generated rows for review.
- **Evidence-Only Trends**: Computes `Trend Ratio` and period-over-period `Skill Trend` strictly from deduplicated job-posting records, returning `"Insufficient data"` and `null` when evidence is absent or below sample thresholds.
- **Accounts**: JWT signup (`/signup`) and login (`/login`).

## Quickstart
1. Copy `.env.example` to `.env`.
2. Start PostgreSQL (or `make up` for Docker Compose).
3. Run migrations: `make migrate`
4. Import verified knowledge base: `make import`
5. Run tests: `make test`

## Production layout

- `frontend/` contains the Next.js application and its production Dockerfile. It can be deployed as its own GitHub project or configured as the frontend root in a monorepo deployment.
- `backend/` contains the FastAPI application, migrations, seed workbook, and its production Dockerfile. It can be deployed independently from the frontend.
- `backend/docs/`, root `.env.example`, `docker-compose.yml`, and `Makefile` contain documentation and local development support. They are not runtime files required by either deployed service.

Each application folder has its own deployment instructions in `frontend/README.md` and `backend/README.md`. Production uses managed PostgreSQL and platform-managed secrets; the root Compose file is for local development.
