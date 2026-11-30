import { test, expect } from "@playwright/test";
import * as path from "path";

test.describe("Stakeholder Feedback Closure Verification Suite", () => {
  const EVIDENCE_DIR = path.resolve(__dirname, "../../backend/docs/audit-evidence");

  test("1. HR Role Explorer navigation, search .NET Developer & Draft workflow", async ({ page }) => {
    // Login as HR Admin
    await page.goto("/login");
    await page.fill('input[type="email"], input[name="email"]', "hr@finedge.demo");
    await page.fill('input[type="password"], input[name="password"]', "demo1234");
    await page.click('button[type="submit"]');
    await page.waitForURL("**/welcome", { timeout: 15000 });
    await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();

    // Verify Role Explorer is present in navigation
    const roleExplorerLink = page.locator('aside a:has-text("Role Explorer"), nav a:has-text("Role Explorer")').first();
    await expect(roleExplorerLink).toBeVisible();
    await roleExplorerLink.click();
    await page.waitForURL("**/roles", { timeout: 10000 });

    // Search for .NET Developer
    const searchInput = page.locator('input[placeholder*="Search roles"]').first();
    await searchInput.fill(".NET Developer");
    await page.waitForTimeout(1000);

    // Empty state should be visible with Draft New Framework button
    const draftButton = page.locator('button:has-text("Draft New Framework")').first();
    await expect(draftButton).toBeVisible();

    // Take screenshot of HR Role Explorer search result
    await page.screenshot({ path: path.join(EVIDENCE_DIR, "stakeholder-hr-role-explorer-search.png"), fullPage: true });

    // Click Draft New Framework and verify modal opens with .NET Developer prefilled
    await draftButton.click();
    const modalInput = page.locator('input[placeholder*="Prompt Engineer"], input[placeholder*="Architect"]').first();
    await expect(modalInput).toBeVisible();
    const val = await modalInput.inputValue();
    expect(val.includes(".NET Developer")).toBe(true);
    await page.screenshot({ path: path.join(EVIDENCE_DIR, "stakeholder-hr-draft-modal-prefilled.png") });
  });

  test("2. Framework Table displays Requirement Type (Mandatory vs Preferred)", async ({ page }) => {
    // Login as Super Admin or HR Admin
    await page.goto("/login");
    await page.fill('input[type="email"], input[name="email"]', "superadmin@platform.demo");
    await page.fill('input[type="password"], input[name="password"]', "demo1234");
    await page.click('button[type="submit"]');
    await page.waitForURL("**/welcome", { timeout: 15000 });
    await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();

    const token = await page.evaluate(() => localStorage.getItem("rsf_access_token"));
    const response = await page.request.post("/api/v1/frameworks/generate", {
      headers: { Authorization: `Bearer ${token}` },
      data: { job_role: "SEO Analyst", experience_level: "Fresher" },
    });
    expect(response.ok(), await response.text()).toBeTruthy();
    const framework = await response.json();
    expect(framework.status).toBe("ok");
    expect(framework.framework_pixel_id).toMatch(/^TEMP-FW-/);
    await page.goto(`/frameworks/${encodeURIComponent(framework.framework_pixel_id)}`);
    await page.waitForSelector("table", { timeout: 15000 });

    // Verify Requirement Type column header is present
    const reqTypeHeader = page.locator('th:has-text("Requirement Type")').first();
    await expect(reqTypeHeader).toBeVisible();

    // Verify Mandatory and Preferred badges exist in table
    const mandatoryBadge = page.locator('td span:has-text("Mandatory")').first();
    await expect(mandatoryBadge).toBeVisible();
    const preferredBadge = page.locator('td span:has-text("Preferred")').first();
    await expect(preferredBadge).toBeVisible();

    await page.screenshot({ path: path.join(EVIDENCE_DIR, "stakeholder-framework-mandatory-preferred.png"), fullPage: true });
  });

  test("3. Career Pathway Logic & Non-Blocking CM-11 Proof", async ({ page }) => {
    // Login as Employee
    await page.goto("/login");
    await page.fill('input[type="email"], input[name="email"]', "employee@finedge.demo");
    await page.fill('input[type="password"], input[name="password"]', "demo1234");
    await page.click('button[type="submit"]');
    await page.waitForURL("**/welcome", { timeout: 15000 });
    await page.getByRole("button", { name: "Skip tutorial tour", exact: true }).click();

    // Visit Career Navigator
    await page.goto("/mobility");
    await page.waitForSelector("text=Recorded Career Aspirations", { timeout: 15000 });

    // Verify Primary: 9.1% with Defined Path
    await expect(page.locator("text=9.1%").first()).toBeVisible();
    await expect(page.locator("text=Defined Path").first()).toBeVisible();

    // Verify Secondary: 33.3% with No Defined Path
    await expect(page.locator("text=33.3%").first()).toBeVisible();
    await expect(page.locator("text=No Defined Path").first()).toBeVisible();

    // Verify CM-11 non-blocking notice is present
    await expect(page.locator("text=No defined path between roles").first()).toBeVisible();

    // Verify development plan button is active
    const planBtn = page.locator('button:has-text("Create 3-Stage Development Plan")').first();
    await expect(planBtn).toBeVisible();

    await page.screenshot({ path: path.join(EVIDENCE_DIR, "stakeholder-career-mobility-readiness-proof.png"), fullPage: true });
  });
});

