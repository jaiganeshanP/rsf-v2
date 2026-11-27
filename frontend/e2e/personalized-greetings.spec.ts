import { test, expect } from "@playwright/test";

const PERSONA_TEST_FIXTURES = [
  {
    roleKey: "super_admin",
    roleLabel: "Super Admin",
    email: "superadmin@platform.demo",
    password: "demo1234",
    expectedName: "Platform Super Admin",
    expectedSubtitle: "Welcome back! Here's your platform intelligence overview.",
    badge: "Platform Super Admin",
    dashboardPath: "/admin",
  },
  {
    roleKey: "org_admin",
    roleLabel: "Organization Admin",
    email: "orgadmin@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge Org Admin",
    expectedSubtitle: "Here's what's happening across your organization.",
    badge: "Organisation Admin",
    dashboardPath: "/org",
  },
  {
    roleKey: "hr_admin",
    roleLabel: "HR Admin",
    email: "hr@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge HR Admin",
    expectedSubtitle: "Your workforce intelligence and development priorities are ready.",
    badge: "HR Administrator",
    dashboardPath: "/org",
  },
  {
    roleKey: "dept_head",
    roleLabel: "Department Head",
    email: "head.dataanalytics@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge Dept Head",
    expectedSubtitle: "Explore your department's capabilities and priorities.",
    badge: "Department Head",
    dashboardPath: "/manager",
  },
  {
    roleKey: "manager",
    roleLabel: "Manager",
    email: "manager.dataanalytics@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge Manager",
    expectedSubtitle: "Here's your team's progress and what needs attention.",
    badge: "Team Manager",
    dashboardPath: "/manager",
  },
  {
    roleKey: "employee",
    roleLabel: "Employee",
    email: "employee@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge Employee",
    expectedSubtitle: "Discover your progress and your next career milestone.",
    badge: "Professional Track",
    dashboardPath: "/me",
  },
  {
    roleKey: "fresher",
    roleLabel: "Fresher",
    email: "fresher@finedge.demo",
    password: "demo1234",
    expectedName: "Aarav Mehta",
    expectedSubtitle: "Your career journey starts with your next skill.",
    badge: "New Hire Journey",
    dashboardPath: "/welcome",
  },
  {
    roleKey: "expert",
    roleLabel: "Expert Reviewer",
    email: "expert@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge Expert",
    expectedSubtitle: "Your validation queue and review priorities are ready.",
    badge: "Expert Reviewer",
    dashboardPath: "/approvals",
  },
  {
    roleKey: "executive",
    roleLabel: "Executive / Analyst",
    email: "executive@finedge.demo",
    password: "demo1234",
    expectedName: "FinEdge Executive",
    expectedSubtitle: "Your strategic workforce intelligence overview is ready.",
    badge: "Executive Leadership",
    dashboardPath: "/intelligence",
  },
];

test.describe("Personalized Greetings Across All Nine Logins", () => {
  test.beforeEach(async ({ page }) => {
    await page.context().clearCookies();
    await page.goto("/login");
    await page.evaluate(() => localStorage.clear());
  });

  for (const persona of PERSONA_TEST_FIXTURES) {
    test(`Login as ${persona.roleLabel}: verifies greeting name, subtitle, and badge`, async ({ page }) => {
      await page.goto("/login");
      await page.getByLabel("Email address").fill(persona.email);
      await page.getByLabel("Password", { exact: true }).fill(persona.password);
      await page.getByRole("button", { name: "Sign in", exact: true }).click();

      await expect(page).toHaveURL(/.*\/welcome/);

      // Verify personalized greeting container is visible
      const greetingContainer = page.locator('[data-testid="personalized-greeting-container"]');
      await expect(greetingContainer).toBeVisible();

      // Verify user display name is accurate and NOT truncated to "FinEdge" or "Platform"
      const nameElement = page.locator('[data-testid="greeting-user-name"]');
      await expect(nameElement).toContainText(persona.expectedName);
      if (persona.expectedName.includes(" ")) {
        // Ensure it is not truncated to only first word (e.g. "FinEdge")
        await expect(nameElement).not.toHaveText(/^FinEdge$/);
        await expect(nameElement).not.toHaveText(/^Platform$/);
      }

      // Verify exact role-specific subtitle
      const subtitleElement = page.locator('[data-testid="greeting-subtitle"]');
      await expect(subtitleElement).toHaveText(persona.expectedSubtitle);

      // Verify role badge
      const badgeElement = page.locator('[data-testid="greeting-role-badge"]');
      await expect(badgeElement).toContainText(persona.badge);

      // Verify dynamic time-of-day greeting format
      const heading = page.locator('[data-testid="greeting-heading"]');
      await expect(heading).toContainText(/Good (morning|afternoon|evening)/);
    });
  }

  test("Time-aware greeting with Mocked Clocks (Morning, Afternoon, Evening)", async ({ page }) => {
    // 1. Morning Test: 08:30 AM
    await page.clock.setFixedTime(new Date("2026-11-23T08:30:00"));
    await page.goto("/login");
    await page.getByLabel("Email address").fill("hr@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    const morningHeading = page.locator('[data-testid="greeting-heading"]');
    await expect(morningHeading).toContainText("Good morning, FinEdge HR Admin.");

    // 2. Afternoon Test: 02:15 PM (14:15)
    await page.clock.setFixedTime(new Date("2026-11-23T14:15:00"));
    await page.reload();
    const afternoonHeading = page.locator('[data-testid="greeting-heading"]');
    await expect(afternoonHeading).toContainText("Good afternoon, FinEdge HR Admin.");

    // 3. Evening Test: 08:45 PM (20:45)
    await page.clock.setFixedTime(new Date("2026-11-23T20:45:00"));
    await page.reload();
    const eveningHeading = page.locator('[data-testid="greeting-heading"]');
    await expect(eveningHeading).toContainText("Good evening, FinEdge HR Admin.");

    // 4. Late Night / Early Morning Test: 02:30 AM
    await page.clock.setFixedTime(new Date("2026-11-23T02:30:00"));
    await page.reload();
    const lateNightHeading = page.locator('[data-testid="greeting-heading"]');
    await expect(lateNightHeading).toContainText("Good evening, FinEdge HR Admin.");
  });

  test("Refresh behavior: preserves user greeting without hydration errors", async ({ page }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") {
        consoleErrors.push(msg.text());
      }
    });

    await page.goto("/login");
    await page.getByLabel("Email address").fill("manager.dataanalytics@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    await expect(page.locator('[data-testid="greeting-user-name"]')).toHaveText("FinEdge Manager");
    await expect(page.locator('[data-testid="greeting-subtitle"]')).toHaveText(
      "Here's your team's progress and what needs attention."
    );

    // Refresh page
    await page.reload();

    // Verify still intact
    await expect(page.locator('[data-testid="greeting-user-name"]')).toHaveText("FinEdge Manager");
    await expect(page.locator('[data-testid="greeting-subtitle"]')).toHaveText(
      "Here's your team's progress and what needs attention."
    );

    // Verify no Next.js hydration mismatch errors occurred
    const hydrationErrors = consoleErrors.filter((e) =>
      e.toLowerCase().includes("hydration failed") || e.toLowerCase().includes("did not match")
    );
    expect(hydrationErrors).toHaveLength(0);
  });

  test("Sign out and log in as different user: ensures no previous-user state remains", async ({ page }) => {
    // 1. Sign in as Manager
    await page.goto("/login");
    await page.getByLabel("Email address").fill("manager.dataanalytics@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);
    await expect(page.locator('[data-testid="greeting-user-name"]')).toHaveText("FinEdge Manager");

    // 2. Open User Menu and Sign Out
    await page.getByRole("button", { name: "More" }).click();
    await page.getByRole("button", { name: /Sign out/i }).click();

    // Verify redirected or logged out
    await page.waitForURL(/\/login|\/$/);

    // 3. Log in as Fresher (Aarav Mehta)
    await page.goto("/login");
    await page.getByLabel("Email address").fill("fresher@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    // Verify new user data has replaced previous user completely
    await expect(page.locator('[data-testid="greeting-user-name"]')).toHaveText("Aarav Mehta");
    await expect(page.locator('[data-testid="greeting-user-name"]')).not.toHaveText("FinEdge Manager");
    await expect(page.locator('[data-testid="greeting-subtitle"]')).toHaveText(
      "Your career journey starts with your next skill."
    );
    await expect(page.locator('[data-testid="greeting-role-badge"]')).toContainText("New Hire Journey");
  });

  test("Mobile and Desktop responsive layout checks", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    // Desktop Viewport
    await page.setViewportSize({ width: 1280, height: 800 });
    const greetingContainer = page.locator('[data-testid="personalized-greeting-container"]');
    await expect(greetingContainer).toBeVisible();
    const desktopBox = await greetingContainer.boundingBox();
    expect(desktopBox).not.toBeNull();
    expect(desktopBox!.width).toBeGreaterThan(700);

    // Mobile Viewport (iPhone SE / narrow width)
    await page.setViewportSize({ width: 375, height: 667 });
    await expect(greetingContainer).toBeVisible();
    const mobileBox = await greetingContainer.boundingBox();
    expect(mobileBox).not.toBeNull();
    expect(mobileBox!.width).toBeLessThanOrEqual(375);

    // Elements should remain visible without overflow
    await expect(page.locator('[data-testid="greeting-heading"]')).toBeVisible();
    await expect(page.locator('[data-testid="greeting-subtitle"]')).toBeVisible();
  });

  test("Greeting behavior when user profile data is unavailable (Guest state)", async ({ page }) => {
    // Navigate directly to /welcome in unauthenticated state
    await page.goto("/welcome");

    // When unauthenticated, GreetingBanner or unauthenticated view renders gracefully
    await expect(page.getByText("Role Skill Framework Welcome Hub")).toBeVisible();
    await expect(page.getByText("Sign In to Dashboard")).toBeVisible();
  });

  test("Integration check: Greeting banner is present across specific dashboard landing pages", async ({ page }) => {
    // 1. Log in as HR Admin
    await page.goto("/login");
    await page.getByLabel("Email address").fill("hr@finedge.demo");
    await page.getByLabel("Password", { exact: true }).fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page).toHaveURL(/.*\/welcome/);

    // 2. Navigate to /org (Organization Portal)
    await page.goto("/org");
    const orgGreeting = page.locator('[data-testid="personalized-greeting-container"]');
    await expect(orgGreeting).toBeVisible();
    await expect(orgGreeting.locator('[data-testid="greeting-subtitle"]')).toHaveText(
      "Here's what's happening across your organization."
    );

    // 3. Navigate to /intelligence (Workforce Intelligence)
    await page.goto("/intelligence");
    const intelGreeting = page.locator('[data-testid="personalized-greeting-container"]');
    await expect(intelGreeting).toBeVisible();
    await expect(intelGreeting.locator('[data-testid="greeting-subtitle"]')).toHaveText(
      "Your strategic workforce intelligence overview is ready."
    );
  });
});
