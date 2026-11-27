# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: management-evidence.spec.ts >> TC11: draft withdrawal leaves the published framework unchanged
- Location: e2e/management-evidence.spec.ts:78:1

# Error details

```
Error: expect(locator).toContainText(expected) failed

Locator: getByRole('alert')
Expected substring: "Draft mappings can only be withdrawn"
Error: strict mode violation: getByRole('alert') resolved to 2 elements:
    1) <p role="alert" class="text-red-600">Draft mappings can only be withdrawn</p> aka getByText('Draft mappings can only be')
    2) <div role="alert" aria-live="assertive" id="__next-route-announcer__"></div> aka locator('[id="__next-route-announcer__"]')

Call log:
  - Expect "toContainText" getByRole('alert') with timeout 15000ms
  - waiting for getByRole('alert')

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
        - paragraph [ref=f1e92]: MediCore HR Admin (Demo)
        - paragraph [ref=f1e93]: hr admin workspace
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
            - generic "MediCore HR Admin (Demo)" [ref=f1e128]:
              - generic [aria-hidden] [ref=f1e129]: MH
              - button "Sign out" [ref=f1e131] [cursor=pointer]
      - main [ref=f1e135]:
        - generic [ref=f1e136]:
          - heading "Organisation setup & reviews" [level=1] [ref=f1e137]
          - paragraph [ref=f1e138]: "Company: C002"
          - alert [ref=f1e139]: Draft mappings can only be withdrawn
          - generic [ref=f1e140]:
            - heading "Propose mapping change" [level=2] [ref=f1e141]
            - paragraph [ref=f1e142]: Published requirements stay in effect until an authorised reviewer approves. Managers can propose changes for assigned team roles.
            - generic [ref=f1e143]:
              - generic [ref=f1e144]:
                - text: Mapping Pixel ID
                - textbox "Mapping Pixel ID" [ref=f1e145]:
                  - /placeholder: PX-R001-S002
              - generic [ref=f1e146]:
                - text: Required proficiency
                - combobox "Required proficiency" [ref=f1e147]:
                  - option "L1" [selected]
                  - option "L2"
                  - option "L3"
                  - option "L4"
                  - option "L5"
              - generic [ref=f1e148]:
                - text: Requirement type
                - combobox "Requirement type" [ref=f1e149]:
                  - option "Mandatory" [selected]
                  - option "Preferred"
                  - option "Optional"
                  - option "Developmental"
              - generic [ref=f1e150]:
                - text: Importance
                - combobox "Importance" [ref=f1e151]:
                  - option "Critical" [selected]
                  - option "High"
                  - option "Medium"
                  - option "Low"
              - generic [ref=f1e152]:
                - text: Reason
                - textbox "Reason" [ref=f1e153]
              - button "Submit for review" [ref=f1e154] [cursor=pointer]
          - region "Mapping drafts" [ref=f1e155]:
            - heading "Mapping drafts" [level=2] [ref=f1e156]
            - paragraph [ref=f1e157]: Drafts stay out of the published framework. Withdraw a draft to close it and retain its history.
            - generic [ref=f1e158]:
              - generic [ref=f1e159]:
                - text: Draft role ID
                - textbox "Draft role ID" [ref=f1e160]:
                  - /placeholder: R020
              - generic [ref=f1e161]:
                - text: Draft skill ID
                - textbox "Draft skill ID" [ref=f1e162]:
                  - /placeholder: S001
              - generic [ref=f1e163]:
                - text: Draft proficiency
                - combobox "Draft proficiency" [ref=f1e164]:
                  - option "L1" [selected]
                  - option "L2"
                  - option "L3"
                  - option "L4"
                  - option "L5"
              - generic [ref=f1e165]:
                - text: Draft requirement type
                - combobox "Draft requirement type" [ref=f1e166]:
                  - option "Mandatory" [selected]
                  - option "Preferred"
                  - option "Optional"
                  - option "Developmental"
              - generic [ref=f1e167]:
                - text: Draft importance
                - combobox "Draft importance" [ref=f1e168]:
                  - option "Critical" [selected]
                  - option "High"
                  - option "Medium"
                  - option "Low"
              - generic [ref=f1e169]:
                - text: Draft reason
                - textbox "Draft reason" [ref=f1e170]
              - button "Save mapping draft" [ref=f1e171] [cursor=pointer]
            - article [ref=f1e172]:
              - heading "PX-R020-S001 · Draft" [level=3] [ref=f1e173]
              - paragraph [ref=f1e174]: L1 · UAT candidate SQL mapping
              - button "Withdraw draft" [ref=f1e176] [cursor=pointer]
          - generic [ref=f1e177]:
            - heading "Mapping lifecycle" [level=2] [ref=f1e178]
            - generic [ref=f1e179]:
              - generic [ref=f1e180]:
                - text: Lifecycle Pixel ID
                - textbox "Lifecycle Pixel ID" [ref=f1e181]: PX-R020-S001
              - generic [ref=f1e182]:
                - text: Lifecycle action
                - combobox "Lifecycle action" [ref=f1e183]:
                  - option "Archive" [selected]
                  - option "Restore"
              - generic [ref=f1e184]:
                - text: Archive reason category
                - combobox "Archive reason category" [ref=f1e185]:
                  - option "End of life" [selected]
                  - option "Replaced by successor"
                  - option "Regulation change"
                  - option "No demand"
              - generic [ref=f1e186]:
                - text: Lifecycle reason
                - textbox "Lifecycle reason" [ref=f1e187]: Verify Draft archive is rejected
              - generic [ref=f1e188]:
                - checkbox "Confirm removal of the role’s last active mapping" [ref=f1e189]
                - text: Confirm removal of the role’s last active mapping
              - button "Apply lifecycle change" [active] [ref=f1e190] [cursor=pointer]
          - generic [ref=f1e191]:
            - heading "Mapping review queue" [level=2] [ref=f1e192]
            - paragraph [ref=f1e193]: No mapping proposals.
  - alert [ref=f1e194]
```

# Test source

```ts
  1   | import {test,expect,type Page} from "@playwright/test";
  2   | import {readFile} from "node:fs/promises";
  3   | async function login(page:Page,email="hr.finedge@rsf.local"){await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
  4   | async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}
  5   | 
  6   | test("TC12 extended: read approved SQL L4 descriptor in the actual mapping tooltip",async({page})=>{await login(page);await page.goto("/org/roles/R001");const row=page.getByText("PX-R001-S001",{exact:true}).locator("..").locator("..").locator("..");const badge=row.locator('[class*="group/prof"]').first();await badge.hover();await expect(badge).toContainText("Advanced");await expect(badge.getByText(/complex|optim|guid/i).first()).toBeVisible();await page.screenshot({path:"../docs/audit-evidence/tc12-sql-descriptor.png",fullPage:true});});
  7   | 
  8   | test("TC15 extended: retired competency remains in employee history",async({page})=>{await login(page,"mgr.finedge@rsf.local");const r=await page.request.post("/api/v1/org/assessments",{headers:await headers(page),data:{employee_id:"E001",skill_id:"S057",assessed_level:3,provenance:"Validated",evidence:"Historical LIBOR evidence retained for archive UAT"}});expect(r.status()).toBe(201);const history=await page.request.get("/api/v1/org/employees/E001/assessments",{headers:await headers(page)});expect((await history.json()).items.some((x:{skill_id:string;retired_for_current_role:boolean})=>x.skill_id==="S057"&&x.retired_for_current_role)).toBeTruthy();await page.goto("/org/preview/E001");await expect(page.getByText("Retired for current role").first()).toBeVisible();});
  9   | 
  10  | test("TC17 extended: browser Pixel/legacy search and active-only CSV download",async({page})=>{await login(page);await page.goto("/org");const search=page.getByLabel("Search Role (Title, ID, Family)");for(const id of ["PX-R001-S001","RS0001"]){await search.fill(id);await expect(page.getByRole("link",{name:/Financial Data Analyst/}).first()).toBeVisible();await expect(page.getByRole("link",{name:/Backend Developer/})).toHaveCount(0);}const r=await page.request.post("/api/v1/frameworks/generate",{headers:await headers(page),data:{job_role:"Financial Data Analyst",canonical_role_id:"OFFICIAL-R001"}});expect(r.ok()).toBeTruthy();const body=await r.json();await page.goto(`/frameworks/${body.framework_pixel_id}`);const download=page.waitForEvent("download");await page.getByRole("button",{name:"Export CSV",exact:true}).click();const file=await download;const text=await readFile((await file.path())!,"utf8");expect(text.split(/\r?\n/)[0].split(",")[0]).toBe("Pixel ID");expect(new Set(text.match(/PX-R001-S\d+/g)).size).toBe(12);expect(text).not.toContain("PX-R001-S057");await test.info().attach("active-framework.csv",{body:text,contentType:"text/csv"});});
  11  | 
  12  | test("TC14: add an R001 employee and preserve self and manager assessment history", async ({ page }, info) => {
  13  |   test.skip(process.env.RSF_EMPLOYEE_UAT !== "1", "Requires the disposable FinEdge organisation-admin fixture.");
  14  |   const email = `employee-uat-${Date.now()}@fixture.invalid`;
  15  |   const password = "UatFixturePassword123!";
  16  |   await login(page, "org-admin.uat@fixture.invalid");
  17  |   await page.goto("/org/manage");
  18  |   const account = page.locator("section").filter({ has: page.getByRole("heading", { name: "Create organisation account" }) });
  19  |   await account.getByLabel("Full name").fill("UAT R001 Employee");
  20  |   await account.getByLabel("Email", { exact: true }).fill(email);
  21  |   await account.getByLabel("Initial password").fill(password);
  22  |   await account.getByLabel("Account role").selectOption("employee");
  23  |   await account.getByLabel("Create a new employee profile").check();
  24  |   await account.getByRole("combobox", { name: "Job role", exact: true }).selectOption("R001");
  25  |   await expect(account.getByRole("option", { name: /\(R013\)/ })).toHaveCount(0);
  26  |   await account.getByLabel("Manager employee ID (optional)").fill("M001");
  27  |   const created = page.waitForResponse((response) => response.url().endsWith("/api/v1/org/members") && response.request().method() === "POST");
  28  |   await account.getByRole("button", { name: "Create account" }).click();
  29  |   const response = await created;
  30  |   expect(response.ok()).toBeTruthy();
  31  |   const { employee_id: employeeId } = await response.json();
  32  |   expect(employeeId).toMatch(/^E[A-F0-9]{24}$/);
  33  |   await expect(page.getByRole("status")).toContainText(employeeId);
  34  |   await page.screenshot({ path: info.outputPath("tc14-created-employee.png"), fullPage: true });
  35  | 
  36  |   await page.getByRole("button", { name: "Sign out" }).click();
  37  |   await page.goto("/login");
  38  |   await page.getByLabel("Email address").fill(email);
  39  |   await page.getByLabel("Password", { exact: true }).fill(password);
  40  |   await page.getByRole("button", { name: "Sign in", exact: true }).click();
  41  |   await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  42  |   await page.goto(`/org/gaps/${employeeId}/R001`);
  43  |   await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  44  |   await page.getByLabel("Level (1–5)").selectOption("3");
  45  |   await expect(page.getByLabel("Provenance (required)")).toHaveValue("Self-assessed");
  46  |   await page.getByRole("button", { name: "Submit Assessment" }).click();
  47  |   await expect(page.getByText("Assessment recorded.")).toBeVisible();
  48  | 
  49  |   await page.getByRole("button", { name: "Sign out" }).click();
  50  |   await login(page, "mgr.finedge@rsf.local");
  51  |   await page.goto(`/org/gaps/${employeeId}/R001`);
  52  |   await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  53  |   await page.getByLabel("Level (1–5)").selectOption("4");
  54  |   await page.getByLabel("Provenance (required)").selectOption("Validated");
  55  |   await page.getByRole("button", { name: "Submit Assessment" }).click();
  56  |   await expect(page.getByText("Assessment recorded.")).toBeVisible();
  57  | 
  58  |   const history = await page.request.get(`/api/v1/org/employees/${employeeId}/skills/S001/assessments`, {
  59  |     headers: await headers(page),
  60  |   });
  61  |   expect(history.ok()).toBeTruthy();
  62  |   const { items } = await history.json();
  63  |   expect(items).toHaveLength(2);
  64  |   const self = items.find((item: { provenance: string }) => item.provenance === "Self-assessed");
  65  |   const validated = items.find((item: { provenance: string }) => item.provenance === "Validated");
  66  |   expect(self).toMatchObject({ assessed_level: 3, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  67  |   expect(validated).toMatchObject({ assessed_level: 4, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  68  |   expect(self.assessor_id).not.toEqual(validated.assessor_id);
  69  |   await info.attach("tc14-assessment-history", { body: JSON.stringify(items, null, 2), contentType: "application/json" });
  70  |   const sql = page.getByRole("row").filter({ hasText: "PX-R001-S001" });
  71  |   await sql.getByRole("button", { name: "History", exact: true }).click();
  72  |   const historyPanel = page.locator("section").filter({ has: page.getByRole("heading", { name: "Assessment History (S001)" }) });
  73  |   await expect(historyPanel.getByText("Self-assessed", { exact: false })).toBeVisible();
  74  |   await expect(historyPanel.getByText("Validated", { exact: false })).toBeVisible();
  75  |   await page.screenshot({ path: info.outputPath("tc14-separate-history.png"), fullPage: true });
  76  | });
  77  | 
  78  | test("TC11: draft withdrawal leaves the published framework unchanged", async ({ page }, info) => {
  79  |   await login(page, "hr.medicore@rsf.local");
  80  |   await page.goto("/org/manage");
  81  |   const drafts = page.getByRole("region", { name: "Mapping drafts" });
  82  |   await drafts.getByLabel("Draft role ID").fill("R020");
  83  |   await drafts.getByLabel("Draft skill ID").fill("S001");
  84  |   await drafts.getByLabel("Draft reason").fill("UAT candidate SQL mapping");
  85  |   await drafts.getByRole("button", { name: "Save mapping draft" }).click();
  86  |   const draft = drafts.locator("article").filter({ hasText: "PX-R020-S001 · Draft" });
  87  |   await expect(draft).toBeVisible();
  88  |   await page.getByLabel("Lifecycle Pixel ID").fill("PX-R020-S001");
  89  |   await page.getByLabel("Lifecycle reason", { exact: true }).fill("Verify Draft archive is rejected");
  90  |   await page.getByRole("button", { name: "Apply lifecycle change" }).click();
> 91  |   await expect(page.getByRole("alert")).toContainText("Draft mappings can only be withdrawn");
      |                                         ^ Error: expect(locator).toContainText(expected) failed
  92  |   await page.screenshot({ path: info.outputPath("tc11-draft-archive-denied.png"), fullPage: true });
  93  | 
  94  |   const foreign = await page.context().browser()!.newPage();
  95  |   try {
  96  |     await login(foreign, "hr.finedge@rsf.local");
  97  |     const response = await foreign.request.get("/api/v1/org/mapping-drafts", { headers: await headers(foreign) });
  98  |     expect(response.ok()).toBeTruthy();
  99  |     expect(await response.json()).toEqual([]);
  100 |   } finally {
  101 |     await foreign.close();
  102 |   }
  103 |   await draft.getByRole("button", { name: "Withdraw draft" }).click();
  104 |   await expect(drafts.getByRole("heading", { name: "PX-R020-S001 · Withdrawn" })).toBeVisible();
  105 |   await expect(drafts.getByRole("button", { name: "Withdraw draft" })).toHaveCount(0);
  106 |   const published = await page.request.get("/api/v1/org/role-skill-mappings/PX-R020-S001", { headers: await headers(page) });
  107 |   expect(published.status()).toBe(404);
  108 |   await page.screenshot({ path: info.outputPath("tc11-withdrawn-history.png"), fullPage: true });
  109 | });
  110 | 
```