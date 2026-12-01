# RSF Career Journey Acceptance

## Verification Summary (PostgreSQL + FastAPI + Next.js Standalone)
- **Alembic `0050_career_studio`**: Upgrade (`0049` → `0050`), downgrade (`0050` → `0049`), and re-upgrade succeeded across `rsf_mig_verify_test`, `roleskillmap_audit_2c8a0ed7_test`, and `rsf_playwright_6e4623a4_test`. `CAREER_STUDIO_ALEMBIC_DIFFS: []`.
- **Playwright Acceptance & Regression (`17 passed in 1.1m`, exit code 0)**:
  - `e2e/career-studio-acceptance.spec.ts` (**3/3 passed**):
    - Public landing `/` is tour-free; automatic first-login persona-specific tour launches and persists skip/completion across reload for **all 9 personas** (`super_admin`, `org_admin`, `hr_admin`, `dept_head`, `manager`, `employee`, `fresher`, `expert`, `executive`), with manual restart via Header.
    - Fresher without CV → `/career-intelligence` → `Fulfil My Gap` → `/learning/path/...` → `Create Tailored CV` → `/resume-studio` → ATS check (`2.9s`).
    - Experienced employee → PDF CV upload → canonical skill extraction & confirmation → duplicate CV upload check → Auto-fill from CV, Auto-fill from RSF Profile, Finalize, PDF & DOCX downloads, cross-tenant authorization check (`2.6s`).
  - `e2e/stakeholder-onboarding.spec.ts` (**1/1 passed**).
  - `e2e/gap-closure.spec.ts` (**4/4 passed** — fresher & experienced gap handoff + reviewer approval).
  - `e2e/persona-dashboards.spec.ts` (**9/9 passed** — all 9 persona dashboards).
- **Backend Pytest**:
  - `tests/test_career_studio_e2e.py` + `test_auth_signup.py` + `test_email_and_password_reset.py` + `test_employee_development_workflow.py` (with `EMAIL_TESTING_MODE=true`, `EXPOSE_RESET_LINK_IN_RESPONSE=true`): **35/35 passed in 9.35s**.
  - Full backend run (`backend/.venv/Scripts/python.exe -m pytest -q` with default `.env`): **618 passed, 16 failed, 5 skipped** (8 email/reset tests requiring `EMAIL_TESTING_MODE=true`, 7 market-corpus tests in `test_market_evidence_integrity.py` requiring licensed postings data, 1 stale test-row cleanup now resolved).
- **Frontend Build & Checks**: `npx tsc --noEmit` (**0 errors**), `npm run lint` (**0 errors**), `npm run build` (**48/48 routes compiled**).

## Remaining Blockers / Environment Notes
- Port `8000` had a pre-existing listener in the host environment; isolated acceptance ran cleanly on FastAPI `127.0.0.1:58005` + Next.js standalone `127.0.0.1:3029` + PostgreSQL `127.0.0.1:55435`.
- `e2e/final-journey-acceptance.spec.ts` Test #1 (`HR Normal Entry` on `/planning`) failed on `hr@finedge.demo` IJP modal/notice assertion (pre-existing `/planning` state); Tests #2 and #3 passed.
- Redis (`127.0.0.1:6379`) and SMTP (`127.0.0.1:1025`) are not running locally (`[HEALTH_REDIS_ERROR] No module named 'redis'`).
