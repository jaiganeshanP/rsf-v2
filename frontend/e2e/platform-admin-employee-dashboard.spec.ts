import { expect, test } from "@playwright/test";
import path from "path";

test.describe("Platform Admin and Employee Dashboard Verification", () => {
  test.beforeEach(async ({ page }) => {
    await page.context().clearCookies();
    await page.goto("/login");
    await page.evaluate(() => localStorage.clear());
    await page.reload();
  });

  test("Platform Admin: Personalized Greeting, PostgreSQL Data, Filters, Governance, Audit Feed, and Drill-downs", async ({
    page,
  }) => {
    // 1. Login as Platform Super Admin
    await page.goto("/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    // Verify redirected to welcome first
    await expect(page).toHaveURL(/.*\/welcome/);

    // 2. Navigate to /admin (Platform Admin Overview)
    await page.goto("/admin");
    await expect(page).toHaveURL(/.*\/admin/);

    // 3. Personalized Greeting verification
    const greetingContainer = page.locator('[data-testid="personalized-greeting-container"]');
    await expect(greetingContainer).toBeVisible();
    await expect(page.locator('[data-testid="greeting-user-name"]')).toContainText("Platform Super Admin");
    await expect(page.locator('[data-testid="greeting-role-badge"]')).toContainText("Platform Super Admin");
    await expect(page.locator('[data-testid="greeting-heading"]')).toContainText(/Good (morning|afternoon|evening)/);

    // 4. Platform Admin Header & PostgreSQL telemetry badge
    await expect(page.getByText("Platform Admin Overview")).toBeVisible();
    await expect(page.getByText("PostgreSQL Backed")).toBeVisible();
    await expect(page.getByText("Platform Administration & Multi-Tenant Control Hub")).toBeVisible();

    // 5. Multi-Tenant Organization & Global Library Statistics
    await expect(page.getByRole("main").getByText("Active Tenants", { exact: true })).toBeVisible();
    await expect(page.getByRole("main").getByText("Global Skill Library", { exact: true })).toBeVisible();
    await expect(page.getByText("Pixel ID Integrity", { exact: true })).toBeVisible();
    await expect(page.getByText("Governance & Dual Control", { exact: true })).toBeVisible();

    // 6. Global Skill Distribution Visualization
    const distSection = page.locator("section").filter({ hasText: "Global Skill Distribution Visualization" });
    await expect(distSection).toBeVisible();
    await expect(distSection.getByText("Technical Methods")).toBeVisible();
    await expect(distSection.getByText("Frameworks")).toBeVisible();

    // 7. Emerging vs Declining Skill Trends
    await expect(page.getByText("Emerging & Declining Skill Trends")).toBeVisible();
    await expect(page.getByText(/32 Emerging/)).toBeVisible();
    await expect(page.getByText(/19 Declining/)).toBeVisible();

    // 8. Pending Approvals & Maker-Checker Dual Control Governance
    await expect(page.getByText("100% Dual Control")).toBeVisible();

    // 9. Duplicate Skill / Pixel ID Monitoring & Data Quality
    await expect(page.getByText("Zero Duplicates")).toBeVisible();
    await expect(page.getByText("Data Quality & Import Validation")).toBeVisible();
    await expect(page.getByText("Continuous KB Reconciliation")).toBeVisible();

    // 10. Platform Audit Activity Stream
    await expect(page.getByText("Platform Audit Activity Stream")).toBeVisible();
    await expect(page.getByText("Immutable ledger of change events across all enterprise tenants")).toBeVisible();

    // 11. Interactive Governance Filters
    const catFilter = page.locator("#filter-cat");
    await expect(catFilter).toBeVisible();
    await catFilter.selectOption({ index: 1 });

    const trendFilter = page.locator("#filter-trend");
    await expect(trendFilter).toBeVisible();
    await trendFilter.selectOption("Emerging");

    // 12. Authorized Drill-down navigation
    const healthLink = page.getByRole("link", { name: /System Health & Telemetry/i });
    await expect(healthLink).toBeVisible();
    await expect(healthLink).toHaveAttribute("href", "/admin/health");

    // 13. Capture High-Resolution Screenshot
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/platform_admin_overview.png"),
      fullPage: true,
    });
  });

  test("Employee Dashboard: Career Intelligence, Role Readiness, Skill DNA, Roadmap, and Zero Streak UI", async ({
    page,
  }) => {
    // 1. Login as Employee
    await page.goto("/login");
    await page.getByLabel("Email address").fill("employee@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await expect(page).toHaveURL(/.*\/welcome/);

    // 2. Navigate to Employee Career Intelligence Dashboard (/me)
    await page.goto("/me");
    await expect(page).toHaveURL(/.*\/me/);

    // 3. Personalized Greeting
    const greetingContainer = page.locator('[data-testid="personalized-greeting-container"]');
    await expect(greetingContainer).toBeVisible();
    await expect(page.locator('[data-testid="greeting-user-name"]')).toContainText("FinEdge Employee");
    await expect(page.locator('[data-testid="greeting-role-badge"]')).toContainText("Professional Track");

    // 4. Current Role & Target Role
    await expect(page.getByText("Financial Data Analyst").first()).toBeVisible();
    await expect(page.getByText("Career Aspirations Context")).toBeVisible();
    await expect(page.getByText("BI Analyst").first()).toBeVisible();

    // 5. Explainable Role Readiness Scoring
    await expect(page.getByText("Role Readiness with Explainable Scoring")).toBeVisible();
    await expect(
      page.getByText("Readiness = (Sum of Validated Proficiency Points / Sum of Target Required Points) × 100")
    ).toBeVisible();
    await expect(page.getByText("Readiness Status")).toBeVisible();
    await expect(page.getByText("Target Role Readiness")).toBeVisible();

    // 6. Personal Skill DNA Visualizer across categories
    await expect(page.getByText(/Personal Skill DNA/i)).toBeVisible();
    await expect(page.getByText(/Current proficiency \(Base Level \+ 10-point scale progression\)/i)).toBeVisible();

    // 7. Skills Quick Filter Tabs
    const filterAll = page.getByRole("button", { name: /All Skills/i });
    const filterAchieved = page.getByRole("button", { name: /Skills Already Achieved/i });
    const filterGaps = page.getByRole("button", { name: /Skills Needing Improvement/i });
    const filterInProgress = page.getByRole("button", { name: /In Progress/i });

    await expect(filterAll).toBeVisible();
    await expect(filterAchieved).toBeVisible();
    await expect(filterGaps).toBeVisible();
    await expect(filterInProgress).toBeVisible();

    // Test clicking tabs
    await filterAchieved.click();
    await page.waitForTimeout(300);
    await filterGaps.click();
    await page.waitForTimeout(300);
    await filterAll.click();

    // 8. Related Role Recommendations (Vertical & Lateral)
    await expect(page.getByText(/Related Role Recommendations/i)).toBeVisible();
    await expect(page.getByText("Lead AI Research Scientist / Principal Architect").first()).toBeVisible();
    await expect(page.getByText("Vertical Promotion").first()).toBeVisible();
    await expect(page.getByText("Lead MLOps Engineer")).toBeVisible();
    await expect(page.getByText("Lateral Transition").first()).toBeVisible();

    // 9. Learning Roadmap Progress (Strictly Ordinary Progress, No Streak UI)
    await expect(page.getByText("Learning Roadmap Progress")).toBeVisible();
    await expect(page.getByText("Verified Study")).toBeVisible();
    await expect(page.getByText(/exercises completed/i)).toBeVisible();

    // 10. Assessments & Verified Achievements Log
    await expect(page.getByText("Assessments & Verified Achievements")).toBeVisible();

    // 11. Recommended Next Actions
    await expect(page.getByText("Recommended Action:").first()).toBeVisible();

    // 12. Capture Full Employee Career Intelligence Screenshot
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/employee_career_intelligence.png"),
      fullPage: true,
    });
  });

  test("Strict Employee Streak UI Removal Verification Across Dashboard and Navigation", async ({ page }) => {
    // Login as Employee
    await page.goto("/login");
    await page.getByLabel("Email address").fill("employee@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    // 1. Verify /welcome (when persona is employee):
    // Header streak pill MUST NOT be visible on Employee Dashboard
    await expect(page.locator("#tour-header-streak")).not.toBeVisible();

    // Welcome cards MUST NOT contain "Active Learning Streak"
    await expect(page.getByText("Active Learning Streak")).not.toBeVisible();

    // Welcome cards MUST contain ordinary learning completion
    await expect(page.getByText("Learning Completion")).toBeVisible();

    // 2. Navigate to /me (Employee Career Intelligence Dashboard)
    await page.goto("/me");
    await expect(page).toHaveURL(/.*\/me/);

    // Header streak pill MUST NOT be visible on /me
    await expect(page.locator("#tour-header-streak")).not.toBeVisible();

    // Confirm NO streak-related presentation:
    // No daily streak counters
    await expect(page.getByText(/Day Learning Streak/i)).not.toBeVisible();
    await expect(page.getByText(/Daily Streak/i)).not.toBeVisible();

    // No streak calendars or heatmaps
    await expect(page.getByText(/Streak Heatmap/i)).not.toBeVisible();
    await expect(page.getByText(/Streak Calendar/i)).not.toBeVisible();

    // No streak badges
    await expect(page.getByText(/Streak Badges/i)).not.toBeVisible();

    // No streak reminder cards
    await expect(page.getByText(/Streak Reminder/i)).not.toBeVisible();
    await expect(page.getByText(/Build your streak/i)).not.toBeVisible();

    // Verify ordinary learning tracking IS functional and present
    await expect(page.getByText("Learning Roadmap Progress")).toBeVisible();
    await expect(page.getByText("Verified Study")).toBeVisible();

    // 3. Capture Focused No-Streak Verification Screenshot
    await page.screenshot({
      path: path.join(process.cwd(), "../backend/docs/audit-evidence/employee_no_streak_verified.png"),
      fullPage: true,
    });
  });

  test("Shared 9-Persona Dashboard Experience and RSF Theme Palette Verification", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    const personas = [
      { name: "Super Admin", expectedTitle: "Super Admin Command Center" },
      { name: "Org Admin", expectedTitle: "Organisation Administration" },
      { name: "HR Admin", expectedTitle: "People & Talent Operations" },
      { name: "Dept Head", expectedTitle: "Department Leadership Cockpit" },
      { name: "Manager", expectedTitle: "Team Performance & Coaching Hub" },
      { name: "Employee", expectedTitle: "Personal Growth & Skills Cockpit" },
      { name: "Fresher Journey", expectedTitle: "Fresher Launchpad & Onboarding" },
      { name: "Expert Reviewer", expectedTitle: "Technical Review & Validation Queue" },
      { name: "Executive / Analyst", expectedTitle: "Executive Workforce Intelligence" },
    ];

    for (const p of personas) {
      const button = page.getByRole("button", { name: p.name });
      await expect(button).toBeVisible();
      await button.click();
      await expect(page.getByTestId("greeting-dashboard-title")).toContainText(p.expectedTitle);
    }
  });
});
