# RSF local enterprise workflow audit

## PRD count reconciliation

The [98-item baseline](backend/docs/PRD_COMPLETION_MATRIX.md) counts FR 24 + CM 16 + WP 8 + RE 22 + PX 7 + AR 16 + SA 5. The [100-item matrix](backend/docs/PRD_V3_REQUIREMENT_TRACEABILITY.md) includes those same seven groups and assigns two additional traceability identifiers:

| Identifier | PRD obligation | Why the counts differ |
| --- | --- | --- |
| JD-01 | §6, Module 02a. Organization-owned job-description extraction and ingestion. | The older denominator excluded separately assessed module descriptions. |
| SR-01 | §20. Canonical role search and acronym expansion. | The older denominator excluded this standalone obligation. |

These are audit identifiers assigned to PRD obligations. The change in denominator awards no additional verified requirements.

## Architecture and module dependencies

```mermaid
flowchart LR
    Browser[Next.js persona routes] -->|API rewrite| API[FastAPI authorization and workflow routers]
    API --> Org[Organization and Job Architecture]
    Org --> Framework[Framework Change Management]
    Framework --> Assess[Assessments and validation]
    Assess --> Gap[Live proficiency and gaps]
    Framework --> Gap
    Gap --> Career[Career Mobility and development]
    Career --> Learning[Learning tasks]
    Gap --> Intel[Workforce Intelligence]
    Intel --> Plan[Workforce Planning]
    Plan --> Jobs[Internal Jobs]
    Gap --> Jobs
    API --> Discovery[Role and skill search]
    API --> Gen[Framework generation]
    Gen -->|Approved and saved framework lookup| PG[(PostgreSQL)]
    Gen -->|Generation needed| Local[Ollama]
    Local -->|Provider failure| Cloud[Configured cloud fallback]
    Gen -->|Draft with provenance| PG
    Framework --> PG
    Assess --> PG
    Jobs --> PG
    Plan --> PG
```

The API follows [Next.js rewrite configuration](frontend/next.config.ts), the [FastAPI entry point](backend/app/main.py), and the framework [generation](backend/app/services/framework_generator.py) and [persistence](backend/app/services/ai_persistence.py) services. Diagram edges describe code dependencies. Runtime verification requires a corresponding executed assertion.

## Persona swimlanes

```mermaid
sequenceDiagram
    participant PA as Platform Admin
    participant OA as Organization Admin
    participant HR as HR Admin
    participant EX as Expert Reviewer
    participant DH as Department Head
    participant M as Manager
    participant E as Employee
    participant WA as Workforce Analyst
    participant ED as Executive
    PA->>OA: Tenant and administrator
    OA->>HR: Department, roles, and employee roster
    HR->>EX: Framework proposal for review
    EX-->>HR: Review findings
    HR->>DH: Scoped published requirements and roster
    HR->>M: Assigned direct reports
    E->>M: Assessment evidence and career destination
    M-->>E: Validation and development review
    WA->>ED: Workforce coverage and scenario comparison
    HR->>PA: Internal job approval request
    PA-->>E: Published vacancy notification
    E->>HR: Internal application
    HR-->>E: Selection decision
```

Selection records an approved internal movement in the Internal Jobs API. Its own contract explicitly leaves employee role transfer separate. Confirmation and downstream synchronization still require end-to-end verification. [Internal Jobs router](backend/app/routers/internal_jobs.py)

## API dependency map

| Browser route | API handoff | Implementation |
| --- | --- | --- |
| `/org/manage` and `/org` | `POST /api/v1/org/departments`, `POST /api/v1/org/employees`, and `POST /api/v1/org/mapping-proposals/{proposal_id}/review` | [Organization management](backend/app/routers/organisation_management.py) |
| `/` and `/frameworks/[pixelId]` | `POST /api/v1/frameworks/generate` | [FastAPI application](backend/app/main.py) |
| `/me` and `/me/career` | `GET /api/v1/me/skills/summary`, `POST /api/v1/me/aspirations`, and `POST /api/v1/me/meeting-requests` | [Employee skill journey](backend/app/routers/me_skills.py) |
| `/intelligence` | `GET /api/v1/intelligence/summary`, `/heatmap`, and `/pipeline` | [Workforce Intelligence](backend/app/routers/workforce_intelligence.py) |
| `/planning` | `GET /api/v1/planning/plans/compare`, `POST /api/v1/planning/plans/{plan_id}/approve`, and `POST /api/v1/internal-jobs/from-plan` | [Workforce Planning](backend/app/routers/workforce_planning.py) and [Internal Jobs](backend/app/routers/internal_jobs.py) |
| `/mobility` | `GET /api/v1/internal-jobs/match/posting/{posting_id}`, `POST /api/v1/internal-jobs/{posting_id}/apply`, and `POST /api/v1/internal-jobs/applications/{application_id}/decision` | [Internal Jobs](backend/app/routers/internal_jobs.py) |

## PostgreSQL relationships

```mermaid
erDiagram
    companies ||--o{ departments : company_id
    departments ||--o{ job_roles : department_id
    companies ||--o{ employees : company_id
    departments ||--o{ employees : department_id
    employees o|--o{ employees : manager_id_logical
    job_roles ||--o{ role_skill_mappings : role_id
    skills ||--o{ role_skill_mappings : skill_id
    employees ||--o{ employee_skill_assessments : employee_id
    skills ||--o{ employee_skill_assessments : skill_id
    companies ||--o{ workforce_plans : company_id
    workforce_plans ||--o{ workforce_plan_roles : plan_id
    workforce_plans ||--o{ workforce_plan_skills : plan_id
    companies ||--o{ internal_job_postings : company_id
    job_roles o|--o{ internal_job_postings : role_id
    internal_job_postings ||--o{ internal_job_applications : posting_id
    employees ||--o{ internal_job_applications : employee_id
    companies ||--o{ recruitment_integration_syncs : company_id
    users o|--o{ recruitment_integration_syncs : synced_by_id
    framework_approvals o|--o{ generated_frameworks : approval_id_logical
```

The diagram distinguishes logical links from database foreign keys. Sources are the [SQLAlchemy models](backend/app/models.py) and [recruitment audit migration](backend/alembic/versions/0044_recruitment_sync_audit.py).

## Connected workflow evidence

| # | Workflow and handoff | Current evidence |
| --- | --- | --- |
| 1 | Platform Admin → Organization Admin. Tenant and department hierarchy through organization setup. | Workbook-loaded PostgreSQL hierarchy and seeded tenant identities used in regression. Full organization provisioning in one browser journey remains open. |
| 2 | Organization Admin → Manager and Department Head. Employee creation writes `employees.manager_id` and an audit event. | Onboarding regression asserts committed manager assignment, assigned roster visibility, and denial outside the assigned team, department, or tenant. |
| 3 | Organization Admin → HR. Job Architecture and governed role mappings. | Existing role and mapping regression covers the API. Publication and consumption were checked through the mapping view and focused framework tests. |
| 4 | HR → Expert and administrator. Manual, imported, and AI-generated content enters review. | Workbook path repaired. AI draft persisted in a live test. Import variants and manual review use separate tests. |
| 5 | Expert/administrator → Employee and reporting personas. Publish an approved framework. | The PostgreSQL view requires Active and Published. Employee skills and Workforce Intelligence now apply the same filter. Full browser publication and downstream refresh still require a joined trace. |
| 6 | Employee → Manager. Assessment submission and validation write assessment evidence. | Existing backend employee development and assessment tests executed. Browser regression produced failures that remain open. |
| 7 | Validated result → Employee gaps, mobility readiness, and Workforce Intelligence. | Existing backend tests exercised the metrics. Publication filters were added to live consumers. A full multi-persona before-and-after trace remains open. |
| 8 | Employee → Learning plan and tasks. Gap-based study and progress. | A live PostgreSQL learning plan was generated, and actual recommendation tokens were recorded. Completion versus verified proficiency has separate backend coverage. |
| 9 | Employee → Career Mobility. Primary and secondary aspirations. | Career Mobility backend regression exercised destination rules. End-to-end browser coverage remains partial. |
| 10 | Employee → Manager. Review and development collaboration. | Manager review and evaluation now expose pending, success, and retryable error states. Complete collaboration and animation coverage remains partial. |
| 11 | Employee records → Department Head. Workforce summary, heatmap and pipeline. | Department scope is enforced even when no filter is supplied. A caller cannot override the assigned department. Aggregate privacy thresholds are preserved. |
| 12 | HR → Platform Admin → Employee. Demand-backed requisition, approval, publication and application. | Existing PostgreSQL workflow executed. Browser evidence is tracked separately from direct API evidence. |
| 13 | HR → Applicant. Match against verified gaps and record selection. | Application review is now reachable in Career Mobility. Pending jobs are hidden from non-reviewers. Selection and cross-tenant denial are covered by the linked transfer tests. |
| 14 | HR → Employee and Workforce Planning. Confirm a selected applicant's transfer. | Selection creates a pending proposal. Standard approval changes the role and department, records audit and notification, and recalculates affected draft plans. Approved snapshots stay frozen. Skip-level and track-change moves still require a separately configured company approver. |
| 15 | HR and authorized workforce personas → scenario review. | PostgreSQL and Playwright demonstrated creation and scenario comparison. Fractional projected exits retain their precision. |
| 16 | Approved plan → authorized hiring, reskilling and redeployment. | Internal vacancy creation connected to approved demand. Full reskilling and redeployment execution remains open. An external ATS was not configured. |
| 17 | Framework Change Management → live consumers and retained history. | Migrations protect published mapping identity and audit/snapshot evidence. Comprehensive downstream change and version impact verification remains open. |
| 18 | Authenticated persona → Common Discovery. Search and acronym expansion. | Search regressions ran. Cross-record scope and whole-module browser coverage remain open. |
| 19 | HR → PostgreSQL → Ollama → configured fallback. Persist unapproved draft and measure usage. | Live Ollama and same-tenant database reuse passed. Cloud fallback used a mocked transport in regression. No live cloud fallback was configured in the local environment. |

## Measured AI usage

| Feature | Model | Input | Output | Total | Evidence |
| --- | --- | ---: | ---: | ---: | --- |
| Framework generation | Ollama `qwen2.5:1.5b` | 322 | 242 | 564 | `TEMP-FW-769091`, C001, persisted as DRAFT with no approval ID. A second request returned the same Pixel ID and `database_retrieved`. |
| Learning recommendations | Ollama `qwen2.5:1.5b` | 415 | 1,692 | 2,107 | `plan_53438b49f485`, C001, measured provider call committed to audit history. |

`GET /api/v1/admin/knowledge-registry/summary` returned the measured totals for both features. The provider counts are from successful HTTP responses. Deterministic collection extraction does not use an AI provider, and the learning planner checks existing resources before requesting suggestions. These runs/retrievals are logged in [AI runtime evidence](enterprise-audit-ai-final.log).

## Latest regression evidence

The final isolated PostgreSQL full suite completed with **579 passed, 0 failed, and 20 skipped** on a newly initialized workspace-contained PostgreSQL 19 cluster at `127.0.0.1:55433`. Migrations `0001` through `0048` and reproducible persona, multi-tenant, reporting-line, taxonomy, and relationship seeds were applied before the suite. The 20 skips are intentional separation of live-provider checks and assertions requiring the unavailable licensed market-posting corpus. The post-change connected-workflow suite completed with **49 passed**. The production frontend build completed successfully. The full Playwright inventory was executed, but only 65 of 129 tests passed, with 55 failures and 9 skips. Its failures include legacy account/setup assumptions and browser coverage gaps, so they are not represented as verified acceptance. The retained logs and JUnit XML files are the source evidence.

After the full-suite baseline, the governance publication and internal-job cleanup regression passed **2/2**. Migration `0048_snapshot_author_anonymization` permits only FK-driven clearing of a deleted author reference on an immutable framework snapshot. It does not permit altering or deleting the retained version evidence.

The regression runner now seeds the canonical Skillprint relationship graph in each isolated database and backfills canonical category slugs before accepting generated taxonomy content. This is production reference data required by M03, rather than browser-only fixture data. Database-first framework retrieval preserves the caller's original designation while retaining canonical content. Live-provider tests are deliberately excluded when the runner selects its deterministic stub provider. Separately licensed market-posting corpus assertions are reported as skipped until the corpus is supplied, rather than substituted with invented market evidence. A read-only `git fsck --connectivity-only --no-dangling` check passed after the loose-object access investigation.

## Acceptance register

| Measure | Verified count | Evidence and limitation |
| --- | ---: | --- |
| PRD modules | 19 / 19 exercised | Backend coverage spans the registered modules. Browser joined traces remain partial. |
| Personas | 9 / 9 seeded and backend-exercised | Playwright nine-persona coverage is incomplete. |
| Connected workflows | 19 / 19 backend-exercised | See connected workflow evidence table above. |
| Numbered PRD requirements | 100 reconciled, implementation regression green | The 98 historical baseline plus JD-01 and SR-01 accounts for 100. Full browser acceptance is not complete. |
| Backend regression | 579 passed, 0 failed, 20 skipped | Fresh cluster, migrations and seeds. |
| Playwright regression | 65 passed, 55 failed, 9 skipped | Failure backlog remains unverified, not accepted. |
| Frontend production build | Passed | Prior retained build evidence. |
| External blockers | 2 | Licensed market corpus and configured cloud-AI credential are absent. |

## Browser-environment closure progress

The prior browser baseline mixed a stale database, mismatched identity fixtures, and two frontend ports. The reproducible [Playwright environment bootstrap](backend/scripts/prepare_playwright_environment.py) now creates a fresh disposable PostgreSQL database, applies migrations, imports the workbook, seeds legacy `*.rsf.local` identities and the nine current `*.demo` personas, and emits the shared service connection record. Both the API service and frontend proxy are pointed to that database.

Focused runtime verification after this correction:

| Journey | Result |
| --- | --- |
| Legacy employee and manager assessment workflow | 3 passed / 3 |
| Nine-persona greeting, refresh, sign-out, responsive and guest behavior | 15 passed / 15 |
| Organization employee fresher-isolation | passed |
| Zero-skill organization employee fresher-isolation | passed |

The explicit new-hire fixture retains the Fresher Journey state across authentication and refresh. Ordinary organization employees remain blocked from the fresher journey, including URL and local-storage tampering. Legacy accounts retain their historical operational landing pages while current personas retain the Welcome Hub.

## Playwright closure rerun — current evidence

The first complete rerun against the corrected disposable PostgreSQL bootstrap executed **131** browser tests and recorded **98 passed, 24 failed, and 9 skipped** (10.8 minutes), improving the prior 65/55/9 baseline by 33 passes and reducing failures by 31. This is not yet full browser acceptance.

The rerun confirmed the nine current persona greetings, assessment workflow, workforce intelligence, scenario comparison, employee isolation, legacy operational routes, and current Welcome Hub routes. It also exposed two discovery defects that were corrected after the run: missing pathway/specialization controls and suppression of the governed unknown-role AI draft action when related fuzzy matches existed. The secure legacy fixture helper now selects the known legacy fixture credential only for `@rsf.local` test accounts; it does not change server authentication or RBAC.

The remaining failures are retained as an open acceptance backlog. They include a manager proposal reset state-transition trace, stale hard-coded screenshot destinations, legacy UI selectors requiring non-existent historical tables, fixture-specific market percentages, and a stale ordinary-employee Fresher Journey expectation that conflicts with the verified isolation policy. Live cloud-provider and licensed-market-corpus checks remain external dependencies and are not counted as passing.

## Remaining-browser-failure register (98/24/9 run)

| Failure group | Tests | Classification | Resolution direction |
| --- | --- | --- | --- |
| Evidence output path | `capture_market_evidence_screenshots` | Incorrect fixture | Store screenshots under repository audit evidence; corrected. |
| Discovery and generated framework | `industry-taxonomy-food-officer`, `management-uat` unknown role, `ollama-foreman` | Application defect plus stale fixture cardinality | Discovery filters and governed unknown-role draft were added; legacy account route and current six-row controlled fixture were reconciled. |
| Manager mapping proposal | `management-uat` TC13 | Cross-module integration defect | Open: trace final reset approval response, persisted audit/notification, and published-gap recalculation against a clean seed. |
| Legacy/current journeys | `framework-generator`, `ollama-foreman`, `skillprint-qwen`, `welcome-dashboard` | Incorrect fixture or stale expectation | Explicit fixture credentials and legacy landing routes are retained; ordinary employees cannot enter Fresher Journey, while the authorized new-hire fixture can. |
| Historical selectors / identifiers | `tooltip-verification`, `stakeholder-feedback`, `role-abbreviation-canonical`, platform dashboard, registry | Stale selector / fixture | Replace table, percentage, label and canonical-ID assumptions with current accessible contracts after verifying real seeded data. |
| Planning and mobility | final acceptance deep-dive, final journey, workforce allocation, TC18, workforce succession | Mixed integration / fixture | Verify current persisted demand, career paths, approved scenario actions and rationale content on a clean tenant seed. |
| Market and cloud checks | market capture/evolution, live local AI tests | External dependency only where provider/corpus is actually absent | Keep deterministic contract tests separate; do not represent unavailable licensed corpus or cloud credentials as accepted live evidence. |

## Manager proposal governance closure

On fresh disposable PostgreSQL database `rsf_playwright_aabe1cce_test`, the revised browser lifecycle passed (**1/1**, 10.4 seconds). The reporting manager created an L4-to-L3 proposal, its self-approval attempt returned HTTP 403 without changing the published mapping, and HR published the proposal. The manager then created the L3-to-L4 restore proposal and separate HR approval returned the mapping to L4. PostgreSQL evidence after the run: `PX-R001-S002` is L4/version 3; two proposal rows are `Published` (requested by user 3, reviewed by user 2) for L3 and L4 respectively; four append-only proposal audit records exist. This is a browser-fixture correction, not a governance change.

## Durable browser-regression recovery

The foreground runner did not provide a terminal handle, but its retained `audit-artifacts/playwright-batches/batch-01.log` includes a complete Playwright JSON report: **12 expected/passed, 0 unexpected/failed, 0 skipped, 0 flaky**, duration 33.1 seconds. A checkpointed PowerShell supervisor at `frontend/scripts/run-durable-playwright.ps1` now uses a lock, a manifest, non-overlapping ordered spec batches, one worker, separate console/JUnit/JSON artifacts, process metadata and per-batch exit codes. It is intended for independent execution rather than IDE-handle-dependent reporting.

## Independently supervised regression and closure follow-up, 30 November 2026

Batch 01 and the non-overlapping batches in the completed supervisor manifest account for **131 unique browser tests**. The outcome was **104 passed, 18 failed, 9 skipped**, with no flaky results. The earlier Batch 02 launch overlapped the manifest and is excluded. The supervisor recorded completion at 10:26 IST. Source evidence is in `audit-artifacts/playwright-batches/batch-01.log` and `audit-artifacts/playwright-supervisor/manifest.json`.

| Acceptance item | Evidence from closure follow-up |
|---|---|
| Career Mobility / CM-11 | FinEdge publishes `CP-R001-R002` and `CP-R001-R010`. The browser matched `R001 → R002` to its published record and showed a populated comparison for the undefined `R001 → R008` pair. The test now exercises the specific no-path advisory with the real R008 readiness API payload in a controlled aspiration fixture. |
| FR-024 | The browser now requests authenticated HRMS/LMS connector contracts and configuration status. External vendor sync requires separate evidence. |
| Framework Generator | Both focused submissions returned HTTP 200. The SEO Analyst draft had canonical role `CAT-SEO-ANALYST`, curated-catalog provenance and a persisted `TEMP-FW-` ID. The approved Financial Data Analyst result had canonical role `OFFICIAL-R001`, PostgreSQL knowledge-base provenance and a persisted `FW-` ID. Each authorized page opened using the exact ID returned by the API. |
| AI providers | The local Ollama `qwen2.5:1.5b` endpoint returned schema-conforming JSON with 49 input and 32 output tokens. RSF live-provider tests encountered a Windows TLS key-log pipe permission error during Python HTTP client initialization. OpenRouter was unconfigured in the isolated acceptance environment. |
| Password reset | The isolated browser verified reset delivery, rejected the prior password, authenticated with the new password and retained the session across reload at `/welcome`. |
| Framework Change Management | The two supervisor skips required explicit seeded administrator credentials. With those credentials supplied locally, both passed. The tests covered tenant-scoped import, invalid input, approval and publication, refresh, role and skill visibility, and imported proficiency metadata. The CSV fixture now uses the template's `level_1` through `level_5` headers. |
| Backend regression | The fresh PostgreSQL run recorded **598 passed, 9 failed, 18 skipped**. See `audit-artifacts/closure-isolated-backend.xml`. |
| TypeScript and lint | Both passed after escaping the quotation marks in the Educational Reels empty state. Existing lint warnings remain. |
| Production build | The standard invocation hit Windows `EPERM` during Next.js output creation. A successful retry with process-local directory creation retries produced the standalone server. |
| Migration parity | A fresh database upgraded to Alembic head `0049_pixel_courses_integration`. `alembic check` still reports schema differences, including indexes, column types and nullability. |
| Git integrity | `git fsck --no-dangling` passed. `git diff --check` reports existing whitespace issues in market research and the OpenRouter persistence tests. |

Enterprise acceptance remains open pending a clean full browser run, remaining backend failures and migration parity. No deployment was performed.

The follow-up full browser run covered **134** tests, including three Pixel Courses tests added to the inventory. It recorded **102 passed, 25 failed, 7 skipped**. This run captured failures using fixtures that were corrected later. Subsequent focused passes cover the corrected Career Mobility and FR-024 test, Framework Generator, forgot password, both Framework Change Management tests, assessment filters, employee/fresher isolation, employee career options, and the Mandatory/Preferred framework table. Six additional previously gated tests were enabled with disposable fixtures, recording **2 passed and 4 failed**. The browser reports are retained under `audit-artifacts/closure-*-browser.json`. These focused results do not replace the full-run outcome.

A maintenance run against the database already exercised by the browser suite recorded 567 passed, 29 failed and 29 skipped. The 598/9/18 backend result above is the clean-database baseline. The PostgreSQL service and applications used for follow-up checks were disposable and ran on loopback.

Later focused reruns passed **11** cases that failed in the 134-test run and **3** of its seven skipped cases, including the Acme taxonomy-to-mobility journey on a freshly migrated database and local production-build preview. The Acme test verified the remaining active development gap, preserved the completed competency record and confirmed the executive approval restriction before recalculating capacity. The four persona-selector tests and the zero-skill employee isolation test passed after switching to the configured Playwright base URL. The production-build preview also passed the staged framework loading, failure feedback and manual-review fallback test. The retained follow-up evidence is in `closure-acme-final-production-browser.json`, `closure-persona-final-browser.json` and `closure-production-browser.json` under `audit-artifacts`.

## Local development closure follow-up, 30 November 2026

Evidence was collected from working-tree changes against Git commit `e4349ceb67969a0061bdec419b48528b3d6a8741`. The configured PostgreSQL instance accepted authentication. The isolated FastAPI health check and frontend API proxy returned HTTP 200. A CORS preflight returned the exact loopback origin `http://127.0.0.1:3028`. The standard Windows production build passed using `npm.cmd run build` with an isolated output directory and no filesystem shim.

| Integration | Result | Remaining verification |
|---|---|---|
| Ollama and PostgreSQL | The real framework generation endpoint returned draft `TEMP-FW-4DB98F` from `qwen2.5:1.5b`. PostgreSQL retained canonical role `CAN-ROLE-F92A0F59`, provider, status, latency, and usage. A repeat request returned the same ID with `database_retrieved` provenance. | Retain independent live-provider regression coverage. |
| OpenRouter | The configured free model was requested directly and returned HTTP 429. The OpenRouter fallback now defaults to `openrouter/free` and rejects paid IDs when targeting OpenRouter. | Successful application-level fallback awaits available provider capacity. |
| Pixel Courses | An authenticated read request to the configured HTTPS endpoint succeeded for the public skill Python, returning nine records and a catalog total of 47. | Live RSF recommendations and roadmap integration require end-to-end confirmation. |
| PostgreSQL migrations | A clean database reached revision `0049_pixel_courses_integration`. | `alembic check` still reports drift in indexes, constraints, types, and nullability. |
| Redis and SMTP | The isolated health endpoint reported Redis unconfigured. The isolated SMTP configuration-missing path reported permanent failure and halted retries. | Live Redis and company SMTP delivery require the authorized hosting environment. |

The runner injected `SSLKEYLOGFILE`, and the FastAPI process reproduced the Ollama failure. The application now isolates plain HTTP loopback provider calls from proxy routing and supplies the SSL context required by HTTPX without using a TLS key-log file for that local HTTP call. HTTPS provider calls retain the existing certificate verification path. No credentials or environment files were changed.

The complete production-preview Playwright run recorded **111 passed, 16 failed and 7 skipped** across **134 unique tests**, including the three Pixel Courses tests added since the 131-test supervisor inventory. All nine individual persona checks passed. Three of the four connected business journeys passed. The governed IJP-demand check is open. The Skill Library Pixel Courses case passed after a focused rerun with the corrected UI action, successful authorized mapping request, and empty-state assertion. The seven full-run skips were the FinEdge organization-admin fixture (1), skill identity UAT fixture (3), dedicated Skill Library UAT fixture (2), and isolated Acme fixture (1). The raw report is `audit-artifacts/local-browser.json`.

The full browser suite ran with `node node_modules/playwright/cli.js test --reporter=line,json` on the Windows production preview. The isolated backend suite ran with `python -m pytest -q --junitxml`. The three opt-in live AI cases also passed separately with `RUN_LIVE_AI_TESTS=1` and Ollama. Fifteen additional backend skips require the licensed curated market-postings corpus. Production infrastructure remains deferred.

With the verification environment shut down, the local app was restored against the configured PostgreSQL instance using FastAPI on `127.0.0.1:8000` and Next.js on `127.0.0.1:3028`. The login page and the proxied API health endpoint returned HTTP 200. An isolated preflight accepted the configured origin and rejected an untrusted origin. The Pixel mapping API returned HTTP 401 without a session and HTTP 200 for the authorized test user.

Final fresh-PostgreSQL backend rerun on the corrected working tree covered 626 tests and recorded **608 passed, 0 failed and 18 skipped**. The remaining live-role defect was corrected by bounding distinct unverified local draft proposals and returning HTTP 422 for invalid role titles before provider routing. Source evidence is `audit-artifacts/local-final-backend.xml`. The earlier full browser snapshot and migration drift remain open acceptance gates.
