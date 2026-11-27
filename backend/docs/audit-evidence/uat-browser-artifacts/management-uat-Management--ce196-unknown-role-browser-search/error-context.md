# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: management-uat.spec.ts >> Management regression: canonical CHRO, CA and unknown role browser search
- Location: e2e/management-uat.spec.ts:26:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('region', { name: 'Expanded keyword search matches' }).getByText(/Chief Human Resources Officer/).first()
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByRole('region', { name: 'Expanded keyword search matches' }).getByText(/Chief Human Resources Officer/).first() with timeout 15000ms
  - waiting for getByRole('region', { name: 'Expanded keyword search matches' }).getByText(/Chief Human Resources Officer/).first()

```

```yaml
- banner:
  - link "Role Skill Framework":
    - /url: /
    - img
    - text: ROLESKILL FRAMEWORK Enterprise AI Competency & Market Intelligence
  - navigation "Primary navigation":
    - link "Role Generator":
      - /url: /
    - link "Market Data":
      - /url: /market-data
    - link "Organization Portal":
      - /url: /org
    - link "Career Mobility":
      - /url: /mobility
    - button "More"
  - button "Start tutorial tour": Tour
  - button "Switch to dark theme"
  - button "Customize theme"
  - link "0 day learning streak":
    - /url: /learning/streaks
    - text: 0 days
  - text: FinEdge HR Admin (Demo)
  - button "Sign out"
- alert
- complementary "Application sidebar":
  - button "Collapse sidebar" [expanded]: Navigation
  - navigation "Role navigation":
    - link "Role frameworks":
      - /url: /
    - link "Organisation":
      - /url: /org
    - link "Team validation":
      - /url: /manager
    - link "Workforce intelligence":
      - /url: /intelligence
    - link "Workforce planning (not built)":
      - /url: /planning
    - link "Framework evolution (not built)":
      - /url: /evolution
    - link "Organisation setup & reviews":
      - /url: /org/manage
    - link "Skill Library":
      - /url: /skills
    - link "Data management":
      - /url: /data-management
- main:
  - paragraph: First time exploring Role Skill Framework?
  - paragraph: Take a 1-minute guided tour through the features, evidence analytics, and career planning tools.
  - button "Skip"
  - button "Start Tour"
  - text: roleskill/generator
  - heading "Market insights" [level=3]
  - paragraph: Market measures are shown only when supported by permitted, non-synthetic job descriptions for the selected role and period.
  - button "Start Role Matching":
    - text: Start Role Matching
    - img
  - paragraph: Select a role to inspect its requirements, source evidence and any calculated market trends.
  - group "Experience level pathways":
    - button "Fresher Pathway Guided execution Calibrates role-specific knowledge and practical tasks to entry-level work. Communication competencies require role context.":
      - text: Fresher Pathway Guided execution
      - paragraph: Calibrates role-specific knowledge and practical tasks to entry-level work. Communication competencies require role context.
    - button "Experienced Professional Pathway Seniority-Scaled Generates Role-Specific skills calibrated to Mid-Level, Senior, or Lead seniority.":
      - text: Experienced Professional Pathway Seniority-Scaled
      - paragraph: Generates Role-Specific skills calibrated to Mid-Level, Senior, or Lead seniority.
  - text: Job Role
  - combobox "Job Role"
  - button "Generate Framework"
  - text: "Quick fill:"
  - button "CFO"
  - button "PM"
  - button "Auditor"
  - button "SEO Analyst"
  - button "Windows Administrator"
  - button "Linux Administrator"
  - button "Java Developer"
  - button "Data Analyst"
  - button "Financial Data Analyst"
  - button "Backend Developer"
  - button "Video Editor"
  - button "CNC Machine Operator"
  - button "Wheel Alignment Technician"
  - button "Managing Director"
  - heading "Dynamic Domain → Role → Technology Stack Hierarchy (18 IT Domains)" [level=2]
  - text: 1. IT Domain
  - combobox "1. IT Domain":
    - option "All Domains (or pick one of 18 IT Domains)" [selected]
    - option "Software Development"
    - option "Full Stack Development"
    - option "Frontend Development"
    - option "Backend Development"
    - option "Mobile Application Development"
    - option "Data Analytics"
    - option "Data Science"
    - option "Artificial Intelligence & Machine Learning"
    - option "Generative AI & LLM Development"
    - option "Cloud Computing"
    - option "DevOps & Infrastructure"
    - option "Cybersecurity"
    - option "Software Testing & QA Automation"
    - option "Database Administration"
    - option "UI/UX Design"
    - option "Business Analysis"
    - option "SEO & Digital Marketing"
    - option "IT Support & Networking"
  - text: 2. Job Role in Domain
  - combobox "2. Job Role in Domain":
    - option "Select Role…" [selected]
    - option "Software Engineer"
    - option "Full Stack Developer"
    - option "Frontend Developer"
    - option "Backend Developer"
    - option "Mobile App Developer"
    - option "Data Analyst"
    - option "Data Scientist"
    - option "AI / ML Engineer"
    - option "Generative AI Engineer"
    - option "Cloud Engineer"
    - option "DevOps Engineer"
    - option "Cybersecurity Analyst"
    - option "QA Automation Engineer"
    - option "Database Administrator"
    - option "UI/UX Designer"
    - option "Business Analyst"
    - option "SEO Analyst"
    - option "IT Support & Network Engineer"
  - heading "Context & Market Trend Filters" [level=2]
  - text: Domain
  - combobox "Domain"
  - text: Industry
  - combobox "Industry"
  - text: Geography
  - combobox "Geography": Global
  - text: Window Start
  - textbox "Window Start": 2025-11-01
  - text: Window End
  - textbox "Window End": 2026-10-31
  - text: Skill Trend
  - combobox "Skill Trend":
    - option "All trends" [selected]
    - option "Current"
    - option "Emerging"
    - option "Declining"
  - paragraph: Understand the work and its skills
  - heading "Build role and skill frameworks" [level=1]
  - paragraph: Explore role-specific requirements, compare validated skills and propose framework changes for authorised review.
  - button "TRY FOR FREE"
  - text: Published requirements, assessment evidence and review decisions remain separate and traceable.
  - region "Shortcuts and shorthand reference":
    - heading "Quick Presets & Workflows" [level=2]
    - paragraph: Pre-fill common role contexts or open market evidence and organization gap tools.
    - 'button "Career Planning: Full Stack → Lead Architect"'
    - 'button "Career Planning: Junior → Senior Data Scientist"'
    - button "Fresher Java Developer"
    - button "Senior Financial Analyst"
    - button "Audit Org Gaps"
    - button "Upload Job Postings"
    - paragraph: "Evidence policy: Competency frameworks are calibrated strictly against industry data; unmapped roles remain marked Pending Approval until reviewed by HR."
    - heading "Shorthand Lookup" [level=2]
    - paragraph: Select an abbreviation to populate the role search input.
    - button "CFO Chief Financial Officer (Finance)"
    - button "PM Project / Product / Program Manager"
    - button "Auditor Internal / External / Financial / IT Auditor"
    - button "SDE Software Development Engineer"
    - button "HRBP Human Resources Business Partner"
    - button "JR Junior / Jr / Associate"
    - button "SR Senior / Sr"
    - button "MD Managing Director / Dir"
```

# Test source

```ts
  1  | import {test,expect,type Page} from "@playwright/test";
  2  | 
  3  | test.describe.configure({timeout:120_000});
  4  | test.beforeEach(async({page})=>{page.on("pageerror",error=>console.log("BROWSER ERROR",error.message));});
  5  | async function login(page:Page,email="hr.finedge@rsf.local") {await page.goto("/login");await page.getByLabel("Email address").fill(email);await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page.getByRole("button",{name:"Sign out"})).toBeVisible();}
  6  | async function headers(page:Page){return {Authorization:`Bearer ${await page.evaluate(()=>localStorage.getItem("rsf_access_token"))}`};}
  7  | async function get(page:Page,path:string){return page.request.get(`/api/v1${path}`,{headers:await headers(page)});}
  8  | async function post(page:Page,path:string,data:unknown){return page.request.post(`/api/v1${path}`,{headers:await headers(page),data});}
  9  | type Role={role_id:string; archived_count:number; categories:{skills:{pixel_id:string;required_level:number;skill_name:string}[]}[]};
  10 | function mappings(role:Role){return role.categories.flatMap(c=>c.skills);}
  11 | 
  12 | test("TC01/TC16: official seed reconciliation and actual active-only counts",async({page})=>{await login(page,"platform@rsf.local");await page.goto("/admin");const response=await get(page,"/admin/reconciliation");expect(response.ok()).toBeTruthy();const data=await response.json();await test.info().attach("reconciliation",{body:JSON.stringify(data,null,2),contentType:"application/json"});expect(data).toMatchObject({companies:3,departments:12,roles:36,skills_total:65,skills_active:60,skills_archived_all_roles:5,mappings_total:278,mappings_active:268,mappings_archived:10,duplicate_pixel_ids:0,archived_leaking_into_active_view:0});expect(data.trend_breakdown_active).toEqual({Current:217,Emerging:32,Declining:19});expect((await get(page,"/org/roles")).ok()).toBeTruthy();await page.screenshot({path:"../docs/audit-evidence/tc01-admin.png",fullPage:true});});
  13 | 
  14 | test("TC02/TC03/TC04: FinEdge roles, departments, canonical search and cross-tenant denial",async({page})=>{await login(page);await expect(page).toHaveURL(/\/org$/);const roles=await (await get(page,"/org/roles")).json();expect(roles).toHaveLength(12);expect(roles.every((r:{company_id:string})=>r.company_id==="C001")).toBeTruthy();const realDepts=await (await get(page,"/org/departments")).json();expect(realDepts).toHaveLength(4);const backend=await (await get(page,"/org/roles?q=Backend%20Developer")).json();expect(backend.map((r:{role_id:string})=>r.role_id)).toEqual(["R004"]);const bi=await (await get(page,"/org/roles?q=BI")).json();expect(bi.some((r:{role_id:string})=>r.role_id==="R002")).toBeTruthy();await page.goto("/org/roles/R013");await expect(page.getByText(/Access denied|different organisation|not found/i).first()).toBeVisible();await expect(page.getByRole("heading",{name:"Clinical Data Analyst",exact:true})).toHaveCount(0);});
  15 | 
  16 | test("TC06: manual skill duplicate review and preview-confirm-rollback upload",async({page})=>{await login(page);await page.goto("/skills");await page.getByRole("button",{name:"Create company skill"}).click();const editor=page.getByRole("region",{name:"Skill editor"});await editor.getByLabel("name",{exact:true}).fill("SQL Querying");await editor.getByLabel("definition",{exact:true}).fill("Retrieve structured data using SQL queries");await editor.getByRole("button",{name:"Save skill",exact:true}).click();await expect(page.getByRole("alert").filter({hasText:"Possible duplicate"})).toBeVisible();await expect(editor.getByText("SQL",{exact:false}).first()).toBeVisible();await editor.getByRole("button",{name:"Cancel",exact:true}).click();const unique=`UAT Internal ${Date.now()}`;await page.getByLabel("Import skills",{exact:true}).setInputFiles({name:"skills.csv",mimeType:"text/csv",buffer:Buffer.from(`name,definition,category\npython,Python programming,Technical\nJAVA,Java programming,Technical\nPython 2,Legacy Python,Technical\n${unique},Internal UAT competency,Functional\n`)});const preview=page.getByRole("region",{name:"Skill import preview"});await expect(preview).toContainText("3 duplicates");expect((await (await get(page,`/skills?q=${encodeURIComponent(unique)}&include_archived=true`)).json()).total).toBe(0);await preview.getByRole("button",{name:"Confirm import"}).click();await expect(page.getByRole("status")).toContainText("1 skills imported");await page.getByLabel("Search skills").fill(unique);await page.getByLabel("Include Archived").check();await expect(page.locator("tbody tr")).toHaveCount(1);await expect(page.locator("tbody tr")).toContainText(/CS[a-f0-9]+/);await page.getByRole("button",{name:"Roll back last import"}).click();await expect(page.getByRole("status")).toContainText("rolled back");await expect(page.getByText("No skills found.",{exact:true})).toBeVisible();});
  17 | 
  18 | test("TC07/TC12/TC17: R001 active framework, approved L1-L5 definitions and crosswalk",async({page})=>{await login(page);await page.goto("/org/roles/R001");await expect(page.getByRole("heading",{name:"Financial Data Analyst",exact:true})).toBeVisible();const role:Role=await (await get(page,"/org/roles/R001")).json();expect(mappings(role)).toHaveLength(12);expect(role.archived_count).toBe(1);expect(mappings(role).find(s=>s.pixel_id==="PX-R001-S001")?.required_level).toBe(4);await expect(page.getByText("LIBOR Rate Reporting",{exact:true})).toHaveCount(0);await expect(page.getByRole("button",{name:/1 archived/})).toBeVisible();const pixel=await (await get(page,"/org/role-skill-mappings/PX-R001-S001")).json();const legacy=await (await get(page,"/org/role-skill-mappings/RS0001")).json();expect(pixel.pixel_id).toBe(legacy.pixel_id);expect((await (await get(page,"/org/roles?q=RS0001")).json())[0].role_id).toBe("R001");const levels=await (await get(page,"/skills/S001/competencies")).json();expect(levels).toHaveLength(5);await test.info().attach("SQL-levels",{body:JSON.stringify(levels,null,2),contentType:"application/json"});});
  19 | 
  20 | test("TC08: authorised CloudNova R031 archived panel and stable original records",async({page})=>{await login(page,"hr.cloudnova@rsf.local");await page.goto("/org/roles/R031");const role:Role=await (await get(page,"/org/roles/R031")).json();expect(mappings(role)).toHaveLength(10);await page.getByRole("button",{name:/2 archived/}).click();await expect(page.getByText("PX-R031-S053",{exact:true})).toBeVisible();await expect(page.getByText("PX-R031-S055",{exact:true})).toBeVisible();await expect(page.getByText(/2026-10-31/).first()).toBeVisible();await page.getByRole("button",{name:/Hide archived/}).click();await expect(page.getByText("PX-R031-S053",{exact:true})).toHaveCount(0);});
  21 | 
  22 | test("TC09/TC10: archive with reason, restore, review flag and immutable Pixel ID after rename",async({page})=>{await login(page,"hr.cloudnova@rsf.local");await page.goto("/org/manage");await page.getByLabel("Lifecycle Pixel ID").fill("PX-R026-S049");await page.getByRole("button",{name:"Apply lifecycle change"}).click();expect(await page.getByLabel("Lifecycle reason",{exact:true}).evaluate((e:HTMLInputElement)=>e.validity.valueMissing)).toBeTruthy();await page.getByLabel("Lifecycle reason",{exact:true}).fill("UAT controlled archive of deprecated jQuery");await page.getByRole("button",{name:"Apply lifecycle change"}).click();await expect(page.getByRole("status")).toContainText("Saved successfully");let role:Role=await (await get(page,"/org/roles/R026")).json();expect(mappings(role)).toHaveLength(7);expect(role.archived_count).toBe(2);await page.getByLabel("Lifecycle Pixel ID").fill("PX-R026-S049");await page.getByRole("combobox",{name:"Lifecycle action",exact:true}).selectOption("restore");await page.getByLabel("Lifecycle reason",{exact:true}).fill("UAT restore original requirement");await page.getByRole("button",{name:"Apply lifecycle change"}).click();await expect.poll(async()=> (await (await get(page,"/org/role-skill-mappings/PX-R026-S049")).json()).lifecycle_status).toBe("Active");const restored=await (await get(page,"/org/role-skill-mappings/PX-R026-S049")).json();expect(restored.requirement_type).toBe("Optional");expect(restored.review_flag).toBeTruthy();const beforeRole=await (await get(page,"/org/roles/R026")).json();const rename=await page.request.put("/api/v1/org/roles/R026",{headers:await headers(page),data:{job_title:"Frontend Developer UAT rename",reason:"Verify immutable Pixel ID"}});expect(rename.ok()).toBeTruthy();expect((await (await get(page,"/org/role-skill-mappings/PX-R026-S049")).json()).pixel_id).toBe("PX-R026-S049");await page.request.put("/api/v1/org/roles/R026",{headers:await headers(page),data:{job_title:beforeRole.job_title,reason:"Restore original UAT role title"}});});
  23 | 
  24 | test("TC13: manager proposal leaves Python L4 published until HR approves",async({page})=>{await login(page,"mgr.finedge@rsf.local");await page.goto("/org/manage");await page.getByLabel("Mapping Pixel ID",{exact:true}).fill("PX-R001-S002");await page.getByRole("combobox",{name:"Required proficiency",exact:true}).selectOption("3");await page.getByRole("combobox",{name:"Requirement type",exact:true}).selectOption("Mandatory");await page.getByRole("combobox",{name:"Importance",exact:true}).selectOption("High");await page.getByLabel("Reason",{exact:true}).fill("UAT manager proposes scope recalibration");await page.getByRole("button",{name:"Submit for review"}).click();await expect(page.getByRole("status")).toContainText("Saved successfully");expect((await (await get(page,"/org/role-skill-mappings/PX-R001-S002")).json()).required_level).toBe(4);const proposals=await (await get(page,"/org/mapping-proposals")).json();const proposal=proposals.find((p:{status:string;pixel_id:string})=>p.status==="In Review"&&p.pixel_id==="PX-R001-S002");expect(proposal).toBeTruthy();await page.getByRole("button",{name:"Sign out"}).click();await login(page);await page.goto("/org/manage");const article=page.locator("article").filter({hasText:"UAT manager proposes scope recalibration"});await article.getByLabel("Review reason").fill("HR verifies proposed requirement against role scope");await article.getByRole("button",{name:"Record decision"}).click();await expect.poll(async()=> (await (await get(page,"/org/role-skill-mappings/PX-R001-S002")).json()).required_level).toBe(3);const reset=await (await post(page,"/org/mappings/PX-R001-S002/proposals",{required_level:4,requirement_type:"Mandatory",importance:"High",reason:"Restore approved reference requirement after UAT"})).json();expect((await post(page,`/org/mapping-proposals/${reset.id}/review`,{approve:true,reason:"Restore official workbook requirement"})).ok()).toBeTruthy();});
  25 | 
> 26 | test("Management regression: canonical CHRO, CA and unknown role browser search",async({page})=>{await login(page);await page.goto("/");const region=page.getByRole("region",{name:"Expanded keyword search matches"});await page.getByLabel("Job Role",{exact:true}).fill("CHRO");await expect(region.getByText(/Chief Human Resources Officer/).first()).toBeVisible();await expect(region.getByText("Video Editor",{exact:true})).toHaveCount(0);await page.getByLabel("Job Role",{exact:true}).fill("CA");await expect(region.getByText(/Chartered Accountant/).first()).toBeVisible();await page.getByLabel("Job Role",{exact:true}).fill("xqzv739_unknown");await expect(region.getByText(/No relevant role found/)).toBeVisible();await page.getByRole("button",{name:"Generate Framework",exact:true}).click();await expect(page.getByText(/unlisted|No relevant role found/i).first()).toBeVisible();await expect(page).toHaveURL(/\/$/);});
     |                                                                                                                                                                                                                                                                                                                                                            ^ Error: expect(locator).toBeVisible() failed
  27 | 
  28 | test("Management regression: independent company signup and department hierarchy",async({page})=>{await page.goto("/signup",{waitUntil:"networkidle"});await page.getByLabel("Register a new organisation").check();await page.getByLabel("Organisation name",{exact:true}).fill(`UAT Independent ${Date.now()}`);await page.getByLabel("Industry",{exact:true}).fill("Engineering");await page.getByLabel("Industry domain",{exact:true}).fill("Electrical");await page.getByLabel("Full name",{exact:true}).fill("UAT Company Owner");await page.getByLabel("Email address",{exact:true}).fill(`owner-${Date.now()}@uat.example`);await page.getByLabel("Password (minimum 8 characters)",{exact:true}).fill("strongpass123");await page.getByLabel("Confirm password",{exact:true}).fill("strongpass123");await page.getByRole("button",{name:"Create account",exact:true}).click();await expect(page).toHaveURL(/\/org\/manage$/);await page.getByLabel("Department name",{exact:true}).fill("Engineering");await page.getByRole("button",{name:"Add department"}).click();await expect(page.getByRole("list")).toContainText("Engineering");await page.getByLabel("Department name",{exact:true}).fill("Power Systems");await page.getByRole("combobox",{name:"Parent department",exact:true}).selectOption({label:"Engineering"});await page.getByRole("button",{name:"Add department"}).click();await expect(page.getByRole("list")).toContainText("Power Systems");await expect(page.getByRole("list")).toContainText("Parent: Engineering");});
  29 | 
```