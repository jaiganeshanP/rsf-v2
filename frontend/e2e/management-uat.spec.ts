import {test,expect,type Page} from "@playwright/test";

test.describe.configure({timeout:120_000});
test.beforeEach(async({page})=>{page.on("pageerror",error=>console.log("BROWSER ERROR",error.message));});

async function login(page:Page,email="hr.finedge@rsf.local") {await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}
async function get(page:Page,path:string){return page.request.get(`/api/v1${path}`,{headers:await headers(page)});}
async function post(page:Page,path:string,data:unknown){return page.request.post(`/api/v1${path}`,{headers:await headers(page),data});}
type Role={role_id:string; archived_count:number; categories:{skills:{pixel_id:string;required_level:number;skill_name:string}[]}[]};
function mappings(role:Role){return role.categories.flatMap(c=>c.skills);}

test("TC01/TC16: official seed reconciliation and actual active-only counts",async({page})=>{await login(page,"platform@rsf.local");await page.goto("/admin");const response=await get(page,"/admin/reconciliation");expect(response.ok()).toBeTruthy();const data=await response.json();await test.info().attach("reconciliation",{body:JSON.stringify(data,null,2),contentType:"application/json"});expect(data).toMatchObject({companies:3,departments:12,roles:36,skills_total:65,skills_active:60,skills_archived_all_roles:5,mappings_total:278,mappings_active:268,mappings_archived:10,duplicate_pixel_ids:0,archived_leaking_into_active_view:0});expect(data.trend_breakdown_active).toEqual({Current:217,Emerging:32,Declining:19});expect((await get(page,"/org/roles")).ok()).toBeTruthy();await page.screenshot({path:"../backend/docs/audit-evidence/tc01-admin.png",fullPage:true});});

test("TC02/TC03/TC04: FinEdge roles, departments, canonical search and cross-tenant denial",async({page})=>{await login(page);await expect(page).toHaveURL(/\/org$/);const roles=await (await get(page,"/org/roles")).json();expect(roles).toHaveLength(12);expect(roles.every((r:{company_id:string})=>r.company_id==="C001")).toBeTruthy();const realDepts=await (await get(page,"/org/departments")).json();expect(realDepts).toHaveLength(4);const backend=await (await get(page,"/org/roles?q=Backend%20Developer")).json();expect(backend.map((r:{role_id:string})=>r.role_id)).toEqual(["R004"]);const bi=await (await get(page,"/org/roles?q=BI")).json();expect(bi.some((r:{role_id:string})=>r.role_id==="R002")).toBeTruthy();await page.goto("/org/roles/R013");await expect(page.getByText(/Access denied|different organisation|not found/i).first()).toBeVisible();await expect(page.getByRole("heading",{name:"Clinical Data Analyst",exact:true})).toHaveCount(0);
await page.goto("/org");await page.getByLabel("Department",{exact:true}).selectOption("D001");await expect(page.getByRole("link",{name:/Financial Data Analyst/}).first()).toBeVisible();await expect(page.getByRole("link",{name:/Backend Developer/})).toHaveCount(0);});

test("TC06: manual skill duplicate review and preview-confirm-rollback upload",async({page})=>{await login(page);await page.goto("/skills");await page.getByRole("button",{name:"Create company skill"}).click();const editor=page.getByRole("region",{name:"Skill editor"});await editor.getByLabel("name",{exact:true}).fill("SQL Querying");await editor.getByLabel("definition",{exact:true}).fill("Retrieve structured data using SQL queries");await expect(editor.getByText("Confirmed existing skill",{exact:false}).first()).toBeVisible();await expect(editor.getByRole("button",{name:"Save skill",exact:true})).toBeDisabled();await expect(editor.getByText("SQL",{exact:false}).first()).toBeVisible();await editor.getByRole("button",{name:"Cancel",exact:true}).click();const unique=`UAT Internal ${Date.now()}`;await page.getByLabel("Import skills",{exact:true}).setInputFiles({name:"skills.csv",mimeType:"text/csv",buffer:Buffer.from(`name,definition,category\npython,Python programming,Technical\nJAVA,Java programming,Technical\nPython 2,Legacy Python,Technical\n${unique},Internal UAT competency,Functional\n`)});const preview=page.getByRole("region",{name:"Skill import preview"});await expect(preview).toContainText("3 duplicates");expect((await (await get(page,`/skills?q=${encodeURIComponent(unique)}&include_archived=true`)).json()).total).toBe(0);await preview.getByRole("button",{name:"Confirm import"}).click();await expect(page.getByRole("status")).toContainText("1 skills imported");await page.getByLabel("Search skills").fill(unique);await page.getByLabel("Include Archived").check();await expect(page.locator("tbody tr")).toHaveCount(1);await expect(page.locator("tbody tr")).toContainText(/CS[a-f0-9]+/);await page.getByRole("button",{name:"Roll back last import"}).click();await expect(page.getByRole("status")).toContainText("rolled back");await expect(page.getByText("No skills found.",{exact:true})).toBeVisible();});

test("TC07/TC12/TC17: R001 active framework, approved L1-L5 definitions and crosswalk",async({page})=>{await login(page);await page.goto("/org/roles/R001");await expect(page.getByRole("heading",{name:"Financial Data Analyst",exact:true})).toBeVisible();const role:Role=await (await get(page,"/org/roles/R001")).json();expect(mappings(role)).toHaveLength(12);expect(role.archived_count).toBe(1);expect(mappings(role).find(s=>s.pixel_id==="PX-R001-S001")?.required_level).toBe(4);await expect(page.getByText("LIBOR Rate Reporting",{exact:true})).toHaveCount(0);await expect(page.getByRole("button",{name:/1 archived/})).toBeVisible();const pixel=await (await get(page,"/org/role-skill-mappings/PX-R001-S001")).json();const legacy=await (await get(page,"/org/role-skill-mappings/RS0001")).json();expect(pixel.pixel_id).toBe(legacy.pixel_id);expect((await (await get(page,"/org/roles?q=RS0001")).json())[0].role_id).toBe("R001");const levels=await (await get(page,"/skills/S001/competencies")).json();expect(levels).toHaveLength(5);await test.info().attach("SQL-levels",{body:JSON.stringify(levels,null,2),contentType:"application/json"});});

test("TC08: authorised CloudNova R031 archived panel and stable original records",async({page})=>{await login(page,"hr.cloudnova@rsf.local");await page.goto("/org/roles/R031");const role:Role=await (await get(page,"/org/roles/R031")).json();expect(mappings(role)).toHaveLength(10);await page.getByRole("button",{name:/2 archived/}).click();await expect(page.getByText(/Python 2 \(PX-R031-S053\)/)).toBeVisible();await expect(page.getByText(/Hadoop MapReduce \(PX-R031-S055\)/)).toBeVisible();await expect(page.getByText(/2026-10-31/).first()).toBeVisible();await page.getByRole("button",{name:/Hide archived/}).click();await expect(page.getByText(/Python 2 \(PX-R031-S053\)/)).toHaveCount(0);});

test("TC09/TC10: archive with reason, restore, review flag and immutable Pixel ID after rename",async({page})=>{await login(page,"hr.cloudnova@rsf.local");await page.goto("/org/manage");await page.getByLabel("Lifecycle Pixel ID").fill("PX-R026-S049");await page.getByRole("button",{name:"Apply lifecycle change"}).click();expect(await page.getByLabel("Lifecycle reason",{exact:true}).evaluate((e:HTMLInputElement)=>e.validity.valueMissing)).toBeTruthy();await page.getByLabel("Lifecycle reason",{exact:true}).fill("UAT controlled archive of deprecated jQuery");await page.getByRole("button",{name:"Apply lifecycle change"}).click();await expect(page.getByRole("status")).toContainText("Saved successfully");let role:Role=await (await get(page,"/org/roles/R026")).json();expect(mappings(role)).toHaveLength(7);expect(role.archived_count).toBe(2);await page.getByLabel("Lifecycle Pixel ID").fill("PX-R026-S049");await page.getByRole("combobox",{name:"Lifecycle action",exact:true}).selectOption("restore");await page.getByLabel("Lifecycle reason",{exact:true}).fill("UAT restore original requirement");await page.getByRole("button",{name:"Apply lifecycle change"}).click();await expect.poll(async()=> (await (await get(page,"/org/role-skill-mappings/PX-R026-S049")).json()).lifecycle_status).toBe("Active");const restored=await (await get(page,"/org/role-skill-mappings/PX-R026-S049")).json();expect(restored.requirement_type).toBe("Optional");expect(restored.review_flag).toBeTruthy();const beforeRole=await (await get(page,"/org/roles/R026")).json();const rename=await page.request.put("/api/v1/org/roles/R026",{headers:await headers(page),data:{job_title:"Frontend Developer UAT rename",reason:"Verify immutable Pixel ID"}});expect(rename.ok()).toBeTruthy();expect((await (await get(page,"/org/role-skill-mappings/PX-R026-S049")).json()).pixel_id).toBe("PX-R026-S049");await page.request.put("/api/v1/org/roles/R026",{headers:await headers(page),data:{job_title:beforeRole.job_title,reason:"Restore original UAT role title"}});});

test("TC13: manager proposals retain maker-checker governance across repeated approved changes",async({page})=>{
 const mappingPath="/org/role-skill-mappings/PX-R001-S002";
 const proposalPath="/org/mappings/PX-R001-S002/proposals";
 const mapping=async()=> (await (await get(page,mappingPath)).json()).required_level;
 await login(page,"mgr.finedge@rsf.local");
 const first=await (await post(page,proposalPath,{required_level:3,requirement_type:"Mandatory",importance:"High",reason:"UAT manager proposes scope recalibration"})).json();
 expect(await mapping()).toBe(4);
 const managerSelfApproval=await post(page,`/org/mapping-proposals/${first.id}/review`,{approve:true,reason:"Manager must not self-approve"});
 expect(managerSelfApproval.status()).toBe(403); expect(await mapping()).toBe(4);
 await page.getByRole("button",{name:"Sign out"}).click(); await login(page);
 expect((await post(page,`/org/mapping-proposals/${first.id}/review`,{approve:true,reason:"HR verifies proposed requirement against role scope"})).ok()).toBeTruthy();
 await expect.poll(mapping).toBe(3);
 await page.getByRole("button",{name:"Sign out"}).click(); await login(page,"mgr.finedge@rsf.local");
 const restore=await (await post(page,proposalPath,{required_level:4,requirement_type:"Mandatory",importance:"High",reason:"Restore approved reference requirement after UAT"})).json();
 expect(await mapping()).toBe(3);
 await page.getByRole("button",{name:"Sign out"}).click(); await login(page);
 expect((await post(page,`/org/mapping-proposals/${restore.id}/review`,{approve:true,reason:"Restore official workbook requirement"})).ok()).toBeTruthy();
 await expect.poll(mapping).toBe(4);
 const proposals=await (await get(page,"/org/mapping-proposals")).json();
 expect(proposals.filter((p:{id:string;status:string})=>[first.id,restore.id].includes(p.id)&&p.status==="Published")).toHaveLength(2);
});

test("Management regression: canonical CHRO, CA and unknown role browser search",async({page})=>{await login(page);await page.goto("/");const region=page.getByRole("region",{name:"Expanded keyword search matches"});await page.getByLabel("Job Role",{exact:true}).fill("CHRO");await expect(region.getByText(/Chief Human Resources Officer/).first()).toBeVisible();await expect(region.getByText("Video Editor",{exact:true})).toHaveCount(0);await page.getByLabel("Job Role",{exact:true}).fill("CA");await expect(region.getByText(/Chartered Accountant/).first()).toBeVisible();await page.getByLabel("Job Role",{exact:true}).fill("unlisted_specialist");await expect(region.getByText(/Generate a draft for/)).toBeVisible();await region.getByRole("button",{name:"Generate AI Draft",exact:true}).click();await expect(page.locator("body")).toContainText(/unlisted_specialist|Generating draft|Needs Review|AI-assisted/i);});

test("Management regression: independent company signup and department hierarchy",async({page})=>{await page.goto("/signup",{waitUntil:"networkidle"});await page.getByLabel("Register a new organisation").check();await page.getByLabel("Organisation name",{exact:true}).fill(`UAT Independent ${Date.now()}`);await page.getByLabel("Industry",{exact:true}).fill("Engineering");await page.getByLabel("Industry domain",{exact:true}).fill("Electrical");await page.getByLabel("Full name",{exact:true}).fill("UAT Company Owner");await page.getByLabel("Email address",{exact:true}).fill(`owner-${Date.now()}@uat.example`);await page.getByLabel("Password (minimum 8 characters)",{exact:true}).fill("strongpass123");await page.getByLabel("Confirm password",{exact:true}).fill("strongpass123");await page.getByRole("button",{name:"Create account",exact:true}).click();await expect(page).toHaveURL(/\/org\/manage$/);await page.getByLabel("Department name",{exact:true}).fill("Engineering");await page.getByRole("button",{name:"Add department"}).click();await expect(page.getByRole("list")).toContainText("Engineering");await page.getByLabel("Department name",{exact:true}).fill("Power Systems");await page.getByRole("combobox",{name:"Parent department",exact:true}).selectOption({label:"Engineering"});await page.getByRole("button",{name:"Add department"}).click();await expect(page.getByRole("list")).toContainText("Power Systems");await expect(page.getByRole("list")).toContainText("Parent: Engineering");});

test("TC11 partial: last active mapping requires explicit confirmation",async({page})=>{await login(page,"hr.medicore@rsf.local");const role:Role=await (await get(page,"/org/roles/R020")).json();const pixels=mappings(role).map(s=>s.pixel_id);expect(pixels).toHaveLength(4);for(const pixel of pixels.slice(0,-1)){expect((await post(page,`/org/role-skill-mappings/${pixel}/archive`,{reason_category:"No demand",reason:"Isolated UAT last-active guard check"})).ok()).toBeTruthy();}const blocked=await post(page,`/org/role-skill-mappings/${pixels.at(-1)}/archive`,{reason_category:"No demand",reason:"Verify confirmation required"});expect(blocked.status()).toBe(409);await page.goto(`/org/manage?pixel_id=${pixels.at(-1)}`);await expect(page.getByLabel(/Confirm.*last active/i)).not.toBeChecked();for(const pixel of pixels.slice(0,-1))expect((await post(page,`/org/role-skill-mappings/${pixel}/restore`,{reason:"Restore isolated UAT records"})).ok()).toBeTruthy();});

test("TC14 partial / TC15: separate declarations and validated levels, SQL gap and archive exclusion",async({page})=>{await login(page,"emp.finedge@rsf.local");const self=await post(page,"/org/assessments",{employee_id:"E001",skill_id:"S001",assessed_level:3,provenance:"Self-assessed",evidence:"UAT self-declaration"});expect(self.status()).toBe(201);expect((await post(page,"/org/assessments",{employee_id:"E001",skill_id:"S001",assessed_level:5,provenance:"Validated"})).status()).toBe(403);await page.getByRole("button",{name:"Sign out"}).click();await login(page,"mgr.finedge@rsf.local");expect((await post(page,"/org/assessments",{employee_id:"E001",skill_id:"S001",assessed_level:4,provenance:"Validated",evidence:"UAT manager verified practical SQL"})).status()).toBe(201);const history=await (await get(page,"/org/employees/E001/skills/S001/assessments")).json();expect(history.items.some((x:{provenance:string;assessed_level:number})=>x.provenance==="Self-assessed"&&x.assessed_level===3)).toBeTruthy();expect(history.items.some((x:{provenance:string;assessed_level:number;assessor_id:string})=>x.provenance==="Validated"&&x.assessed_level===4&&x.assessor_id)).toBeTruthy();expect((await post(page,"/org/assessments",{employee_id:"E001",skill_id:"S001",assessed_level:2,provenance:"Validated",evidence:"UAT gap calculation input"})).status()).toBe(201);const gaps=await (await get(page,"/org/employees/E001/gaps/R001")).json();await test.info().attach("gap-result",{body:JSON.stringify(gaps,null,2),contentType:"application/json"});const items=gaps.skills??gaps.items;expect(items.find((x:{skill_id:string})=>x.skill_id==="S001").gap_levels).toBe(2);expect(items.some((x:{status:string;actual_level:number|null})=>x.status==="not_assessed"&&x.actual_level===null)).toBeTruthy();expect(items.some((x:{pixel_id:string})=>x.pixel_id==="PX-R001-S057")).toBeFalsy();await page.goto("/org/gaps/E001/R001");await expect(page.getByText("Not assessed (—)").first()).toBeVisible();});

test("TC18: role comparator and workforce scenario lifecycle", async ({ page }) => {
  await login(page);
  await page.goto("/mobility");
  await page.getByRole("button", { name: /Path Comparator/ }).click();
  const selects = page.locator("main select");
  await selects.nth(0).selectOption("R001");
  await selects.nth(1).selectOption("R002");
  await expect(page.getByText("SQL", { exact: true }).first()).toBeVisible();

  await page.goto("/planning");
  const name = `UAT workforce plan ${Date.now()}`;
  await page.locator('input[name="name"]').fill(name);
  await page.getByRole("button", { name: "Create plan" }).click();
  await expect(page.getByRole("heading", { name })).toBeVisible();
  await expect(page.getByRole("button", { name: "Recalculate Capacity" })).toBeVisible();
  await expect(page.getByText("Role Demand & Internal Job Requisitions")).toBeVisible();
  const download = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export JSON" }).click();
  expect((await download).suggestedFilename()).toMatch(/^WFP_.*[.]json$/);
  await page.getByRole("button", { name: "Duplicate", exact: true }).click();
  await expect(page.getByRole("heading", { name: `${name} (Scenario Copy)` })).toBeVisible();
});

test("Framework evolution shows dated market evidence or an empty state", async ({ page }) => {
  await login(page);
  await page.goto("/evolution");
  await expect(page.getByRole("heading", { name: "Framework Evolution" })).toBeVisible();
  const roles = await get(page, "/evolution/roles");
  expect(roles.ok()).toBeTruthy();
  const available: {name: string; start: string; end: string}[] = await roles.json();
  if (available.length === 0) {
    await expect(page.getByText("No eligible job postings are currently available for trend analysis.")).toBeVisible();
    return;
  }
  const role = available.find((item) => item.name === "UAT Analyst") ?? available[0];
  await page.getByLabel("Market role").selectOption(role.name);
  await page.getByRole("button", { name: "Analyze trends" }).click();
  await expect(page.getByRole("heading", { name: "Skill evidence" })).toBeVisible();
  await expect(page.getByText(/unique postings/)).toBeVisible();
  if (role.name === "UAT Analyst") {
    await expect(page.getByRole("row", { name: /python/i })).toBeVisible();
  }
});

test("Super Admin Health Dashboard renders database latency, migrations, and module CRUD matrix",async({page})=>{await login(page,"platform@rsf.local");await page.goto("/admin/health");await expect(page.getByRole("heading",{name:"System & Integration Health Dashboard"})).toBeVisible();await expect(page.getByText("Database Engine")).toBeVisible();await expect(page.getByText("Alembic Migration")).toBeVisible();await expect(page.getByText("Module Traceability & CRUD Coverage Matrix")).toBeVisible();await expect(page.getByText("M01 Organization Management")).toBeVisible();await expect(page.getByText("Purge Test Entities")).toBeVisible();});
