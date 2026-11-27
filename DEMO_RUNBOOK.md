# From Taxonomy to Talent Mobility

**Acme FinTech Bank** · Risk Analytics · Stakeholder rehearsal

Acme needs more senior risk analysts. Priya and Daniel define the requirements. Maya demonstrates what she already knows. Aisha validates new evidence. Sofia uses the results to discuss how much hiring Acme should plan for. All Acme records and scenario assumptions in this walkthrough are synthetic.

## Set up an isolated rehearsal

The verified local presentation uses `http://127.0.0.1:3049/login` and the clean `rsf_acme_demo_presentation` database. Use the following setup when rebuilding or moving to another workstation.

Use a fresh local PostgreSQL database. The seed command requires an explicit loopback URL for a database named `rsf_acme_demo` or `rsf_acme_demo_*` and refuses to seed alongside other organizations or users. It inserts the Acme fixture in one transaction and reuses existing matching skill names and proficiency levels in an otherwise unoccupied database. Running it again preserves the prior rehearsal state. Use a **new empty database** to replay the initial conditions after a rehearsal or browser test.

If you need a disposable PostgreSQL cluster, run these commands on your workstation with PostgreSQL installed. Keep the printed directory for shutdown.

```bash
acme_pg_dir="$(mktemp -d /tmp/rsf-acme-pg.XXXXXX)"
initdb -D "$acme_pg_dir/data" -A trust --no-locale -E UTF8
pg_ctl -D "$acme_pg_dir/data" -l "$acme_pg_dir/postgres.log" \
  -o "-h 127.0.0.1 -p 55439 -k $acme_pg_dir" start
printf '%s\n' "$acme_pg_dir"
```

From the repository root, with Python dependencies installed in `.venv` and frontend dependencies installed:

```bash
# Use the port and PostgreSQL login for your local demo cluster.
export PGHOST=127.0.0.1 PGPORT=55439
createdb rsf_acme_demo
export DATABASE_URL="postgresql+psycopg2://$(id -un)@127.0.0.1:55439/rsf_acme_demo"

cd backend
../.venv/bin/alembic upgrade head
../.venv/bin/python -m app.seed_stakeholder_demo --database-url "$DATABASE_URL"
../.venv/bin/python -m app.seed_stakeholder_demo --database-url "$DATABASE_URL"
LLM_PROVIDER=stub AI_PROVIDER=stub CORS_ORIGINS=http://127.0.0.1:3049 \
  ../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8049
```

For password-authenticated PostgreSQL, supply your local connection URL. Keep this instance on loopback. In another terminal, from the repository root:

```bash
cd frontend
export API_PROXY_TARGET=http://127.0.0.1:8049
npm run build
npm run start -- --hostname 127.0.0.1 --port 3049
```

Check `curl http://127.0.0.1:8049/health` and open `http://127.0.0.1:3049/login`. Use a separate browser profile or browser context for each presenter account. To enter a page after login, use `/login?from=/path`; the default login opens `/welcome`. Enter the email and shared local fixture password **`Acme-demo-only-2026!`**, then click **Sign in**.

| Presenter | Email | Application role | Start at |
| --- | --- | --- | --- |
| Priya Shah, framework owner | `priya@acme-demo.rsf.local` | `hr_admin` | `/org/roles/ACME-SENIOR` |
| Daniel Reyes, team lead | `daniel@acme-demo.rsf.local` | `manager` | `/org/manage` |
| Maya Chen, Risk Data Analyst | `maya@acme-demo.rsf.local` | `employee` | `/org/gaps/ACME-MAYA/ACME-SENIOR` |
| Aisha Morgan, subject matter expert | `aisha@acme-demo.rsf.local` | `expert` | `/learning/validation` |
| Sofia Patel, workforce sponsor | `sofia@acme-demo.rsf.local` | `executive` | `/intelligence` |

## Persona-wise script

### 1. Priya generates the role framework

1. Open `/org/roles/ACME-SENIOR`. Show the three published requirements on **Senior Risk Data Analyst**.
2. Open **Home** at `/`. Enter **Senior Risk Data Analyst** in **Job Role**, choose the matching Acme role if suggested, and click **Generate Framework**. For the verified API route, send `{"job_role":"Senior Risk Data Analyst","domain":"Risk Analytics","industry":"Financial Services"}` to `POST /api/v1/frameworks/generate` as Priya. Use its returned `framework_pixel_id` to open `/frameworks/{pixelId}`.
3. Show SQL L3, Model Validation L4, and Risk Control Testing L4. This is a framework snapshot assembled from published tenant catalog records. The two underlying Acme job roles come from the seed.

**Say** “The destination role gives us three explicit requirements. We can reuse the bank’s skill definitions and record the proficiency each role needs.”

### 2. Daniel proposes, Priya approves

1. As Daniel, open **Approvals & Proposals** at `/org/manage`. Under **Propose mapping change**, enter Pixel ID `PX-ACME-ANALYST-ACME-CONTROLS`, select **L3**, **Mandatory**, **High**, and use reason **Add a control walkthrough requirement.** Click **Submit for review**.
2. Show **In Review** and the L2 → L3 change. Daniel can propose for a direct report’s role. His review request returns HTTP 403 and his screen has no **Record decision** action.
3. As Priya, open **Role Frameworks** at `/org/manage`. Under **Mapping review queue**, find the matching Pixel ID. Enter **Walkthrough requirement verified.**, select **Approve and publish**, and click **Record decision**.
4. Reload. The proposal is **Published** and the Risk Data Analyst mapping now requires L3. The destination mapping remains L4.

**Say** “Daniel knows the work has changed. Priya verifies the change against the role standard before the published requirement changes.”

### 3. Maya inspects her destination gap

1. As Maya, open `/org/gaps/ACME-MAYA/ACME-SENIOR`. Use **My Skills & Gaps** at `/me` for her current-role view and the direct destination link for this comparison.
2. Show SQL L3/L3, Model Validation L2/L4, and Risk Control Testing L3/L4. The seeded newer Model Validation self-rating is L5; the official comparison uses the validated L2.

**Say** “Maya brings verified SQL proficiency into the move. The plan needs to address what the destination role still requires.”

### 4. Maya takes the quiz and Aisha validates evidence

1. As Maya, open **Skill Assessments** at `/assessments`. In **Assigned to Me**, find **Model Validation Fundamentals** and click **Start Assessment**.
2. Select **An untouched holdout set**. Click **Review & Submit** or **Submit Assessment**, then **Confirm Submission**. Open the result transcript and confirm the quiz passed.
3. As Aisha, open **Evidence Reviews** at `/learning/validation`. Find Maya’s existing claim `ACME-MODEL-CLAIM`. Select **L4** and enter **Verified holdout methodology and reviewed the back-test and drift thresholds.** Click **Record validated proficiency**.
4. Reload Maya’s destination gap page. Model Validation is now validated at L4. Risk Control Testing is the remaining gap at L3/L4.

**Say** “This quiz checks the fundamentals. Aisha separately reviews Maya’s work evidence and records her assessment against the senior-role standard.”

### 5. Maya creates a development plan

1. Open **Career Navigator** at `/mobility`. In the default career options tab, find the saved **Senior Risk Data Analyst** aspiration. Click **Create 3-Stage Development Plan from Gaps** and note the returned plan ID.
2. The newly generated plan contains only Risk Control Testing, L3 → L4, with an app estimate of 20 hours for the one gap point. SQL and Model Validation are already satisfied. Reopen the destination gap page to view the roadmap or retrieve the exact returned plan via the roadmap API in the mapping below.
3. Open **Development Plan** at `/learning/tasks`. Show **Test a synthetic approval control**, the seeded practice task. The task was scheduled during setup and is linked to the baseline learning plan.

**Say** “Recognition changes the assignment. Maya’s next development step is an applied control test targeted at the single remaining gap.”

### 6. Sofia reviews intelligence and workforce scenarios

1. As Sofia, open **Workforce Intelligence** at `/intelligence`. Point out the cohort privacy notice. Acme has two synthetic workforce records, so use the privacy suppression as part of the story.
2. Open **Workforce Planning** at `/planning`. Select **Risk Modernisation Baseline** and then **Risk Modernisation Expansion** in **Saved plan**. Compare the Senior Risk Data Analyst row. These scenarios assume one and three planned senior analysts, respectively.
3. Use **Recalculate** if you want to show the draft scenario recalculated with the latest assessments. Read current results from the UI. Sofia may work with planning scenarios, and receives HTTP 403 if she tries to propose a taxonomy mapping change.

**Say** “With consistent role standards and verified skill evidence, we can discuss what to develop internally and what hiring demand we should plan for. These are two planning assumptions for this rehearsal.”

## Frontend, API, data and permissions

All API paths below are relative to `/api/v1`. Use a login response’s bearer token when accessing FastAPI directly. The browser test uses real authentication and the live API.

| Act | Frontend | API | PostgreSQL records and authorization |
| --- | --- | --- | --- |
| All | `/login`, `/welcome` | `POST /auth/login`, `GET /auth/me` | `users`, `companies`, and employee links for Maya and Daniel |
| 1 | `/`, `/org/roles/{roleId}`, `/frameworks/{pixelId}` | `GET /org/roles/{role_id}`, `POST /frameworks/generate`, `GET /frameworks/{pixel_id}` | `job_roles`, `skills`, `proficiency_levels`, `role_skill_mappings`, `generated_frameworks`, `validated_role_skills`. Priya generates using Acme’s published mappings. |
| 2 | `/org/manage` | `GET /org/mapping-proposals`, `POST /org/mappings/{pixel_id}/proposals`, `POST /org/mapping-proposals/{id}/review`, `GET /org/role-skill-mappings/{pixel_id}` | `mapping_change_proposals`, `role_skill_mappings`, `data_change_history`. Daniel is scoped to team roles. Priya has `mapping:approve`. HR self-approval is blocked. |
| 3 | `/me`, `/org/gaps/{employeeId}/{roleId}` | `GET /org/employees/{employee_id}/gaps/{role_id}`, `GET /org/employees/{employee_id}/career-readiness/{role_id}`, `GET /mobility/readiness/{employee_id}/{target_role_id}` | `employees`, `employee_skill_assessments`, published `role_skill_mappings`. Maya reads her own verified results. |
| 4 | `/assessments`, `/assessments/{attemptUid}/result`, `/learning/validation` | `GET /assessments/my-assignments`, `POST /assessments/{id}/start`, `POST /assessments/attempts/{uid}/submit`, `GET /validation/review-requests`, `POST /validation/claims/{uid}/validate` | `assessments`, `assessment_assignments`, `assessment_attempts`, `employee_skill_claims`, `employee_skill_assessments`, `assessment_audit_logs`. Maya attempts her assigned quiz. Aisha has `assessment:validate`. |
| 5 | `/mobility`, `/learning/tasks`, `/org/gaps/{employeeId}/{roleId}` | `GET /mobility/aspirations`, `POST /mobility/aspirations/{id}/create-learning-plan`, `GET /learning/roadmaps`, `GET /learning/roadmaps/{id}`, `GET /learning/tasks/daily` | `employee_career_aspirations`, `learning_plans`, `learning_plan_items`, `learning_tasks`. Maya can generate from her own aspiration. |
| 6 | `/intelligence`, `/planning` | `GET /intelligence/summary`, `GET /intelligence/heatmap`, `GET /planning/scenarios`, `GET /planning/plans/{id}`, `POST /planning/plans/{id}/calculate` | `workforce_plans`, `workforce_plan_roles`, `workforce_plan_skills` and published framework / proficiency data. Sofia can read aggregates and use planning controls. |

## Recovery

- **Wrong persona or login failure** — Check the email suffix and active browser profile. If the Acme accounts are absent, verify the API’s `DATABASE_URL`, then rerun the explicit seed command. The seed creates five login accounts and two linked workforce records.
- **Unexpected screen or a different organization** — Confirm the page uses port 3049 and the Next build used the demo API proxy on port 8049. Sign out and use the direct persona URL. Use `/org/manage` for live mapping governance. The separate `/approvals` page uses in-memory sample proposals.
- **Approval or claim already consumed** — These are persisted transactions. Open an unused `rsf_acme_demo_*` database, migrate, seed, and restart FastAPI with the new URL. The browser test likewise consumes approval, assessment and claim state.
- **Learning task appears overdue** — The daily task endpoint defaults to a window starting today. Seed a fresh rehearsal database for the live session if the original task date has passed.
- **Blank intelligence cohort** — Show the privacy threshold and compare the two saved workforce scenarios. The small fixture does not represent a production employee population.

## Verification commands

For the browser rehearsal, point the application at a freshly seeded **disposable** Acme database:

```bash
cd frontend
RSF_ACME_DEMO_E2E=1 E2E_BASE_URL=http://127.0.0.1:3049 \
  npm run test:e2e -- stakeholder-demo.spec.ts --reporter=list
```

For the existing backend suite, use a separate, empty test database with `DATABASE_URL` and `TEST_DATABASE_URL` both pointing to that database. From `backend/`:

```bash
../.venv/bin/alembic upgrade head
../.venv/bin/python -m app.importer ../data/Role_Skill_Framework_3_Companies_3_Domains_Readable_v3_1.xlsx
../.venv/bin/python -m app.seed_demo
LLM_PROVIDER=stub AI_PROVIDER=stub ../.venv/bin/python -m pytest -q \
  tests/test_maker_checker_and_executive.py tests/test_claim_review_workflow.py \
  tests/test_employee_development_workflow.py tests/test_career_mobility_hub.py \
  tests/test_workforce_intelligence.py tests/test_assessments_and_ai.py \
  tests/test_v050_assessment_management.py tests/test_postgres_integration.py
```

## Readiness checklist and execution evidence

Rehearsal date: **23 November 2026 (IST)**. PostgreSQL ran in a new loopback cluster, with separate databases for the fixture, browser mutations, and workbook-backed backend tests.

| Check | Result | Observed evidence |
| --- | --- | --- |
| Isolation and repeatable seed | Pass | Fresh Alembic upgrade, then Acme seed and repeat seed. SQL confirmed 1 organization, 5 login accounts, 2 employees, 6 mappings, 4 baseline proficiency records, 1 task and 2 workforce plans in the untouched presentation fixture. |
| Focused backend verification | Pass | **40 passed** on the isolated workbook-backed test database, including maker–checker self-review rejection, expert and manager claim review, assessments, readiness, learning and PostgreSQL integration. |
| 1. Published catalog to generated framework | Pass | Browser generation returned HTTP 200, `kb_only`, and the three Acme skills. The snapshot was retrieved separately by Pixel ID. |
| 2. Maker–checker and persistence | Pass | Manager review rejected with HTTP 403. PostgreSQL recorded `Published`, distinct `manager` and `hr_admin` actors, and the updated L3 requirement. |
| 3. Employee gap and access control | Pass | Three verified gap points before assessment. SQL met at L3, and Model Validation used validated L2 despite a newer self-rating. Maya received HTTP 403 querying Daniel’s gap. |
| 4. Assessment and expert validation | Pass | The submitted quiz persisted as `PASSED`. Maya’s independent validation request was denied with HTTP 403. Aisha’s review wrote a validated L4 record and the destination gap fell to one point. |
| 5. Gap-derived development plan | Pass | A second read after browser reload returned exactly one plan item. SQL confirmed Risk Control Testing L3 → L4, gap 1, estimated 20 hours. The seeded task was visible in the daily queue. |
| 6. Executive intelligence and planning | Pass | Sofia saw cohort suppression at threshold 5, opened both scenarios and recalculated Expansion. The senior role held 0 current and 3 planned. Cross-company queries, plan approval, and taxonomy mutation returned HTTP 403. |
| Production build and complete browser rehearsal | Pass | `next build` exited 0 and completed static generation for all 41 pages. Chrome Playwright reported **1 passed (14.7s)** for the six-act journey, with five separate role-based logins, against the built Next.js app, FastAPI, and PostgreSQL. |

The raw local logs are in `/tmp/rsf-stakeholder`: `backend-verified.log`, `build-acceptance.log`, `playwright-acceptance.log`, `api-acceptance.log`, and `postgres-evidence.log`. The initial seed failed with PostgreSQL’s missing publication column, a subsequent browser run failed at expert validation with HTTP 403, and another failed at the executive dashboard heading. The final verification above includes the fixes for each failure.

### Fixes verified during rehearsal

- The PostgreSQL migration chain now adds the model’s mapping publication status and defaults existing rows to `Published` where the column was absent.
- Evidence Reviews now shows the live claim queue for experts. The backend writes the validated proficiency, claim status, and audit entry in one transaction, with the expert restricted to tenant-scoped claim review.
- HR and manager governance navigation points to the data-backed mapping queue at `/org/manage`.
- Executive intelligence and planning screens use the existing API permissions. Assigned executives and analysts are scoped to their own company, and workforce plan approval remains with HR and administrators.
- Career Navigator resolves the comparison defaults from available organization roles. The preliminary requests for workbook role IDs failed against the Acme-only catalog.

### Outstanding blockers and presenter constraints

The final six-act rehearsal passed. Use these constraints when presenting.

- The underlying job roles are prepared by the seed. Act 1 creates a framework snapshot.
- Acme’s two linked employee records trigger privacy suppression. The executive discussion uses the saved planning assumptions.
- The daily task is a pre-seeded practice item. Creating a plan through the aspiration action creates gap items, and the seeded task remains available in the daily queue.
- Each browser replay needs a clean Acme database. Reapplying the seed preserves prior evidence and decisions.
