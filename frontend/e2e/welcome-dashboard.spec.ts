import { expect, test } from "@playwright/test";

test.describe("Personalized Post-Login Welcome Dashboards", () => {
  test.beforeEach(async ({ page }) => {
    await page.context().clearCookies();
    await page.goto("/login");
    await page.evaluate(() => localStorage.clear());
    await page.reload();
  });

  test("Platform / Super Admin logs in and lands on personalized welcome dashboard", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("admin@platform.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    // Verify redirected to /welcome
    await expect(page).toHaveURL(/.*\/welcome/);

    // Verify greeting and platform admin badge
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByText("Super Admin Command Center")).toBeVisible();
    await expect(page.getByText("Platform Super Admin")).toBeVisible();

    // Verify system metrics
    await expect(page.getByText("System Status")).toBeVisible();
    await expect(page.getByText("Active Enterprise Tenants", { exact: true })).toBeVisible();
    await expect(page.getByRole("link", { name: "View Global Skill Taxonomy" })).toBeVisible();
    await expect(page.getByText("Pending Approvals", { exact: true })).toBeVisible();

    // Verify quick actions
    await expect(page.getByText("System Diagnostics & Logs").first()).toBeVisible();
    await expect(page.getByText("Platform Governance Inbox").first()).toBeVisible();
  });

  test("HR Admin logs in, lands on welcome dashboard with organization headcount and assessment metrics", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("hr@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await expect(page).toHaveURL(/.*\/welcome/);

    // Dynamic greeting check
    await expect(page.locator("h1")).toContainText(/Good (morning|afternoon|evening)|Welcome back/);
    await expect(page.getByText("HR Administrator")).toBeVisible();
    await expect(page.getByText("Total Workforce Headcount")).toBeVisible();
    await expect(page.getByText("Assessment Engagements")).toBeVisible();

    // Quick actions
    await expect(page.getByText("Organisation & Employee Directory")).toBeVisible();
    await expect(page.getByText("Diagnostic & Skill Assessments")).toBeVisible();
  });

  test("Employee logs in, toggles Fresher Journey and sees 90-day onboarding milestones", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("employee@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await expect(page).toHaveURL(/.*\/welcome/);

    // Default professional employee view
    await expect(page.getByText("Assessed Competencies")).toBeVisible();
    await expect(page.getByText("Learning Completion")).toBeVisible();
    await expect(page.getByText("Active Learning Streak")).not.toBeVisible();

    // Toggle to Fresher Journey
    const fresherToggle = page.getByRole("button", { name: "Fresher Journey" });
    await expect(fresherToggle).toBeVisible();
    await fresherToggle.click();

    // Verify Fresher Launchpad content
    await expect(page.getByText("Fresher Launchpad & Onboarding")).toBeVisible();
    await expect(page.getByText("Start Your Foundational Diagnostic Skill Assessment")).toBeVisible();
    await expect(page.getByText("Your First 90-Days Learning Journey")).toBeVisible();
    await expect(page.getByText("Days 1–14")).toBeVisible();
    await expect(page.getByText("Days 15–30")).toBeVisible();

    // Toggle back to Professional
    const profToggle = page.getByRole("button", { name: "Professional" });
    await profToggle.click();
    await expect(page.getByText("Personal Growth & Skills Cockpit")).toBeVisible();
  });

  test("Persona role preview selector switches views smoothly", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("admin@platform.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();

    await expect(page).toHaveURL(/.*\/welcome/);

    // Click Manager pill
    await page.getByRole("button", { name: "Manager" }).click();
    await expect(page.getByText("Team Performance & Coaching Hub")).toBeVisible();
    await expect(page.getByText("Direct Reports")).toBeVisible();
    await expect(page.getByText("Team Overview & Skill Cockpit")).toBeVisible();

    // Click Executive / Analyst pill
    await page.getByRole("button", { name: "Executive / Analyst" }).click();
    await expect(page.getByText("Executive Workforce Intelligence")).toBeVisible();
    await expect(page.getByText("Enterprise Talent Readiness", { exact: true })).toBeVisible();
    await expect(page.getByText("Active Workforce Models", { exact: true })).toBeVisible();

    // Click Expert Reviewer pill
    await page.getByRole("button", { name: "Expert Reviewer" }).click();
    await expect(page.getByText("Technical Review & Validation Queue")).toBeVisible();
    await expect(page.getByText("Assigned Review Queue")).toBeVisible();
  });
});
