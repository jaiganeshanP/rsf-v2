import { test, expect } from "@playwright/test";

test.describe("Employee Fresher Isolation Suite", () => {
  test("Organization employee NEVER enters fresher journey under any circumstance", async ({ page }) => {
    // 1. Direct login as organization employee
    await page.goto("/login");
    await page.getByLabel("Email address").fill("employee@finedge.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");

    // Verify employee identity
    const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    const identity = await page.request.get("/api/v1/auth/me", { headers: { Authorization: `Bearer ${token}` } });
    expect(identity.ok()).toBeTruthy();
    const employee = await identity.json();
    expect(employee).toMatchObject({ email: "employee@finedge.demo", role: "employee", company_id: "C001" });
    expect(employee.full_name).toBeTruthy();
    await expect(page.getByRole("complementary", { name: "Application sidebar" })
      .getByText(employee.full_name, { exact: true })).toBeVisible();
    await expect(page.getByText("Your career journey starts with your next skill.")).not.toBeVisible();
    await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
    await expect(page.locator("text=Fresher Journey")).toHaveCount(0);

    // 2. Direct fresher URL access attempt while logged in as employee
    await page.goto("/welcome?persona=fresher");
    await page.waitForLoadState("networkidle");
    await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
    await expect(page.locator("text=Fresher Journey")).toHaveCount(0);

    await page.goto("/welcome?journey=fresher");
    await page.waitForLoadState("networkidle");
    await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
    await expect(page.locator("text=Fresher Journey")).toHaveCount(0);

    // 3. Simulating prior localStorage fresher flag (switching from fresher session)
    await page.evaluate(() => {
      localStorage.setItem("rsf_fresher_journey", "true");
    });
    await page.reload();
    await page.waitForLoadState("networkidle");
    // Verify it was purged and employee remains employee
    const stored = await page.evaluate(() => localStorage.getItem("rsf_fresher_journey"));
    expect(stored).toBeNull();
    await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
  });
});
