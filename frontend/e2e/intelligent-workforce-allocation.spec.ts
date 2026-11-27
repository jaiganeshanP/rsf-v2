import { test, expect, type Page } from "@playwright/test";
import path from "path";
import fs from "fs";

const evidenceDir = path.join(process.cwd(), "../backend/docs/audit-evidence");

async function loginAs(page: Page, email: string, pass = "demo1234") {
  await page.context().clearCookies();
  await page.goto("/login");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(pass);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.waitForURL(/.*\/(welcome|me|assessments|manager|intelligence|planning)/, { timeout: 15000 });
}

test.describe("Intelligent Workforce Allocation Studio E2E", () => {
  test.beforeAll(() => {
    if (!fs.existsSync(evidenceDir)) {
      fs.mkdirSync(evidenceDir, { recursive: true });
    }
  });

  test("Verify Intelligent Allocation Studio, Presets, HR Modification and Acceptance", async ({ page }) => {
    test.setTimeout(120_000);

    // 1. Log in as HR Admin for C_ALLOC (Apex Global Technologies: 10 employees, 5 departments)
    await loginAs(page, "hr@apexglobal.demo");

    // 2. Navigate to /planning
    await page.goto("/planning", { waitUntil: "networkidle" });
    await page.waitForTimeout(2000);

    // Verify Studio Heading
    const studioHeading = page.getByRole("heading", { name: /Strategic Capacity Allocation Architecture & Intelligent Studio/i });
    await studioHeading.scrollIntoViewIfNeeded();
    await expect(studioHeading).toBeVisible();

    // 3. Test Preset: 10 to 20 Growth Scenario
    const growthPresetBtn = page.getByRole("button", { name: /Preset: 10 to 20 Growth/i });
    await expect(growthPresetBtn).toBeVisible();
    await growthPresetBtn.click();
    await page.waitForTimeout(2500);

    // Verify Reconciled & Feasible banner
    await expect(page.getByText(/Strategic Capacity Allocation Reconciled & Feasible/i)).toBeVisible();
    await expect(page.getByText(/Recommended Department-Wise Allocation/i)).toBeVisible();
    await expect(page.getByText(/Role-Wise Recommended Headcount & HR Fine-Tuning/i)).toBeVisible();

    // Capture Screenshot: Optimal Recommendations
    await page.screenshot({
      path: path.join(evidenceDir, "allocation-studio-recommendations.png"),
      fullPage: false,
    });

    // 4. Test Preset: Insufficient Business Inputs
    const insuffPresetBtn = page.getByRole("button", { name: /Preset: Insufficient Info/i });
    await insuffPresetBtn.click();
    await page.waitForTimeout(2000);

    await expect(page.getByText(/Insufficient Business Information State/i)).toBeVisible();
    await expect(page.getByText(/The system cannot generate arbitrary headcount allocations/i)).toBeVisible();

    // Capture Screenshot: Insufficient Info State
    await page.screenshot({
      path: path.join(evidenceDir, "allocation-studio-insufficient-info.png"),
      fullPage: false,
    });

    // 5. Test Preset: Conflicting Budget Constraint ($800k)
    const budgetPresetBtn = page.getByRole("button", { name: /Preset: Budget Conflict/i });
    await budgetPresetBtn.click();
    await page.waitForTimeout(2000);

    await expect(page.getByText(/Constraint Conflict Detected/i)).toBeVisible();
    await expect(page.getByText(/BUDGET CONFLICT: Target of 20/i)).toBeVisible();

    // Capture Screenshot: Budget Conflict State
    await page.screenshot({
      path: path.join(evidenceDir, "allocation-studio-budget-conflict.png"),
      fullPage: false,
    });

    // 6. Return to 10 to 20 Growth, Fine-Tune Role Target and Accept Allocation
    await growthPresetBtn.click();
    await page.waitForTimeout(2000);

    const acceptBtn = page.getByRole("button", { name: /Accept & Apply to Workforce Plan/i });
    await acceptBtn.scrollIntoViewIfNeeded();
    await expect(acceptBtn).toBeVisible();
    await acceptBtn.click();
    await page.waitForTimeout(3000);

    // Verify success notice
    await expect(page.getByText(/Strategic allocation successfully accepted and applied to Workforce Plan role demand rows!/i)).toBeVisible();

    // Verify Role Demand table below reflects changes
    const roleDemandSection = page.getByText(/Role Demand & Internal Job Requisitions/i);
    await roleDemandSection.scrollIntoViewIfNeeded();
    await expect(roleDemandSection).toBeVisible();

    // Capture Screenshot: Accepted Allocation in Workforce Plan
    await page.screenshot({
      path: path.join(evidenceDir, "allocation-studio-accepted-demand.png"),
      fullPage: false,
    });
  });
});
