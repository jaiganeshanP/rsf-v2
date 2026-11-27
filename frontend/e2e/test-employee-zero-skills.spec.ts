import { test, expect } from "@playwright/test";

test("New employee with no skills, no assessments, no experience remains employee and never enters fresher", async ({ page }) => {
  // Login as employee@medicore.demo (an org employee with employee_id: null, no assessments, no skills)
  await page.goto("http://localhost:3000/login");
  await page.getByLabel("Email address").fill("employee@medicore.demo");
  await page.getByLabel("Password").fill("demo1234");
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL("**/welcome");

  // Verify they land on employee welcome dashboard and NEVER fresher
  await expect(page.getByRole("complementary", { name: "Application sidebar" }).getByText("MediCore Employee")).toBeVisible();
  await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
  await expect(page.locator("text=Fresher Journey")).toHaveCount(0);
  
  // Try direct parameter tampering
  await page.goto("http://localhost:3000/welcome?journey=fresher");
  await page.waitForLoadState("networkidle");
  await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
  await expect(page.locator("text=Fresher Journey")).toHaveCount(0);

  await page.goto("http://localhost:3000/welcome?persona=fresher");
  await page.waitForLoadState("networkidle");
  await expect(page.locator("[data-testid='toggle-fresher-journey']")).toHaveCount(0);
  await expect(page.locator("text=Fresher Journey")).toHaveCount(0);
});
