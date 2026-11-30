import {test,expect,type Page} from "@playwright/test";
import {readFile} from "node:fs/promises";
async function login(page:Page,email="hr.finedge@rsf.local"){await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}

test("TC12 extended: read approved SQL L4 descriptor in the actual mapping tooltip",async({page})=>{await login(page);await page.goto("/org/roles/R001");const row=page.getByText("PX-R001-S001",{exact:true}).locator("..").locator("..").locator("..");const badge=row.locator('[class*="group/prof"]').first();await badge.hover();await expect(badge).toContainText("Advanced");await expect(badge.getByText(/complex|optim|guid/i).first()).toBeVisible();await page.screenshot({path:"../backend/docs/audit-evidence/tc12-sql-descriptor.png",fullPage:true});});

test("TC15 extended: retired competency remains in employee history",async({page})=>{await login(page,"mgr.finedge@rsf.local");const r=await page.request.post("/api/v1/org/assessments",{headers:await headers(page),data:{employee_id:"E001",skill_id:"S057",assessed_level:3,provenance:"Validated",evidence:"Historical LIBOR evidence retained for archive UAT"}});expect(r.status()).toBe(201);const history=await page.request.get("/api/v1/org/employees/E001/assessments",{headers:await headers(page)});expect((await history.json()).items.some((x:{skill_id:string;retired_for_current_role:boolean})=>x.skill_id==="S057"&&x.retired_for_current_role)).toBeTruthy();await page.goto("/org/preview/E001");await expect(page.getByText("Retired for current role").first()).toBeVisible();});

test("TC17 extended: browser Pixel/legacy search and active-only CSV download",async({page})=>{await login(page);await page.goto("/org");const search=page.getByLabel("Search Role (Title, ID, Family)");for(const id of ["PX-R001-S001","RS0001"]){await search.fill(id);await expect(page.getByRole("link",{name:/Financial Data Analyst/}).first()).toBeVisible();await expect(page.getByRole("link",{name:/Backend Developer/})).toHaveCount(0);}const r=await page.request.post("/api/v1/frameworks/generate",{headers:await headers(page),data:{job_role:"Financial Data Analyst",canonical_role_id:"OFFICIAL-R001"}});expect(r.ok()).toBeTruthy();const body=await r.json();await page.goto(`/frameworks/${body.framework_pixel_id}`);const download=page.waitForEvent("download");await page.getByRole("button",{name:"Export CSV",exact:true}).click();const file=await download;const text=await readFile((await file.path())!,"utf8");expect(text.split(/\r?\n/)[0].split(",")[0]).toBe("Pixel ID");expect(new Set(text.match(/PX-R001-S\d+/g)).size).toBe(12);expect(text).not.toContain("PX-R001-S057");await test.info().attach("active-framework.csv",{body:text,contentType:"text/csv"});});

test("TC14: add an R001 employee and preserve self and manager assessment history", async ({ page }, info) => {
  test.skip(process.env.RSF_EMPLOYEE_UAT !== "1", "Requires the disposable FinEdge organisation-admin fixture.");
  const email = `employee-uat-${Date.now()}@fixture.invalid`;
  const password = "UatFixturePassword123!";
  await login(page, "org-admin.uat@fixture.invalid");
  await page.goto("/org/manage");
  const account = page.locator("section").filter({ has: page.getByRole("heading", { name: "Create organisation account" }) });
  await account.getByLabel("Full name").fill("UAT R001 Employee");
  await account.getByLabel("Email", { exact: true }).fill(email);
  await account.getByLabel("Initial password").fill(password);
  await account.getByLabel("Account role").selectOption("employee");
  await account.getByLabel("Create a new employee profile").check();
  await account.getByRole("combobox", { name: "Job role", exact: true }).selectOption("R001");
  await expect(account.getByRole("option", { name: /\(R013\)/ })).toHaveCount(0);
  await account.getByLabel("Manager employee ID (optional)").fill("M001");
  const created = page.waitForResponse((response) => response.url().endsWith("/api/v1/org/members") && response.request().method() === "POST");
  await account.getByRole("button", { name: "Create account" }).click();
  const response = await created;
  expect(response.ok()).toBeTruthy();
  const { employee_id: employeeId } = await response.json();
  expect(employeeId).toMatch(/^E[A-F0-9]{24}$/);
  await expect(page.getByRole("status")).toContainText(employeeId);
  await page.screenshot({ path: info.outputPath("tc14-created-employee.png"), fullPage: true });

  await page.getByRole("button", { name: "Sign out" }).click();
  await page.goto("/login");
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
  await page.goto(`/org/gaps/${employeeId}/R001`);
  await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  await page.getByLabel("Level (1–5)").selectOption("3");
  await expect(page.getByLabel("Provenance (required)")).toHaveValue("Self-assessed");
  await page.getByRole("button", { name: "Submit Assessment" }).click();
  await expect(page.getByText("Assessment recorded.")).toBeVisible();

  await page.getByRole("button", { name: "Sign out" }).click();
  await login(page, "mgr.finedge@rsf.local");
  await page.goto(`/org/gaps/${employeeId}/R001`);
  await page.getByLabel("Skill", { exact: true }).selectOption("S001");
  await page.getByLabel("Level (1–5)").selectOption("4");
  await page.getByLabel("Provenance (required)").selectOption("Validated");
  await page.getByRole("button", { name: "Submit Assessment" }).click();
  await expect(page.getByText("Assessment recorded.")).toBeVisible();

  const history = await page.request.get(`/api/v1/org/employees/${employeeId}/skills/S001/assessments`, {
    headers: await headers(page),
  });
  expect(history.ok()).toBeTruthy();
  const { items } = await history.json();
  expect(items).toHaveLength(2);
  const self = items.find((item: { provenance: string }) => item.provenance === "Self-assessed");
  const validated = items.find((item: { provenance: string }) => item.provenance === "Validated");
  expect(self).toMatchObject({ assessed_level: 3, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  expect(validated).toMatchObject({ assessed_level: 4, assessor_id: expect.any(String), recorded_at: expect.any(String) });
  expect(self.assessor_id).not.toEqual(validated.assessor_id);
  await info.attach("tc14-assessment-history", { body: JSON.stringify(items, null, 2), contentType: "application/json" });
  const sql = page.getByRole("row").filter({ hasText: "PX-R001-S001" });
  await sql.getByRole("button", { name: "History", exact: true }).click();
  const historyPanel = page.locator("section").filter({ has: page.getByRole("heading", { name: "Assessment History (S001)" }) });
  await expect(historyPanel.getByText("· Self-assessed", { exact: true })).toBeVisible();
  await expect(historyPanel.getByText("· Validated", { exact: true })).toBeVisible();
  await page.screenshot({ path: info.outputPath("tc14-separate-history.png"), fullPage: true });
});

test("TC11: draft withdrawal leaves the published framework unchanged", async ({ page }, info) => {
  await login(page, "hr.medicore@rsf.local");
  const existing = await page.request.get("/api/v1/org/mapping-drafts", { headers: await headers(page) });
  expect(existing.ok()).toBeTruthy();
  const priorDraft = (await existing.json()).find((item: { pixel_id: string; status: string; reason: string }) =>
    item.pixel_id === "PX-R020-S001" && item.status === "Draft" && item.reason === "UAT candidate SQL mapping"
  );
  if (priorDraft) {
    const cancelled = await page.request.post(`/api/v1/org/mapping-drafts/${priorDraft.id}/withdraw`, {
      headers: await headers(page),
    });
    expect(cancelled.ok()).toBeTruthy();
  }
  await page.goto("/org/manage");
  const drafts = page.getByRole("region", { name: "Mapping drafts" });
  await drafts.getByLabel("Draft role ID").fill("R020");
  await drafts.getByLabel("Draft skill ID").fill("S001");
  await drafts.getByLabel("Draft reason").fill("UAT candidate SQL mapping");
  await drafts.getByRole("button", { name: "Save mapping draft" }).click();
  const draft = drafts.locator("article").filter({ hasText: "PX-R020-S001 · Draft" });
  await expect(draft).toBeVisible();
  await page.getByLabel("Lifecycle Pixel ID").fill("PX-R020-S001");
  await page.getByLabel("Lifecycle reason", { exact: true }).fill("Verify Draft archive is rejected");
  await page.getByRole("button", { name: "Apply lifecycle change" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Draft mappings can only be withdrawn" })).toBeVisible();
  await page.screenshot({ path: info.outputPath("tc11-draft-archive-denied.png"), fullPage: true });

  const foreign = await page.context().browser()!.newPage();
  try {
    await login(foreign, "hr.finedge@rsf.local");
    const response = await foreign.request.get("/api/v1/org/mapping-drafts", { headers: await headers(foreign) });
    expect(response.ok()).toBeTruthy();
    const foreignDrafts = await response.json();
    expect(foreignDrafts.some((d: { pixel_id: string }) => d.pixel_id === "PX-R020-S001")).toBeFalsy();
  } finally {
    await foreign.close();
  }
  await draft.getByRole("button", { name: "Withdraw draft" }).click();
  await expect(drafts.getByRole("heading", { name: "PX-R020-S001 · Withdrawn" }).first()).toBeVisible();
  await expect(drafts.getByRole("button", { name: "Withdraw draft" })).toHaveCount(0);
  const published = await page.request.get("/api/v1/org/role-skill-mappings/PX-R020-S001", { headers: await headers(page) });
  expect(published.status()).toBe(404);
  await page.screenshot({ path: info.outputPath("tc11-withdrawn-history.png"), fullPage: true });
});
