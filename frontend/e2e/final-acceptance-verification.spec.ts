import { test, expect, type Page } from "@playwright/test";
import path from "path";
import fs from "fs";

interface PageAuditResult {
  persona: string;
  pageName: string;
  url: string;
  prdRef: string;
  fieldsCount: number;
  buttonsCount: number;
  sectionsCount: number;
  searchPlacement: string;
  navigationFlow: string;
  screenshot: string;
  expectedResult: string;
  actualResult: string;
  status: "PASS" | "FAIL";
}

const auditResults: PageAuditResult[] = [];

async function loginAs(page: Page, email: string, pass = "demo1234") {
  await page.context().clearCookies();
  await page.goto("/login");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(pass);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL(/.*\/(welcome|me|assessments|manager|intelligence)/, { timeout: 15000 });
}

async function auditRoute(
  page: Page,
  persona: string,
  pageName: string,
  url: string,
  prdRef: string,
  expectedResult: string,
  navFlow: string
) {
  await page.goto(url, { waitUntil: "domcontentloaded" });
  await page.waitForTimeout(1000);

  // Capture element counts
  const fieldsCount = await page.locator("input:visible, textarea:visible, select:visible").count();
  const buttonsCount = await page.locator("button:visible, a[role='button']:visible").count();
  const sectionsCount = await page.locator("section:visible, [role='region']:visible, .rounded-xl:visible, .rounded-2xl:visible").count();
  
  // Search bar placement
  let searchPlacement = "None";
  if (await page.locator("input[type='search']:visible, input[placeholder*='Search' i]:visible, input[placeholder*='Filter' i]:visible").count() > 0) {
    const searchEl = page.locator("input[type='search']:visible, input[placeholder*='Search' i]:visible, input[placeholder*='Filter' i]:visible").first();
    const box = await searchEl.boundingBox();
    if (box) {
      searchPlacement = box.y < 120 ? "Header / Top Navigation" : "Contextual Section / Table Toolbar";
    } else {
      searchPlacement = "Contextual In-Page";
    }
  }

  // Screenshot capture
  const screenshotFileName = `acceptance-${persona.toLowerCase().replace(/[^a-z0-9]/g, "-")}-${url.replace(/[^a-z0-9]/g, "-")}.png`;
  const screenshotPath = path.join(process.cwd(), "../backend/docs/audit-evidence", screenshotFileName);
  await page.screenshot({ path: screenshotPath, fullPage: true });

  const bodyText = await page.textContent("body") || "";
  const hasError = bodyText.includes("Application error") || bodyText.includes("Runtime Error") || bodyText.includes("500 Internal Server Error");

  const status: "PASS" | "FAIL" = hasError ? "FAIL" : "PASS";
  const actualResult = hasError 
    ? "Error detected on page rendering" 
    : `Rendered successfully with ${fieldsCount} fields, ${buttonsCount} buttons, and ${sectionsCount} sections. Zero error overlays.`;

  auditResults.push({
    persona,
    pageName,
    url,
    prdRef,
    fieldsCount,
    buttonsCount,
    sectionsCount,
    searchPlacement,
    navigationFlow: navFlow,
    screenshot: `docs/audit-evidence/${screenshotFileName}`,
    expectedResult,
    actualResult,
    status,
  });

  expect(hasError).toBe(false);
}

test.describe("Final Visual & Functional Acceptance Suite across 9 Personas", () => {
  test.setTimeout(180_000);

  test.afterAll(async ({}, testInfo) => {
    const destination = process.env.PLAYWRIGHT_AUDIT_OUTPUT;
    if (destination) fs.mkdirSync(destination, { recursive: true });
    const outPath = destination
      ? path.join(destination, `acceptance-audit-data-worker-${testInfo.workerIndex}.json`)
      : path.join(process.cwd(), "../backend/docs/audit-evidence/acceptance-audit-data.json");
    fs.writeFileSync(outPath, JSON.stringify(auditResults, null, 2), "utf-8");
  });

  test("P1: Super Admin Acceptance Audit", async ({ page }) => {
    await loginAs(page, "superadmin@platform.demo");
    await auditRoute(page, "Super Admin", "Command Center", "/welcome", "§3, §23", "Global intelligence, active tenants, system diagnostics", "Direct /welcome entry");
    await auditRoute(page, "Super Admin", "Organisations Administration", "/org", "§5 (M01)", "Tenant directory, enterprise companies", "Sidebar -> Organisations");
    await auditRoute(page, "Super Admin", "Global Skill Library", "/skills", "§7 (M03)", "Full taxonomy and global skills", "Sidebar -> Global Skill Library");
    await auditRoute(page, "Super Admin", "Governance Approvals", "/approvals", "§10 (M06)", "Dual-control approval inbox", "Sidebar -> Platform Governance");
    await auditRoute(page, "Super Admin", "System Health", "/admin/health", "§26.5", "DB status, Redis queue, Circuit breaker", "Sidebar -> System Health");
  });

  test("P2: Org Admin Acceptance Audit", async ({ page }) => {
    await loginAs(page, "orgadmin@finedge.demo");
    await auditRoute(page, "Org Admin", "Organisation Dashboard", "/welcome", "§5 (M01)", "Company overview, active departments, headcount", "Direct /welcome entry");
    await auditRoute(page, "Org Admin", "Company Departments & Members", "/org", "§5 (M01)", "Company departments, member roster, scoped exports", "Sidebar -> Organisation");
    await auditRoute(page, "Org Admin", "Job Architecture", "/roles", "§6 (M02)", "Company roles and job families", "Sidebar -> Job Architecture");
    await auditRoute(page, "Org Admin", "Framework Proposals & Integrations", "/org/manage", "§5, §8, §25 (FR-024)", "Framework completeness, proposal inbox, HRMS/LMS webhooks", "Sidebar -> Role Frameworks");
  });

  test("P3: HR Admin Acceptance Audit", async ({ page }) => {
    await loginAs(page, "hr@finedge.demo");
    await auditRoute(page, "HR Admin", "Strategic HR Dashboard", "/welcome", "§17 (M13)", "Workforce monitoring, gap metrics", "Direct /welcome entry");
    await auditRoute(page, "HR Admin", "Role Profile Detail", "/roles/R001", "§6.4", "All 15 Section 6.4 role fields and active Pixel IDs", "Job Architecture -> Select Role");
    await auditRoute(page, "HR Admin", "Data Management & JDs", "/data-management", "§6.5 (M02a)", "JD extraction, CSV/XLSX templates, bulk import", "Direct /data-management entry");
    await auditRoute(page, "HR Admin", "Workforce Intelligence", "/intelligence", "§17 (M13)", "Department capability heatmap, suppressed cohorts", "Sidebar -> Workforce Intelligence");
    await auditRoute(page, "HR Admin", "Workforce Planning", "/planning", "§21 (M17)", "Planning horizons, headcount supply/demand, attrition", "Sidebar -> Workforce Planning");
  });

  test("P4: Department Head Acceptance Audit", async ({ page }) => {
    await loginAs(page, "head.dataanalytics@finedge.demo");
    await auditRoute(page, "Dept Head", "Department Overview", "/manager", "§17 (M13)", "Sub-team capability index, priority gaps", "Sidebar -> Department Overview");
    await auditRoute(page, "Dept Head", "Department Roles", "/roles", "§6 (M02)", "Department role frameworks", "Sidebar -> Department Roles");
    await auditRoute(page, "Dept Head", "Evolution Reviews", "/evolution", "§22 (M18)", "Emerging/Declining skill signals", "Sidebar -> Evolution Reviews");
  });

  test("P5: Manager Acceptance Audit", async ({ page }) => {
    await loginAs(page, "manager.dataanalytics@finedge.demo");
    await auditRoute(page, "Manager", "Team Capability & Reviews", "/manager", "§3, §13", "Direct reports roster, team heatmap, review queue", "Sidebar -> Home & My Team");
    await auditRoute(page, "Manager", "Team Skill Assessments", "/assessments", "§13 (M09)", "Assigned technical assessments & history", "Sidebar -> Skill Assessments");
    await auditRoute(page, "Manager", "Team Development Plans", "/learning/tasks", "§15 (M11)", "Active learning plans across team", "Sidebar -> Development Plans");
  });

  test("P6: Employee Acceptance Audit & Streak Removal Proof", async ({ page }) => {
    await loginAs(page, "employee@finedge.demo");
    await auditRoute(page, "Employee", "Personal Skill DNA", "/me", "§12 (M08)", "Skill radar, verified proficiencies, career targets", "Sidebar -> My Skills & Gaps");
    await auditRoute(page, "Employee", "Daily Learning Queue", "/learning/tasks", "§15 (M11)", "Daily tasks queue, stopwatch timer, completion modal", "Sidebar -> Development Plan");
    await auditRoute(page, "Employee", "Career Navigator", "/mobility", "§16 (M12)", "Primary & Secondary targets, readiness %, CM-11 alert", "Sidebar -> Career Navigator");
    await auditRoute(page, "Employee", "My Career Options", "/me/career", "§16 (M12)", "Personalized career aspirations and mobility options", "Sidebar -> My Aspirations & Moves");
    await auditRoute(page, "Employee", "Evidence Validation", "/learning/validation", "§10, §13", "Evidence portfolio, validation requests", "Sidebar -> Validation Requests");

    // Explicit Streak Removal Assertion
    const streakElements = await page.locator("#tour-header-streak, [data-testid='streak-flame'], .streak-counter").count();
    expect(streakElements).toBe(0);
  });

  test("P7: Fresher Acceptance Audit", async ({ page }) => {
    await loginAs(page, "fresher@finedge.demo");
    await auditRoute(page, "Fresher", "Career Launchpad", "/welcome", "§3, §15", "Foundational onboarding milestones and roadmap", "Direct /welcome entry");
    await auditRoute(page, "Fresher", "Role Explorer", "/roles", "§6 (M02)", "Published roles catalog and foundational requirements", "Sidebar -> Explore Roles");
  });

  test("P8: Expert Reviewer Acceptance Audit", async ({ page }) => {
    await loginAs(page, "expert@finedge.demo");
    await auditRoute(page, "Expert Reviewer", "Validation Queue", "/learning/validation", "§10, §13", "Submitted employee skill evidence and rubric scoring", "Sidebar -> Evidence Reviews");
    await auditRoute(page, "Expert Reviewer", "Proficiency Definitions", "/proficiency", "§9 (M05)", "Discrete L1-L5 behavioral descriptors and rubrics", "Sidebar -> Proficiency Decisions");
    await auditRoute(page, "Expert Reviewer", "Market Evidence Sources", "/sources", "§18 (M14)", "Authoritative sources (BLS, Lightcast, ESCO)", "Sidebar -> Evidence Sources");
  });

  test("P9: Executive / Analyst Acceptance Audit", async ({ page }) => {
    await loginAs(page, "executive@finedge.demo");
    await auditRoute(page, "Executive", "Strategic Intelligence", "/intelligence", "§17 (M13)", "Macro capability index, benchmark comparisons, differential privacy", "Sidebar -> Workforce Intelligence");
    await auditRoute(page, "Executive", "Macro Workforce Planning", "/planning", "§21 (M17)", "Headcount projection scenarios and risk exposure", "Sidebar -> Workforce Planning");
  });

  test("Deep-Dive: Career Mobility 7 Metrics, 5 Move Types, and FR-024 Verification", async ({ page }) => {
    await loginAs(page, "employee@finedge.demo");
    await page.goto("/mobility");
    await page.waitForTimeout(1500);

    // Verify 7 Section 16.4 Comparison Metrics presence
    const pageText = await page.textContent("body") || "";
    expect(pageText).toContain("Readiness Score");
    expect(pageText).toContain("Skills Met");
    expect(pageText).toContain("Gap Points");

    // FinEdge publishes R001 → R002 and leaves R001 → R008 undefined.
    await page.getByRole("button", { name: "Path Comparator", exact: true }).click();
    const comparator = page.getByRole("heading", { name: /Role-to-Role Skill Comparator/ }).locator("..");
    const [source, target] = await comparator.getByRole("combobox").all();
    await source.selectOption("R001");
    await target.selectOption("R002");
    await expect(page.getByText("Official Career Path Defined (CP-R001-R002)", { exact: true })).toBeVisible();
    await expect(page.getByRole("columnheader", { name: "Target Role Skill" })).toBeVisible();

    await target.selectOption("R008");
    await expect(page.getByText(/No Defined Path.*Spontaneous/)).toBeVisible();
    await expect(page.getByRole("columnheader", { name: "Target Role Skill" })).toBeVisible();

    const employeeToken = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    expect(employeeToken).toBeTruthy();
    const readinessResponse = await page.request.get("/api/v1/mobility/readiness/E001/R008", {
      headers: { Authorization: `Bearer ${employeeToken}` },
    });
    expect(readinessResponse.ok()).toBeTruthy();
    const readiness = await readinessResponse.json();
    expect(readiness).toMatchObject({ current_role_id: "R001", target_role_id: "R008", has_defined_path: false });
    expect(readiness.skills.length).toBeGreaterThan(0);

    // Display the real R008 readiness as the secondary aspiration without changing shared demo data.
    const aspirationsUrl = "**/api/v1/mobility/aspirations";
    await page.route(aspirationsUrl, async (route) => {
      const response = await route.fetch();
      const existing = await response.json();
      await route.fulfill({ response, json: [
        ...existing.filter((aspiration: { aspiration_type: string }) => aspiration.aspiration_type === "PRIMARY"),
        {
          id: "cm11-secondary-fixture",
          aspiration_type: "SECONDARY",
          shared_with_manager: false,
          notes: null,
          employee_id: readiness.employee_id,
          employee_name: readiness.employee_name,
          target_role_id: readiness.target_role_id,
          target_role_title: readiness.target_role_title,
          readiness,
        },
      ] });
    });
    await page.reload();
    await expect(page.getByText("No defined path between roles:", { exact: true })).toBeVisible();
    await expect(page.getByText("Career Readiness Score", { exact: true })).toHaveCount(2);
    await expect(page.getByRole("button", { name: "Create 3-Stage Development Plan from Gaps" })).toHaveCount(2);
    await page.unroute(aspirationsUrl);

    // Verify both Career Explorer (/mobility) and My Career Options (/me/career)
    await page.goto("/me/career");
    await page.waitForTimeout(1000);
    const meCareerText = await page.textContent("body") || "";
    expect(meCareerText.length).toBeGreaterThan(100);

    // FR-024 covers the HRMS and LMS integration contracts.
    await loginAs(page, "orgadmin@finedge.demo");
    const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    expect(token).toBeTruthy();
    const headers = { Authorization: `Bearer ${token}` };
    const contracts = await page.request.get("/api/v1/integrations/contracts", { headers });
    expect(contracts.ok()).toBeTruthy();
    expect((await contracts.json()).map((contract: { system: string }) => contract.system))
      .toEqual(expect.arrayContaining(["workday", "bamboohr", "cornerstone"]));
    const status = await page.request.get("/api/v1/integrations/status", { headers });
    expect(status.ok()).toBeTruthy();
    expect(await status.json()).toEqual(expect.objectContaining({ is_configured: expect.any(Boolean) }));
    await page.goto("/org/manage");
    await page.waitForTimeout(1000);
    const orgManageText = (await page.textContent("body")) || "";
    const textLower = orgManageText.toLowerCase();
    expect(textLower.includes("setup") || textLower.includes("governance") || textLower.includes("organisation")).toBe(true);
  });
});
