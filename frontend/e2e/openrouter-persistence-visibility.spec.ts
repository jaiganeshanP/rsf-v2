import { test, expect } from "@playwright/test";

test.describe("AI Knowledge Registry and Framework Change Management Visibility", () => {
  test("Super admin can view AI Knowledge Registry and provider filters in Admin Portal", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");

    await page.goto("/admin");
    await expect(page.getByRole("heading", { name: "Administrative AI Knowledge Registry" })).toBeVisible({ timeout: 15_000 });

    // Verify 5 Provider KPI Cards / buttons
    await expect(page.getByRole("button", { name: /All Sources/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /OpenRouter/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /Ollama/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /Imported/i }).first()).toBeVisible();
    await expect(page.getByRole("button", { name: /Manual/i }).first()).toBeVisible();

    // Verify Provider filter buttons
    const orFilterBtn = page.getByRole("button", { name: /OpenRouter/i }).first();
    await expect(orFilterBtn).toBeVisible();
    await orFilterBtn.click();
  });

  test("Platform admin can view Framework Change Management with Persisted AI Knowledge", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email address").fill("superadmin@platform.demo");
    await page.getByLabel("Password").fill("demo1234");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.waitForURL("**/welcome");

    await page.goto("/framework-management");
    await expect(page.getByRole("heading", { name: /Framework (Change )?Management/ })).toBeVisible({ timeout: 15_000 });

    // Verify Persisted AI Knowledge & Governed Frameworks panel
    await expect(page.getByRole("heading", { name: "Persisted AI Knowledge & Governed Frameworks" })).toBeVisible();

    // Verify provider filters in Framework Change Management
    await expect(page.getByRole("button", { name: "All Sources" })).toBeVisible();
    await expect(page.getByRole("button", { name: "OpenRouter" })).toBeVisible();
    await expect(page.getByRole("button", { name: "Ollama" })).toBeVisible();

    // Verify status selector
    await expect(page.locator("#ai-status-filter")).toBeVisible();

    // Click OpenRouter filter
    await page.getByRole("button", { name: "OpenRouter" }).click();
  });
});
