# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: postgres.sql-demo.ts >> SQL-B: current Python L2, target L4, persisted roadmap skips L1/L2
- Location: e2e/postgres.sql-demo.ts:10:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator:  getByText('Senior Python Developer', { exact: true }).first()
Expected: visible
Received: hidden
Timeout:  15000ms

Call log:
  - Expect "toBeVisible" getByText('Senior Python Developer', { exact: true }).first() with timeout 15000ms
  - waiting for getByText('Senior Python Developer', { exact: true }).first()
    32 × locator resolved to <strong>Senior Python Developer</strong>
       - unexpected value "hidden"

```

```yaml
- complementary "Application sidebar":
  - link "Role Skill Framework":
    - /url: /assessments
    - text: RoleSkillMap
  - button "Collapse sidebar" [expanded]
  - button "Search navigation": Search pages
  - navigation "Role navigation":
    - paragraph: Workspace
    - link "Career mobility":
      - /url: /mobility
    - paragraph: Learning
    - link "Assessments":
      - /url: /assessments
    - link "Skill evidence":
      - /url: /learning/validation
    - link "Learning tasks":
      - /url: /learning/tasks
    - link "Learning streaks":
      - /url: /learning/streaks
  - paragraph: SQL Demo employee
  - paragraph: employee workspace
- banner:
  - button "Toggle sidebar" [expanded]
  - paragraph: Workspace
  - paragraph: Your skills. Your next step.
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "0 day learning streak":
    - /url: /learning/streaks
    - text: 0 days
  - text: SQL Demo employee
  - button "Sign out"
- main:
  - link "← Back to Organization Portal":
    - /url: /org
  - text: SQLDEMO-E001 Demo data 0 archived skill(s) excluded
  - heading "Synthetic SQL Demo Employee vs Senior Python Developer (DEMO-SPY)" [level=1]
  - paragraph: FinEdge Technologies · Data & Analytics
  - text: "Status: incomplete_assessment"
  - term: Assessment Coverage
  - definition: 50%
  - definition: 1 / 2 assessed
  - term: Assessed Match Rate
  - definition: 0%
  - definition: 0 met
  - term: Demonstrated Coverage
  - definition: 0%
  - definition: Official meets / all required
  - term: Gaps / Not Assessed
  - definition: 1 gaps · 1 unassessed
  - text: Career Planning & Promotion Pathway Growth Horizon
  - paragraph:
    - text: To advance toward the next seniority milestone, prioritize closing the
    - strong: 1 active skill gaps
    - text: and completing evaluations for
    - strong: 1 unassessed competencies
    - text: .
  - text: "Promotion Readiness:"
  - paragraph: 0%
  - text: Official Readiness Indicator Assessment Incomplete
  - paragraph: Complete official assessments for 1 unassessed skill(s) to verify role readiness.
  - text: "Mandatory Coverage:"
  - paragraph: 0%
  - text: ⚠️ 1 skill(s) have not yet been evaluated. Missing assessments are not assumed to be zero.
  - table:
    - rowgroup:
      - row "Skill Required Demonstrated Level Status & Adaptive Progression Unverified Assessment Competencies & Actions":
        - columnheader "Skill"
        - columnheader "Required"
        - columnheader "Demonstrated Level"
        - columnheader "Status & Adaptive Progression"
        - columnheader "Unverified Assessment"
        - columnheader "Competencies & Actions"
    - rowgroup:
      - row "SQL PX-DEMO-SPY-S001 · Mandatory L3 · Competent Not assessed (—) Never assumed L0 Not Assessed Placement assessment recommended None Competencies Placement History":
        - cell "SQL PX-DEMO-SPY-S001 · Mandatory":
          - paragraph: SQL
          - paragraph: PX-DEMO-SPY-S001 · Mandatory
        - cell "L3 · Competent"
        - cell "Not assessed (—) Never assumed L0":
          - text: Not assessed (—)
          - paragraph: Never assumed L0
        - cell "Not Assessed Placement assessment recommended":
          - text: Not Assessed
          - paragraph: Placement assessment recommended
        - cell "None"
        - cell "Competencies Placement History":
          - button "Competencies"
          - link "Placement":
            - /url: /assessments
          - button "History"
      - row "Python PX-DEMO-SPY-S002 · Mandatory L4 · Advanced L2 (Foundational) Validated · 2026-11-18 Upgrade Needed (-2) L3 → L4 Levels 1 & 2 already demonstrated and skipped. None Competencies Start L3 History":
        - cell "Python PX-DEMO-SPY-S002 · Mandatory":
          - paragraph: Python
          - paragraph: PX-DEMO-SPY-S002 · Mandatory
        - cell "L4 · Advanced"
        - cell "L2 (Foundational) Validated · 2026-11-18":
          - text: L2 (Foundational)
          - paragraph: Validated · 2026-11-18
        - cell "Upgrade Needed (-2) L3 → L4 Levels 1 & 2 already demonstrated and skipped.":
          - text: Upgrade Needed (-2) L3 → L4
          - paragraph: Levels 1 & 2 already demonstrated and skipped.
        - cell "None"
        - cell "Competencies Start L3 History":
          - button "Competencies"
          - link "Start L3":
            - /url: /learning/tasks
          - button "History"
  - heading "Personalised Learning Roadmap" [level=2]
  - paragraph: Structured multi-stage study plan derived from transparent gap analysis
  - text: "Daily Commitment:"
  - combobox:
    - option "15 mins / day"
    - option "30 mins / day" [selected]
    - option "45 mins / day"
    - option "60 mins / day"
  - button "Generate Roadmap"
  - heading "Record New Assessment" [level=2]
  - text: Skill
  - combobox "Skill":
    - option "SQL (S001)" [selected]
    - option "Python (S002)"
  - text: Level (1–5)
  - combobox "Level (1–5)":
    - option "Level 1"
    - option "Level 2"
    - option "Level 3" [selected]
    - option "Level 4"
    - option "Level 5"
  - text: Provenance (required)
  - combobox "Provenance (required)" [disabled]:
    - option "Validated"
    - option "Manager assessed"
    - option "Self-assessed" [selected]
    - option "Unknown"
  - text: Evidence / Note (optional)
  - textbox "Evidence / Note (optional)"
  - button "Submit Assessment"
  - heading "Assessment History" [level=2]
  - paragraph: Select “History” on any skill row to inspect chronological provenance events (newest first).
- alert
```

# Test source

```ts
  1  | import {test,expect,type Page} from "@playwright/test";
  2  | import {readFile,writeFile} from "node:fs/promises";
  3  | const evidence="/Users/JAI/rsf/docs/reports/rsf-20261118/evidence";
  4  | async function login(page:Page,email:string){const access=JSON.parse(await readFile("/private/tmp/rsf-sql-demo-access.json","utf8"));await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill(access.password);await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
  5  | async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}
  6  | async function record(name:string,input:unknown,output:unknown){await writeFile(`${evidence}/${name}.json`,JSON.stringify({input,output},null,2));}
  7  | 
  8  | test("SQL-A: SR Python Dev resolves to PostgreSQL role, mapped skills and consistent export ID",async({page})=>{await login(page,"hr-a@sql-demo.invalid");const resolution=await page.request.get("/api/v1/roles/resolve?q=SR%20Python%20Dev",{headers:await headers(page)});expect(resolution.ok()).toBeTruthy();const resolved=await resolution.json();expect(resolved.canonical_role_id).toBe("OFFICIAL-DEMO-SPY");expect(resolved.evidence.record_id).toBe("DEMO-SPY");await record("demo-a-role-api",{query:"SR Python Dev"},resolved);await page.goto("/");await page.getByLabel("Job Role",{exact:true}).fill("SR Python Dev");await expect(page.getByRole("region",{name:"Expanded keyword search matches"})).toContainText("Senior Python Developer");const confirm=page.getByRole("button",{name:/Confirm Senior Python Developer/});if(await confirm.isVisible())await confirm.click();await page.getByRole("button",{name:"Generate Framework",exact:true}).click();await expect(page).toHaveURL(/\/frameworks\/FW-DEMO-SPY-/);await expect(page.getByRole("heading",{name:"Senior Python Developer",exact:true})).toBeVisible();await expect(page.locator("tbody tr")).toHaveCount(2);await page.screenshot({path:`${evidence}/demo-a-framework.png`,fullPage:true});const download=page.waitForEvent("download");await page.getByRole("button",{name:"Export CSV",exact:true}).click();const file=await download;const csv=await readFile((await file.path())!,"utf8");expect(csv).toContain("OFFICIAL-DEMO-SPY");expect(csv).toContain("PX-DEMO-SPY-S002");await writeFile(`${evidence}/demo-a-export.csv`,csv);});
  9  | 
> 10 | test("SQL-B: current Python L2, target L4, persisted roadmap skips L1/L2",async({page})=>{await login(page,"employee@sql-demo.invalid");await page.goto("/org/gaps/SQLDEMO-E001/DEMO-SPY");await expect(page.getByText("Senior Python Developer",{exact:true}).first()).toBeVisible();const response=await page.request.get("/api/v1/org/employees/SQLDEMO-E001/gaps/DEMO-SPY",{headers:await headers(page)});expect(response.ok()).toBeTruthy();const gaps=await response.json();const python=gaps.items.find((x:{skill_id:string})=>x.skill_id==="S002");expect(python).toMatchObject({actual_level:2,required_level:4,gap_levels:2});expect(python.recommended_levels).toEqual([3,4]);await record("demo-b-gap-api",{employee_id:"SQLDEMO-E001",target_role_id:"DEMO-SPY"},gaps);const generated=page.waitForResponse(r=>r.url().includes("/learning/roadmaps/generate")&&r.request().method()==="POST");await page.getByRole("button",{name:"Generate Roadmap",exact:true}).click();const saved=await generated;expect(saved.ok()).toBeTruthy();const plan=await saved.json();const items=Object.values(plan.stages).flat() as {skill_id:string;current_level:number;target_level:number;progression:{milestones:{level:number}[]}}[];const skill=items.find(x=>x.skill_id==="S002");expect(skill?.current_level).toBe(2);expect(skill?.target_level).toBe(4);expect(skill?.progression.milestones.map(x=>x.level)).toEqual([3,4]);await record("demo-b-roadmap-api",{target_role_id:"DEMO-SPY"},plan);await page.reload();await expect(page.getByText("Personalised Learning Roadmap",{exact:true})).toBeVisible();await page.screenshot({path:`${evidence}/demo-b-progression.png`,fullPage:true});});
     |                                                                                                                                                                                                                                                                         ^ Error: expect(locator).toBeVisible() failed
  11 | 
  12 | test("SQL-C: HR company ownership denies foreign read and mutation",async({page})=>{await login(page,"hr-b@sql-demo.invalid");const read=await page.request.get("/api/v1/org/roles/DEMO-SPY",{headers:await headers(page)});expect([403,404]).toContain(read.status());const change=await page.request.put("/api/v1/org/roles/DEMO-SPY",{headers:await headers(page),data:{job_title:"Unauthorised cross-tenant change",reason:"SQL demo negative test"}});expect([403,404]).toContain(change.status());await record("demo-c-isolation",{foreign_role_id:"DEMO-SPY",actor_company:"C002"},{read_status:read.status(),write_status:change.status()});await page.goto("/org/roles/DEMO-SPY");await expect(page.getByText(/Access denied|not found|different organisation/i).first()).toBeVisible();await expect(page.getByRole("heading",{name:"Senior Python Developer",exact:true})).toHaveCount(0);await page.screenshot({path:`${evidence}/demo-c-isolation.png`,fullPage:true});});
  13 | 
  14 | test("SQL-D: real workbook column aliases, unresolved rows, confirmation and duplicate prevention",async({page})=>{await login(page,"platform@sql-demo.invalid");await page.goto("/data-management");await page.getByLabel("1. Select Dataset").selectOption("job_descriptions");await page.getByLabel("2. Upload CSV (.csv) or Excel (.xlsx)").setInputFiles(`${evidence}/rsf-sql-demo-valid.xlsx`);await page.getByRole("button",{name:"Upload & Preview",exact:true}).click();await expect(page.getByText(/Preview ready.*1 valid.*0 error/)).toBeVisible();await page.getByRole("button",{name:"Confirm Import",exact:true}).click();await expect(page.getByText(/confirmed: 1 inserted/)).toBeVisible();await page.getByLabel("2. Upload CSV (.csv) or Excel (.xlsx)").setInputFiles(`${evidence}/rsf-sql-demo-partial.xlsx`);await page.getByRole("button",{name:"Upload & Preview",exact:true}).click();await expect(page.getByText(/Preview ready.*1 valid.*2 error/)).toBeVisible();await expect(page.getByText(/Unresolved field/).first()).toBeVisible();await page.screenshot({path:`${evidence}/demo-d-preview.png`,fullPage:true});await page.getByRole("button",{name:"Confirm Import",exact:true}).click();await expect(page.getByText(/confirmed: 1 inserted/)).toBeVisible();await page.getByLabel("2. Upload CSV (.csv) or Excel (.xlsx)").setInputFiles(`${evidence}/rsf-sql-demo-partial.xlsx`);await page.getByRole("button",{name:"Upload & Preview",exact:true}).click();await expect(page.getByText(/Preview ready.*1 duplicate/)).toBeVisible();await page.screenshot({path:`${evidence}/demo-d-duplicate.png`,fullPage:true});const response=await page.request.get("/api/v1/data-management/history",{headers:await headers(page)});const history=await response.json();await record("demo-d-history-api",{dataset_type:"job_descriptions"},{batches:history.batches.filter((x:{filename:string})=>x.filename==="rsf-sql-demo-partial.xlsx").map((x:{batch_uid:string;status:string;valid_rows:number;error_rows:number;duplicate_rows:number;inserted_count:number})=>({batch_uid:x.batch_uid,status:x.status,valid_rows:x.valid_rows,error_rows:x.error_rows,duplicate_rows:x.duplicate_rows,inserted_count:x.inserted_count}))});});
  15 | 
```