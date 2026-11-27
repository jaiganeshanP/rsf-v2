# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: postgres.sql-demo.ts >> SQL-D: real workbook column aliases, unresolved rows, confirmation and duplicate prevention
- Location: e2e/postgres.sql-demo.ts:14:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByText(/Preview ready.*1 duplicate/)
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByText(/Preview ready.*1 duplicate/) with timeout 15000ms
  - waiting for getByText(/Preview ready.*1 duplicate/)

```

```yaml
- complementary "Application sidebar":
  - link "Role Skill Framework":
    - /url: /
    - text: RoleSkillMap
  - button "Collapse sidebar" [expanded]
  - button "Search navigation": Search pages
  - navigation "Role navigation":
    - paragraph: Workspace
    - link "Role frameworks":
      - /url: /
    - link "Market data":
      - /url: /market-data
    - link "Organisation":
      - /url: /org
    - link "Career mobility":
      - /url: /mobility
    - paragraph: Management
    - link "Team validation":
      - /url: /manager
    - link "Workforce intelligence":
      - /url: /intelligence
    - link "Workforce planning":
      - /url: /planning
    - link "Framework evolution":
      - /url: /evolution
    - link "Skill Library":
      - /url: /skills
    - link "Evidence sources":
      - /url: /sources
    - link "Organisation setup & reviews":
      - /url: /org/manage
    - link "Data management":
      - /url: /data-management
    - link "Governance":
      - /url: /admin
  - paragraph: SQL Demo platform_admin
  - paragraph: platform admin workspace
- banner:
  - button "Toggle sidebar" [expanded]
  - paragraph: Data management
  - paragraph: Your skills. Your next step.
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - text: SQL Demo platform_admin
  - button "Sign out"
- main:
  - heading "Data Management (CSV & Excel)" [level=1]
  - paragraph: Bulk import, preview, validate, export, and manage JDs, roles, domains, stacks, skills, short forms, synonyms, and market evidence.
  - link "← Back to Role Generator":
    - /url: /
  - alert: Please select a .csv or .xlsx file.
  - text: 1. Select Dataset
  - combobox "1. Select Dataset":
    - option "1. Original Job Descriptions (2 records)" [selected]
    - option "2. Job Roles & Role Variations (18 records)"
    - option "3. Domains & Subdomains (18 records)"
    - option "4. Technology Stacks (31 records)"
    - option "5. Skills & Skill Categories (65 records)"
    - option "6. Short-Form Words & Full Forms (0 records)"
    - option "7. Skill Synonyms & Aliases (0 records)"
    - option "8. Fresher & Experienced Skill Configs (16 records)"
    - option "9. Mandatory & Preferred Role-Skill Mappings (282 records)"
    - option "10. Market Evidence & P1/P2 Datasets (2 records)"
  - paragraph: Approved aliases can identify a role. Missing posting IDs or industries are reported as unresolved; they are never invented.
  - button "Template (.csv)"
  - button "Template (.xlsx)"
  - button "Export (.csv)"
  - button "Export (.xlsx)"
  - text: 2. Upload CSV (.csv) or Excel (.xlsx)
  - button "2. Upload CSV (.csv) or Excel (.xlsx)"
  - checkbox "Allow updating existing records by unique ID"
  - text: Allow updating existing records by unique ID
  - button "Upload & Preview"
  - heading "Import History & Rollback" [level=2]
  - table:
    - rowgroup:
      - row "Batch ID Dataset File Counts Uploaded By Status Actions":
        - columnheader "Batch ID"
        - columnheader "Dataset"
        - columnheader "File"
        - columnheader "Counts"
        - columnheader "Uploaded By"
        - columnheader "Status"
        - columnheader "Actions"
    - rowgroup:
      - row "IMP-BE92BB9743 job_descriptions rsf-sql-demo-partial.xlsx 1 ins / 0 upd / 2 err platform@sql-demo.invalid Success (Committed) ✓ Success Rollback":
        - cell "IMP-BE92BB9743"
        - cell "job_descriptions"
        - cell "rsf-sql-demo-partial.xlsx"
        - cell "1 ins / 0 upd / 2 err"
        - cell "platform@sql-demo.invalid"
        - cell "Success (Committed)"
        - cell "✓ Success Rollback":
          - text: ✓ Success
          - button "Rollback"
      - row "IMP-ABDE2895DC job_descriptions rsf-sql-demo-valid.xlsx 1 ins / 0 upd / 0 err platform@sql-demo.invalid Success (Committed) ✓ Success Rollback":
        - cell "IMP-ABDE2895DC"
        - cell "job_descriptions"
        - cell "rsf-sql-demo-valid.xlsx"
        - cell "1 ins / 0 upd / 0 err"
        - cell "platform@sql-demo.invalid"
        - cell "Success (Committed)"
        - cell "✓ Success Rollback":
          - text: ✓ Success
          - button "Rollback"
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
  10 | test("SQL-B: current Python L2, target L4, persisted roadmap skips L1/L2",async({page})=>{await login(page,"employee@sql-demo.invalid");await page.goto("/org/gaps/SQLDEMO-E001/DEMO-SPY");await expect(page.getByText("Senior Python Developer",{exact:true}).first()).toBeVisible();const response=await page.request.get("/api/v1/org/employees/SQLDEMO-E001/gaps/DEMO-SPY",{headers:await headers(page)});expect(response.ok()).toBeTruthy();const gaps=await response.json();const python=gaps.items.find((x:{skill_id:string})=>x.skill_id==="S002");expect(python).toMatchObject({actual_level:2,required_level:4,gap_levels:2});expect(python.recommended_levels).toEqual([3,4]);await record("demo-b-gap-api",{employee_id:"SQLDEMO-E001",target_role_id:"DEMO-SPY"},gaps);const generated=page.waitForResponse(r=>r.url().includes("/learning/roadmaps/generate")&&r.request().method()==="POST");await page.getByRole("button",{name:"Generate Roadmap",exact:true}).click();const saved=await generated;expect(saved.ok()).toBeTruthy();const plan=await saved.json();const items=Object.values(plan.stages).flat() as {skill_id:string;current_level:number;target_level:number;progression:{milestones:{level:number}[]}}[];const skill=items.find(x=>x.skill_id==="S002");expect(skill?.current_level).toBe(2);expect(skill?.target_level).toBe(4);expect(skill?.progression.milestones.map(x=>x.level)).toEqual([3,4]);await record("demo-b-roadmap-api",{target_role_id:"DEMO-SPY"},plan);await page.reload();await expect(page.getByText("Personalised Learning Roadmap",{exact:true})).toBeVisible();await page.screenshot({path:`${evidence}/demo-b-progression.png`,fullPage:true});});
  11 | 
  12 | test("SQL-C: HR company ownership denies foreign read and mutation",async({page})=>{await login(page,"hr-b@sql-demo.invalid");const read=await page.request.get("/api/v1/org/roles/DEMO-SPY",{headers:await headers(page)});expect([403,404]).toContain(read.status());const change=await page.request.put("/api/v1/org/roles/DEMO-SPY",{headers:await headers(page),data:{job_title:"Unauthorised cross-tenant change",reason:"SQL demo negative test"}});expect([403,404]).toContain(change.status());await record("demo-c-isolation",{foreign_role_id:"DEMO-SPY",actor_company:"C002"},{read_status:read.status(),write_status:change.status()});await page.goto("/org/roles/DEMO-SPY");await expect(page.getByText(/Access denied|not found|different organisation/i).first()).toBeVisible();await expect(page.getByRole("heading",{name:"Senior Python Developer",exact:true})).toHaveCount(0);await page.screenshot({path:`${evidence}/demo-c-isolation.png`,fullPage:true});});
  13 | 
> 14 | test("SQL-D: real workbook column aliases, unresolved rows, confirmation and duplicate prevention",async({page})=>{await login(page,"platform@sql-demo.invalid");await page.goto("/data-management");await page.getByLabel("1. Select Dataset").selectOption("job_descriptions");await page.getByLabel("2. Upload CSV (.csv) or Excel (.xlsx)").setInputFiles(`${evidence}/rsf-sql-demo-valid.xlsx`);await page.getByRole("button",{name:"Upload & Preview",exact:true}).click();await expect(page.getByText(/Preview ready.*1 valid.*0 error/)).toBeVisible();await page.getByRole("button",{name:"Confirm Import",exact:true}).click();await expect(page.getByText(/confirmed: 1 inserted/)).toBeVisible();await page.getByLabel("2. Upload CSV (.csv) or Excel (.xlsx)").setInputFiles(`${evidence}/rsf-sql-demo-partial.xlsx`);await page.getByRole("button",{name:"Upload & Preview",exact:true}).click();await expect(page.getByText(/Preview ready.*1 valid.*2 error/)).toBeVisible();await expect(page.getByText(/Unresolved field/).first()).toBeVisible();await page.screenshot({path:`${evidence}/demo-d-preview.png`,fullPage:true});await page.getByRole("button",{name:"Confirm Import",exact:true}).click();await expect(page.getByText(/confirmed: 1 inserted/)).toBeVisible();await page.getByLabel("2. Upload CSV (.csv) or Excel (.xlsx)").setInputFiles(`${evidence}/rsf-sql-demo-partial.xlsx`);await page.getByRole("button",{name:"Upload & Preview",exact:true}).click();await expect(page.getByText(/Preview ready.*1 duplicate/)).toBeVisible();await page.screenshot({path:`${evidence}/demo-d-duplicate.png`,fullPage:true});const response=await page.request.get("/api/v1/data-management/history",{headers:await headers(page)});const history=await response.json();await record("demo-d-history-api",{dataset_type:"job_descriptions"},{batches:history.batches.filter((x:{filename:string})=>x.filename==="rsf-sql-demo-partial.xlsx").map((x:{batch_uid:string;status:string;valid_rows:number;error_rows:number;duplicate_rows:number;inserted_count:number})=>({batch_uid:x.batch_uid,status:x.status,valid_rows:x.valid_rows,error_rows:x.error_rows,duplicate_rows:x.duplicate_rows,inserted_count:x.inserted_count}))});});
     |                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             ^ Error: expect(locator).toBeVisible() failed
  15 | 
```