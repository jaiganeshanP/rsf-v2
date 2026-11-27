# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: management-evidence.spec.ts >> TC14: add an R001 employee and preserve self and manager assessment history
- Location: e2e/management-evidence.spec.ts:12:1

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: locator.selectOption: Test timeout of 60000ms exceeded.
Call log:
  - waiting for locator('section').filter({ has: getByRole('heading', { name: 'Create organisation account' }) }).getByLabel('Job role', { exact: true })

```

# Page snapshot

```yaml
- generic [ref=f1e1]:
  - generic [ref=f1e2]:
    - complementary "Application sidebar" [ref=f1e3]:
      - generic [ref=f1e4]:
        - link "Role Skill Framework" [ref=f1e5] [cursor=pointer]:
          - /url: /
        - button "Collapse sidebar" [expanded] [ref=f1e12] [cursor=pointer]
      - button "Search navigation" [ref=f1e17] [cursor=pointer]:
        - generic [ref=f1e21]: Search pages
      - navigation "Role navigation" [ref=f1e22]:
        - generic [ref=f1e23]:
          - paragraph [ref=f1e24]: Workspace
          - generic [ref=f1e25]:
            - link "Role frameworks" [ref=f1e26] [cursor=pointer]:
              - /url: /
            - link "Market data" [ref=f1e32] [cursor=pointer]:
              - /url: /market-data
            - link "Organisation" [ref=f1e36] [cursor=pointer]:
              - /url: /org
            - link "Career mobility" [ref=f1e42] [cursor=pointer]:
              - /url: /mobility
        - generic [ref=f1e47]:
          - paragraph [ref=f1e48]: Management
          - generic [ref=f1e49]:
            - link "Team validation" [ref=f1e50] [cursor=pointer]:
              - /url: /manager
            - link "Workforce intelligence" [ref=f1e57] [cursor=pointer]:
              - /url: /intelligence
            - link "Workforce planning" [ref=f1e62] [cursor=pointer]:
              - /url: /planning
            - link "Framework evolution" [ref=f1e68] [cursor=pointer]:
              - /url: /evolution
            - link "Skill Library" [ref=f1e74] [cursor=pointer]:
              - /url: /skills
            - link "Organisation setup & reviews" [ref=f1e78] [cursor=pointer]:
              - /url: /org/manage
            - link "Data management" [ref=f1e85] [cursor=pointer]:
              - /url: /data-management
      - generic [ref=f1e91]:
        - paragraph [ref=f1e92]: Isolated FinEdge Organisation Admin
        - paragraph [ref=f1e93]: org admin workspace
    - generic [ref=f1e94]:
      - banner [ref=f1e95]:
        - generic [ref=f1e96]:
          - generic [ref=f1e97]:
            - button "Toggle sidebar" [expanded] [ref=f1e98] [cursor=pointer]
            - generic [ref=f1e103]:
              - paragraph [ref=f1e104]: Organisation setup & reviews
              - paragraph [ref=f1e105]: Your skills. Your next step.
          - generic [ref=f1e106]:
            - button "More" [ref=f1e108] [cursor=pointer]
            - button "Start tutorial tour" [ref=f1e113] [cursor=pointer]:
              - generic [ref=f1e117]: Tour
            - button "Switch to dark theme" [ref=f1e118] [cursor=pointer]
            - button "Customize theme" [ref=f1e121] [cursor=pointer]
            - generic "Isolated FinEdge Organisation Admin" [ref=f1e128]:
              - generic [aria-hidden] [ref=f1e129]: IF
              - button "Sign out" [ref=f1e131] [cursor=pointer]
      - main [ref=f1e135]:
        - generic [ref=f1e136]:
          - heading "Organisation setup & reviews" [level=1] [ref=f1e137]
          - paragraph [ref=f1e138]: "Company: C001"
          - generic [ref=f1e139]:
            - generic [ref=f1e140]:
              - heading "Departments" [level=2] [ref=f1e141]
              - list [ref=f1e142]:
                - listitem [ref=f1e143]: Data & Analytics
                - listitem [ref=f1e144]: Product & Operations
                - listitem [ref=f1e145]: Risk & Compliance
                - listitem [ref=f1e146]: Technology & Engineering
              - generic [ref=f1e147]:
                - generic [ref=f1e148]:
                  - text: Department name
                  - textbox "Department name" [ref=f1e149]
                - generic [ref=f1e150]:
                  - text: Parent department
                  - combobox "Parent department" [ref=f1e151]:
                    - option "None" [selected]
                    - option "Data & Analytics"
                    - option "Product & Operations"
                    - option "Risk & Compliance"
                    - option "Technology & Engineering"
                - button "Add department" [ref=f1e152] [cursor=pointer]
            - generic [ref=f1e153]:
              - heading "Create organisation account" [level=2] [ref=f1e154]
              - generic [ref=f1e155]:
                - generic [ref=f1e156]:
                  - text: Full name
                  - textbox "Full name" [ref=f1e157]: UAT R001 Employee
                - generic [ref=f1e158]:
                  - text: Email
                  - textbox "Email" [ref=f1e159]: employee-uat-1795066960613@fixture.invalid
                - generic [ref=f1e160]:
                  - text: Initial password
                  - textbox "Initial password" [ref=f1e161]: UatFixturePassword123!
                - generic [ref=f1e162]:
                  - text: Account role
                  - combobox "Account role" [ref=f1e163]:
                    - option "HR Admin"
                    - option "Manager"
                    - option "Employee" [selected]
                - generic [ref=f1e164]:
                  - checkbox "Create a new employee profile" [checked] [active] [ref=f1e165]
                  - text: Create a new employee profile
                - generic [ref=f1e166]:
                  - text: Job role
                  - combobox "Job role" [ref=f1e167]:
                    - option "Choose a job role" [selected]
                    - option "Financial Data Analyst (R001)"
                    - option "BI Analyst (R002)"
                    - option "Credit Risk Analyst (R003)"
                    - option "Backend Developer (R004)"
                    - option "Frontend Developer (R005)"
                    - option "QA Automation Engineer (R006)"
                    - option "Compliance Analyst (R007)"
                    - option "AML Analyst (R008)"
                    - option "Operational Risk Analyst (R009)"
                    - option "Product Analyst (R010)"
                    - option "Business Operations Analyst (R011)"
                    - option "Product Manager (R012)"
                - generic [ref=f1e168]:
                  - text: Manager employee ID (optional)
                  - textbox "Manager employee ID (optional)" [ref=f1e169]
                - button "Create account" [ref=f1e170] [cursor=pointer]
          - generic [ref=f1e171]:
            - heading "Propose mapping change" [level=2] [ref=f1e172]
            - paragraph [ref=f1e173]: Published requirements stay in effect until an authorised reviewer approves. Managers can propose changes for assigned team roles.
            - generic [ref=f1e174]:
              - generic [ref=f1e175]:
                - text: Mapping Pixel ID
                - textbox "Mapping Pixel ID" [ref=f1e176]:
                  - /placeholder: PX-R001-S002
              - generic [ref=f1e177]:
                - text: Required proficiency
                - combobox "Required proficiency" [ref=f1e178]:
                  - option "L1" [selected]
                  - option "L2"
                  - option "L3"
                  - option "L4"
                  - option "L5"
              - generic [ref=f1e179]:
                - text: Requirement type
                - combobox "Requirement type" [ref=f1e180]:
                  - option "Mandatory" [selected]
                  - option "Preferred"
                  - option "Optional"
                  - option "Developmental"
              - generic [ref=f1e181]:
                - text: Importance
                - combobox "Importance" [ref=f1e182]:
                  - option "Critical" [selected]
                  - option "High"
                  - option "Medium"
                  - option "Low"
              - generic [ref=f1e183]:
                - text: Reason
                - textbox "Reason" [ref=f1e184]
              - button "Submit for review" [ref=f1e185] [cursor=pointer]
          - generic [ref=f1e186]:
            - heading "Mapping lifecycle" [level=2] [ref=f1e187]
            - generic [ref=f1e188]:
              - generic [ref=f1e189]:
                - text: Lifecycle Pixel ID
                - textbox "Lifecycle Pixel ID" [ref=f1e190]
              - generic [ref=f1e191]:
                - text: Lifecycle action
                - combobox "Lifecycle action" [ref=f1e192]:
                  - option "Archive" [selected]
                  - option "Restore"
              - generic [ref=f1e193]:
                - text: Archive reason category
                - combobox "Archive reason category" [ref=f1e194]:
                  - option "End of life" [selected]
                  - option "Replaced by successor"
                  - option "Regulation change"
                  - option "No demand"
              - generic [ref=f1e195]:
                - text: Lifecycle reason
                - textbox "Lifecycle reason" [ref=f1e196]
              - generic [ref=f1e197]:
                - checkbox "Confirm removal of the role’s last active mapping" [ref=f1e198]
                - text: Confirm removal of the role’s last active mapping
              - button "Apply lifecycle change" [ref=f1e199] [cursor=pointer]
          - generic [ref=f1e200]:
            - heading "Mapping review queue" [level=2] [ref=f1e201]
            - article [ref=f1e202]:
              - heading "PX-R001-S002 · Published" [level=3] [ref=f1e203]
              - paragraph [ref=f1e204]: L3 → L4 · Mandatory → Mandatory · High
              - paragraph [ref=f1e205]: Restore approved reference requirement after UAT
            - article [ref=f1e206]:
              - heading "PX-R001-S002 · Published" [level=3] [ref=f1e207]
              - paragraph [ref=f1e208]: L4 → L3 · Mandatory → Mandatory · High
              - paragraph [ref=f1e209]: UAT manager proposes scope recalibration
  - alert [ref=f1e210]
```

# Test source

```ts
  1  | import {test,expect,type Page} from "@playwright/test";
  2  | import {readFile} from "node:fs/promises";
  3  | async function login(page:Page,email="hr.finedge@rsf.local"){await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
  4  | async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}
  5  | 
  6  | test("TC12 extended: read approved SQL L4 descriptor in the actual mapping tooltip",async({page})=>{await login(page);await page.goto("/org/roles/R001");const row=page.getByText("PX-R001-S001",{exact:true}).locator("..").locator("..").locator("..");const badge=row.locator('[class*="group/prof"]').first();await badge.hover();await expect(badge).toContainText("Advanced");await expect(badge.getByText(/complex|optim|guid/i).first()).toBeVisible();await page.screenshot({path:"../docs/audit-evidence/tc12-sql-descriptor.png",fullPage:true});});
  7  | 
  8  | test("TC15 extended: retired competency remains in employee history",async({page})=>{await login(page,"mgr.finedge@rsf.local");const r=await page.request.post("/api/v1/org/assessments",{headers:await headers(page),data:{employee_id:"E001",skill_id:"S057",assessed_level:3,provenance:"Validated",evidence:"Historical LIBOR evidence retained for archive UAT"}});expect(r.status()).toBe(201);const history=await page.request.get("/api/v1/org/employees/E001/assessments",{headers:await headers(page)});expect((await history.json()).items.some((x:{skill_id:string;retired_for_current_role:boolean})=>x.skill_id==="S057"&&x.retired_for_current_role)).toBeTruthy();await page.goto("/org/preview/E001");await expect(page.getByText("Retired for current role").first()).toBeVisible();});
  9  | 
  10 | test("TC17 extended: browser Pixel/legacy search and active-only CSV download",async({page})=>{await login(page);await page.goto("/org");const search=page.getByLabel("Search Role (Title, ID, Family)");for(const id of ["PX-R001-S001","RS0001"]){await search.fill(id);await expect(page.getByRole("link",{name:/Financial Data Analyst/}).first()).toBeVisible();await expect(page.getByRole("link",{name:/Backend Developer/})).toHaveCount(0);}const r=await page.request.post("/api/v1/frameworks/generate",{headers:await headers(page),data:{job_role:"Financial Data Analyst",canonical_role_id:"OFFICIAL-R001"}});expect(r.ok()).toBeTruthy();const body=await r.json();await page.goto(`/frameworks/${body.framework_pixel_id}`);const download=page.waitForEvent("download");await page.getByRole("button",{name:"Export CSV",exact:true}).click();const file=await download;const text=await readFile((await file.path())!,"utf8");expect(text.split(/\r?\n/)[0].split(",")[0]).toBe("Pixel ID");expect(new Set(text.match(/PX-R001-S\d+/g)).size).toBe(12);expect(text).not.toContain("PX-R001-S057");await test.info().attach("active-framework.csv",{body:text,contentType:"text/csv"});});
  11 | 
  12 | test("TC14: add an R001 employee and preserve self and manager assessment history", async ({ page }, info) => {
  13 |   test.skip(process.env.RSF_EMPLOYEE_UAT !== "1", "Requires the disposable FinEdge organisation-admin fixture.");
  14 |   const email = `employee-uat-${Date.now()}@fixture.invalid`;
  15 |   const password = "UatFixturePassword123!";
  16 |   await login(page, "org-admin.uat@fixture.invalid");
  17 |   await page.goto("/org/manage");
  18 |   const account = page.locator("section").filter({ has: page.getByRole("heading", { name: "Create organisation account" }) });
  19 |   await account.getByLabel("Full name").fill("UAT R001 Employee");
  20 |   await account.getByLabel("Email", { exact: true }).fill(email);
  21 |   await account.getByLabel("Initial password").fill(password);
  22 |   await account.getByLabel("Account role").selectOption("employee");
  23 |   await account.getByLabel("Create a new employee profile").check();
> 24 |   await account.getByLabel("Job role", { exact: true }).selectOption("R001");
     |                                                         ^ Error: locator.selectOption: Test timeout of 60000ms exceeded.
  25 |   await expect(account.getByRole("option", { name: /\(R013\)/ })).toHaveCount(0);
  26 |   await account.getByLabel("Manager employee ID (optional)").fill("M001");
  27 |   const created = page.waitForResponse((response) => response.url().endsWith("/api/v1/org/members") && response.request().method() === "POST");
  28 |   await account.getByRole("button", { name: "Create account" }).click();
  29 |   const response = await created;
  30 |   expect(response.ok()).toBeTruthy();
  31 |   const { employee_id: employeeId } = await response.json();
  32 |   expect(employeeId).toMatch(/^E[A-F0-9]{24}$/);
  33 |   await expect(page.getByRole("status")).toContainText(employeeId);
  34 |   await page.screenshot({ path: info.outputPath("tc14-created-employee.png"), fullPage: true });
  35 | 
  36 |   await page.getByRole("button", { name: "Sign out" }).click();
  37 |   await page.goto("/login");
  38 |   await page.getByLabel("Email address").fill(email);
  39 |   await page.getByLabel("Password", { exact: true }).fill(password);
  40 |   await page.getByRole("button", { name: "Sign in", exact: true }).click();
  41 |   await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  42 |   await page.goto(`/org/gaps/${employeeId}/R001`);
  43 |   await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  44 |   await page.getByLabel("Level (1–5)").selectOption("3");
  45 |   await expect(page.getByLabel("Provenance (required)")).toHaveValue("Self-assessed");
  46 |   await page.getByRole("button", { name: "Submit Assessment" }).click();
  47 |   await expect(page.getByText("Assessment recorded.")).toBeVisible();
  48 | 
  49 |   await page.getByRole("button", { name: "Sign out" }).click();
  50 |   await login(page, "mgr.finedge@rsf.local");
  51 |   await page.goto(`/org/gaps/${employeeId}/R001`);
  52 |   await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  53 |   await page.getByLabel("Level (1–5)").selectOption("4");
  54 |   await page.getByLabel("Provenance (required)").selectOption("Validated");
  55 |   await page.getByRole("button", { name: "Submit Assessment" }).click();
  56 |   await expect(page.getByText("Assessment recorded.")).toBeVisible();
  57 | 
  58 |   const history = await page.request.get(`/api/v1/org/employees/${employeeId}/skills/S001/assessments`, {
  59 |     headers: await headers(page),
  60 |   });
  61 |   expect(history.ok()).toBeTruthy();
  62 |   const { items } = await history.json();
  63 |   expect(items).toHaveLength(2);
  64 |   const self = items.find((item: { provenance: string }) => item.provenance === "Self-assessed");
  65 |   const validated = items.find((item: { provenance: string }) => item.provenance === "Validated");
  66 |   expect(self).toMatchObject({ assessed_level: 3, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  67 |   expect(validated).toMatchObject({ assessed_level: 4, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  68 |   expect(self.assessor_id).not.toEqual(validated.assessor_id);
  69 |   await info.attach("tc14-assessment-history", { body: JSON.stringify(items, null, 2), contentType: "application/json" });
  70 |   const sql = page.getByRole("row").filter({ hasText: "PX-R001-S001" });
  71 |   await sql.getByRole("button", { name: "History", exact: true }).click();
  72 |   await expect(page.getByText("Assessment History (S001)")).toBeVisible();
  73 |   await page.screenshot({ path: info.outputPath("tc14-separate-history.png"), fullPage: true });
  74 | });
  75 | 
```