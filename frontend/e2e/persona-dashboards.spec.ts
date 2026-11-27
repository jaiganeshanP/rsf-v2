import { expect, test } from "@playwright/test";
import path from "path";

test.describe("Final Dashboard Experience Verification Across 9 Personas", () => {
  test.beforeEach(async ({ page }) => {
    await page.context().clearCookies();
    await page.goto("/login");
    await page.evaluate(() => localStorage.clear());
    await page.reload();
  });

  test("1. Super Admin Dashboard (Global Skill Intelligence)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Super Admin Command Center");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Platform Super Admin");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View System Status" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Active Enterprise Tenants" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Global Skill Taxonomy" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Global Skill Taxonomy Distribution across Enterprise Domains" })).toBeVisible();

    // Supporting Analytics & AI Insights
    await expect(page.getByText("Tenant Distribution by Industry")).toBeVisible();
    await expect(page.getByText("Emerging vs Declining Skill Trends")).toBeVisible();
    await expect(page.getByRole("heading", { level: 2, name: "AI-Powered Signals & Recommendations" })).toBeVisible();

    // Quick Actions
    await expect(page.getByText("System Diagnostics & Logs").first()).toBeVisible();

    // Capture visual screenshot
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p1-superadmin.png"),
      fullPage: true,
    });
  });

  test("2. Organization Admin Dashboard (Organization Capability)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("orgadmin@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Organisation Administration");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Organisation Admin");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Enterprise Departments" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Total Employees" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Published Role Frameworks" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Departmental Skill Capability & Coverage Benchmarks" })).toBeVisible();

    // Supporting Charts & AI Insights
    await expect(page.getByText("Workforce Distribution by Department")).toBeVisible();
    await expect(page.getByText("Assessment Adoption & Verification Rate")).toBeVisible();
    await expect(page.getByRole("heading", { level: 2, name: "AI-Powered Signals & Recommendations" })).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Role Frameworks & Mappings").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p2-orgadmin.png"),
      fullPage: true,
    });
  });

  test("3. HR Admin Dashboard (Workforce Skill-Gap Heatmap)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("hr@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("People & Talent Operations");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("HR Administrator");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Total Workforce Headcount" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Assessment Engagements" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Internal Career Mobility" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Workforce Skill Readiness vs Target Requirements" })).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("Assessment Completion Funnel")).toBeVisible();
    await expect(page.getByText("Critical Skill Deficit Areas")).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Organisation & Employee Directory").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p3-hradmin.png"),
      fullPage: true,
    });
  });

  test("4. Department Head Dashboard (Department Capability)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("head.dataanalytics@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Department Leadership Cockpit");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Department Head");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Department Roles" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Department Readiness" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Department Core Competency Radar" })).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("Sub-Team Readiness Index")).toBeVisible();
    await expect(page.getByText("Skill Shortage Priorities")).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Department Overview & Reports").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p4-depthead.png"),
      fullPage: true,
    });
  });

  test("5. Manager Dashboard (Team Skill Matrix)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("manager.dataanalytics@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Team Performance & Coaching Hub");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Team Manager");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Direct Reports" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Validation Reviews" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Direct Reports Skill Proficiency & Gap Analysis" })).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("Evidence Review Queue Status")).toBeVisible();
    await expect(page.getByText("Team Learning Task Completion")).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Team Overview & Skill Cockpit").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p5-manager.png"),
      fullPage: true,
    });
  });

  test("6. Employee Dashboard (Personal Skill DNA & Career Readiness)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("employee@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Personal Growth & Skills Cockpit");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Professional Track");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Assessed Competencies" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Learning Completion" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Personal Skill DNA vs Target Role Benchmark" })).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("Skill Proficiency vs Target Level")).toBeVisible();
    await expect(page.getByText(/Weekly Learning (Hours Velocity|Streak Velocity)/)).toBeVisible();

    // Quick Actions
    await expect(page.getByText("My Skills & Growth Cockpit").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p6-employee.png"),
      fullPage: true,
    });
  });

  test("7. Fresher Dashboard (Career Launchpad & Learning Roadmap)", async ({ page }) => {
    await page.goto("/login");
    // Click seeded fresher demo button or login
    await page.getByRole("button", { name: "FinEdge Fresher (New Hire Journey) fresher@finedge.demo Demo access →" }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Fresher Launchpad & Onboarding");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("New Hire Journey");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Onboarding Launchpad" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Entry Roles Explored" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Entry-Level Competency Benchmark & Readiness" })).toBeVisible();

    // Fresher Launchpad Milestones
    await expect(page.getByText("Days 1–14")).toBeVisible();
    await expect(page.getByText("Days 15–30")).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("90-Day Milestone Progression")).toBeVisible();
    await expect(page.getByText("Diagnostic Assessment Confidence")).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Take Foundational Diagnostic").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p7-fresher.png"),
      fullPage: true,
    });
  });

  test("8. Expert Reviewer Dashboard (Validation Intelligence)", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("expert@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Technical Review & Validation Queue");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Expert Reviewer");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Assigned Review Queue" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Evaluations Completed" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Technical Evidence Review Pipeline & Throughput" })).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("Submissions by Domain")).toBeVisible();
    await expect(page.getByText("Proficiency Level Distribution Awarded")).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Pending Review Queue").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p8-expert.png"),
      fullPage: true,
    });
  });

  test("9. Executive / Analyst Dashboard (Strategic Workforce Intelligence)", async ({ page }) => {
    await page.goto("/login");
    // Click seeded executive demo button
    await page.getByRole("button", { name: "FinEdge Executive executive@finedge.demo Demo access →" }).click();

    await page.waitForURL(/.*\/welcome/);
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByTestId("greeting-dashboard-title")).toContainText("Executive Workforce Intelligence");
    await expect(page.getByTestId("greeting-role-badge")).toContainText("Executive Leadership");

    // KPI Cards
    await expect(page.getByRole("link", { name: "View Enterprise Talent" })).toBeVisible();
    await expect(page.getByRole("link", { name: "View High-Priority Talent" })).toBeVisible();

    // Hero Visualization
    await expect(page.getByRole("heading", { level: 2, name: "Strategic Capability Readiness & Talent Risk Heatmap" })).toBeVisible();

    // Supporting Charts
    await expect(page.getByText("Emerging vs Declining Skill Trajectory")).toBeVisible();
    await expect(page.getByText("3-Year Headcount Scenario Modeling")).toBeVisible();

    // Quick Actions
    await expect(page.getByText("Workforce Intelligence & Heatmaps").first()).toBeVisible();

    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/dashboard-p9-executive.png"),
      fullPage: true,
    });
  });
});
