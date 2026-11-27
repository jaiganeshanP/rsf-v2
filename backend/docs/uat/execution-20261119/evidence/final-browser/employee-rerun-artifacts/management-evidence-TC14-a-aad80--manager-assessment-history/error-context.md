# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: management-evidence.spec.ts >> TC14: add an R001 employee and preserve self and manager assessment history
- Location: e2e/management-evidence.spec.ts:12:1

# Error details

```
Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:13096/login
Call log:
  - navigating to "http://127.0.0.1:13096/login", waiting until "load"

```

# Page snapshot

```yaml
- generic [ref=e3]:
  - generic [ref=e6]:
    - heading "This site can’t be reached" [level=1] [ref=e7]
    - paragraph [ref=e8]:
      - strong [ref=e9]: 127.0.0.1
      - text: refused to connect.
    - generic [ref=e10]:
      - paragraph [ref=e11]: "Try:"
      - list [ref=e12]:
        - listitem [ref=e13]: Checking the connection
        - listitem [ref=e14]:
          - link "Checking the proxy and the firewall" [ref=e15] [cursor=pointer]:
            - /url: "#buttons"
    - generic [ref=e16]: ERR_CONNECTION_REFUSED
  - generic [ref=e17]:
    - button "Reload" [ref=e19] [cursor=pointer]
    - button "Details" [ref=e20] [cursor=pointer]
```

# Test source

```ts
  1   | import {test,expect,type Page} from "@playwright/test";
  2   | import {readFile} from "node:fs/promises";
> 3   | async function login(page:Page,email="hr.finedge@rsf.local"){await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
      |                                                                         ^ Error: page.goto: net::ERR_CONNECTION_REFUSED at http://127.0.0.1:13096/login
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
  73  |   await expect(historyPanel.getByText("· Self-assessed", { exact: true })).toBeVisible();
  74  |   await expect(historyPanel.getByText("· Validated", { exact: true })).toBeVisible();
  75  |   await page.screenshot({ path: info.outputPath("tc14-separate-history.png"), fullPage: true });
  76  | });
  77  | 
  78  | test("TC11: draft withdrawal leaves the published framework unchanged", async ({ page }, info) => {
  79  |   await login(page, "hr.medicore@rsf.local");
  80  |   const existing = await page.request.get("/api/v1/org/mapping-drafts", { headers: await headers(page) });
  81  |   expect(existing.ok()).toBeTruthy();
  82  |   const priorDraft = (await existing.json()).find((item: { pixel_id: string; status: string; reason: string }) =>
  83  |     item.pixel_id === "PX-R020-S001" && item.status === "Draft" && item.reason === "UAT candidate SQL mapping"
  84  |   );
  85  |   if (priorDraft) {
  86  |     const cancelled = await page.request.post(`/api/v1/org/mapping-drafts/${priorDraft.id}/withdraw`, {
  87  |       headers: await headers(page),
  88  |     });
  89  |     expect(cancelled.ok()).toBeTruthy();
  90  |   }
  91  |   await page.goto("/org/manage");
  92  |   const drafts = page.getByRole("region", { name: "Mapping drafts" });
  93  |   await drafts.getByLabel("Draft role ID").fill("R020");
  94  |   await drafts.getByLabel("Draft skill ID").fill("S001");
  95  |   await drafts.getByLabel("Draft reason").fill("UAT candidate SQL mapping");
  96  |   await drafts.getByRole("button", { name: "Save mapping draft" }).click();
  97  |   const draft = drafts.locator("article").filter({ hasText: "PX-R020-S001 · Draft" });
  98  |   await expect(draft).toBeVisible();
  99  |   await page.getByLabel("Lifecycle Pixel ID").fill("PX-R020-S001");
  100 |   await page.getByLabel("Lifecycle reason", { exact: true }).fill("Verify Draft archive is rejected");
  101 |   await page.getByRole("button", { name: "Apply lifecycle change" }).click();
  102 |   await expect(page.getByRole("alert").filter({ hasText: "Draft mappings can only be withdrawn" })).toBeVisible();
  103 |   await page.screenshot({ path: info.outputPath("tc11-draft-archive-denied.png"), fullPage: true });
```